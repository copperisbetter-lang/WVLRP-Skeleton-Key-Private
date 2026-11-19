#!/usr/bin/env python3
"""Non-destructive actual-source contact map. Read only. No guessed cuts."""
import sys,hashlib,json,struct,datetime
from pathlib import Path
import numpy as np, trimesh
from scipy.spatial import cKDTree
from trimesh.proximity import closest_point
src,donor,original,out=map(Path,sys.argv[1:5])
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
assert sha(donor)=='2a395e5679a0ec1614c3be9f1f3772457b61a64949921b128994203893ab8687'
assert src.read_bytes()[:4]==b'glTF' and donor.read_bytes()[:4]==b'glTF' and original.read_bytes()[:4]==b'glTF'
scene=trimesh.load(src,force='scene',process=False)
dscene=trimesh.load(donor,force='scene',process=False)
oscn=trimesh.load(original,force='scene',process=False)
assert len(scene.geometry)>=2 and len(dscene.geometry)>=1 and len(oscn.geometry)>=1
head=scene.geometry['Mesh_0']
p=np.asarray(head.vertices)
f=np.asarray(head.faces)
u,inv=np.unique(np.round(p,6),axis=0,return_inverse=True)
ff=inv[f]
ed=np.sort(np.vstack((ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]])),axis=1)
ed,c=np.unique(ed,axis=0,return_counts=True)
bd=ed[c==1]
from collections import defaultdict
adj=defaultdict(set)
for a,b in bd:adj[int(a)].add(int(b));adj[int(b)].add(int(a))
seen=set();loops=[]
for start in adj:
 if start in seen:continue
 stack=[start];seen.add(start);ids=[]
 while stack:
  a=stack.pop();ids.append(a)
  for b in adj[a]:
   if b not in seen:seen.add(b);stack.append(b)
 q=u[ids]
 loops.append((ids,q))
matching=[q for ids,q in loops if len(ids)==136 and np.isclose(q[:,1].min(),1.476077,atol=.0001) and np.isclose(q[:,1].max(),1.522691,atol=.0001)]
assert len(matching)==1,[(len(ids),q[:,1].min(),q[:,1].max()) for ids,q in loops]
rim=matching[0]
# All *true source* G9 surfaces and their materials, no synthesized anatomy.
g9=[(name,m) for name,m in scene.geometry.items() if name!='Mesh_0' and len(m.faces)>0]
assert g9
# Only physically local anatomical source surface to limit lookups and avoid distant objects.
meshes=[]
for name,m in g9:
 b=m.bounds
 if b[1,1]<1.42 or b[0,1]>1.64:continue
 meshes.append((name,m))
assert meshes
from scipy.spatial import cKDTree
# Closest surface among all genuine near-neck donor primitives, not vertex proxies.
def measure(points):
 best=np.full(len(points),np.inf)
 best_prim=np.full(len(points),-1,dtype=int)
 closest=np.full((len(points),3),np.nan)
 for ix,(name,m) in enumerate(meshes):
  try:q,d,faces=closest_point(m,points)
  except Exception as e:raise RuntimeError('Exact surface query failed on '+name+': '+str(e))
  take=d<best
  best[take]=d[take];closest[take]=q[take];best_prim[take]=ix
 return best,best_prim,closest
dist,which,targets=measure(rim)
assert np.isfinite(dist).all()
def stats(x):
 return {'count':int(len(x)),'min_mm':float(np.min(x)*1000),'median_mm':float(np.median(x)*1000),'p95_mm':float(np.percentile(x,95)*1000),'max_mm':float(np.max(x)*1000)}
# Keep literal coordinate quadrants rather than guessing which side is front/back.
quads={}
for label,mask in [('X_negative',rim[:,0]<0),('X_positive',rim[:,0]>=0),('Z_negative',rim[:,2]<-0.025),('Z_positive',rim[:,2]>=-0.025)]:
 quads[label]=stats(dist[mask]) if np.any(mask) else None
# Examine original photographed lower shoulder shell without cutting: source vertices in 0-45mm above rim min.
cap_mask=(p[:,1]>=rim[:,1].min())&(p[:,1]<=rim[:,1].min()+.045)
cap=p[cap_mask][::max(1,int(cap_mask.sum()/1800))]
cap_d,cap_which,cap_closest=measure(cap)
# Check original scan vs embedded Stage14 scan for count/tris; do not assume identical transform.
orig_mesh=max(oscn.geometry.values(),key=lambda x:len(x.faces))
measurements={'status':'SOURCE VERIFIED / HEAD & DONOR UNEDITED / CUT NOT AUTHORIZED',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source':{'stage14_sha256':sha(src),'clean_g9_sha256':sha(donor),'photogrammetry_source_sha256':sha(original),
           'photogrammetry_bytes':original.stat().st_size,'native_clean_g9_bytes':donor.stat().st_size,
           'stage14_bytes':src.stat().st_size},
 'scene':{'combined_meshes':list(scene.geometry),'clean_g9_meshes':list(dscene.geometry),
          'scanned_source_original_face_count':len(orig_mesh.faces),
          'aligned_stage14_head_face_count':len(f),'aligned_stage14_head_position_count':len(p)},
 'authentic_rim':{'point_count':len(rim),'bounds_m':[rim.min(axis=0).tolist(),rim.max(axis=0).tolist()],
                 'center_m':rim.mean(axis=0).tolist(),'exact_g9_triangle_distance':stats(dist),
                 'coordinate_region_distance':quads,
                 'closest_surface_counts':{name:int((which==i).sum()) for i,(name,m) in enumerate(meshes)},
                 'closest_surface_xyz_sample':targets[::max(1,len(targets)//20)].round(6).tolist()},
 'unmodified_lower_photographed_shell':{'sampled_points':int(len(cap)),'source_y_min_max':[float(cap[:,1].min()),float(cap[:,1].max())],
                 'distance_to_original_donor':stats(cap_d),
                 'within_1mm':int(np.sum(cap_d<.001)),
                 'within_3mm':int(np.sum(cap_d<.003)),
                 'within_10mm':int(np.sum(cap_d<.010))},
 'geometry_modified':False,'viewer_modified':False,'source_scan_cut_faces':0,
 'repair_gate':'DO NOT CUT: surface proximity does not prove a manifold donor-side intersection, body shoulder silhouette, or rig deformation. Next inspect measured contact mesh visually and construct donor-local contour on copy ONLY.'}
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(measurements,indent=2))
print('NONDESTRUCTIVE_CONTACT_MAP',json.dumps({'rim':measurements['authentic_rim']['exact_g9_triangle_distance'],'shell':measurements['unmodified_lower_photographed_shell'],'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}),flush=True)
