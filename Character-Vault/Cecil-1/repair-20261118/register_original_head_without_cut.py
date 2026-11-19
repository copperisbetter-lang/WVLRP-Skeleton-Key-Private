#!/usr/bin/env python3
"""Rigid similarity point-cloud registration forensic test, read-only; never cut scan."""
import json,sys,hashlib,datetime,itertools,time
from pathlib import Path
import numpy as np,trimesh
from scipy.spatial import cKDTree
a,b,out=map(Path,sys.argv[1:])
s=trimesh.load(a,force='scene',process=False)
t=trimesh.load(b,force='scene',process=False)
source=np.asarray(max(s.geometry.values(),key=lambda x:len(x.faces)).vertices,dtype=np.float64)
target=np.asarray(t.geometry['Mesh_0'].vertices,dtype=np.float64)
assert len(source)==16298 and len(target)==16300
# PCA frame rotations & flipped axes are candidate registrations, not geometry edits.
def principal(x):
 center=x.mean(0)
 cov=np.cov((x-center).T)
 val,vec=np.linalg.eigh(cov)
 order=np.argsort(val)[::-1]
 return center,vec[:,order]
sc,U=principal(source)
tc,V=principal(target)
rng=np.random.default_rng(42)
qsource=source[rng.choice(len(source),min(5500,len(source)),replace=False)]
tree=cKDTree(target)
def estimate(src,dst):
 sa=src.mean(0);db=dst.mean(0)
 x=src-sa;y=dst-db
 A=x.T@y
 uu,ss,vv=np.linalg.svd(A)
 D=np.diag([1,1,np.linalg.det(uu@vv)])
 R=uu@D@vv
 scale=np.sum(ss*np.diag(D))/np.sum(x*x)
 trans=db-scale*sa@R
 return scale,R,trans
def iterate(zscale,R,trans,steps=9):
 for it in range(steps):
  current=zscale*qsource@R+trans
  dist,idx=tree.query(current)
  keep=dist<np.percentile(dist,70)
  if keep.sum()<200:break
  scale,R,trans=estimate(qsource[keep],target[idx[keep]])
  if scale<=.05 or scale>2:break
 final=zscale*qsource@R+trans if False else scale*qsource@R+trans
 d,_=tree.query(final)
 return float(np.percentile(d,70)),scale,R,trans
init_scale=np.sqrt(np.trace(np.cov(target.T))/np.trace(np.cov(source.T)))
results=[]
for perm in itertools.permutations(range(3)):
 for signs in itertools.product([-1.,1.],repeat=3):
  W=np.eye(3)[:,list(perm)]@np.diag(signs)
  R=U@W@V.T
  if np.linalg.det(R)<0:continue
  trans=tc-init_scale*sc@R
  error,scale,RR,tt=iterate(init_scale,R,trans,steps=8)
  results.append((error,scale,RR,tt,perm,signs))
results.sort(key=lambda v:v[0])
best=[]
for error,scale,R,trans,perm,signs in results[:5]:
 err,scale,R,trans=iterate(scale,R,trans,steps=28)
 full=source*scale@R+trans
 d,i=tree.query(full)
 # Preserve actual shape; quantify unmatched original shoulder/neck geometry in world space.
 mismatch=full[d>.002]
 best.append({'rank':len(best)+1,'initial_pca':{'perm':perm,'signs':signs},
 'scale':float(scale),'rotation_local_to_stage14':R.tolist(),'translation_m':trans.tolist(),
 'source_to_stage14_nearest_distance_mm':{'median':float(np.median(d)*1000),'p90':float(np.percentile(d,90)*1000),'p95':float(np.percentile(d,95)*1000),'max':float(d.max()*1000)},
 'source_positions_within_0_25mm':int(np.sum(d<.00025)),
 'source_positions_within_1mm':int(np.sum(d<.001)),
 'source_positions_over_2mm':int(np.sum(d>.002)),
 'unmatched_source_positions_world_bounds':([mismatch.min(0).tolist(),mismatch.max(0).tolist()] if len(mismatch) else None)})
best.sort(key=lambda v:v['source_to_stage14_nearest_distance_mm']['p95'])
report={'time':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'PCA 24 orientation candidates + robust trimmed ICP similarity; NO mesh changes',
 'raw_scan_sha':hashlib.sha256(a.read_bytes()).hexdigest(),'stage14_sha':hashlib.sha256(b.read_bytes()).hexdigest(),
 'source_count':len(source),'stage14_count':len(target),'candidate_transformations':best,
 'exact_restoration_supported':bool(best[0]['source_positions_within_0_25mm']>12000),
 'geometry_modified':False,'no_cut':True,'further_work':'If registration insufficient, research source glTF node transform and historical conversion script; do not infer a cut from triangle counts.'}
out.write_text(json.dumps(report,indent=2))
print('READ_ONLY_ICP_REGISTRATION',json.dumps({'best':best[0],'supported':report['exact_restoration_supported']}))
