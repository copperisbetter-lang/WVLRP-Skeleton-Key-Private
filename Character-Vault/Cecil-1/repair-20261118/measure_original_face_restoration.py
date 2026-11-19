#!/usr/bin/env python3
"""Measure exact original head faces mapped to Stage14. Read only, zero cutting."""
from pathlib import Path
import numpy as np,scipy.spatial,trimesh,json,hashlib,sys,collections,datetime
source,stage,align,out=map(Path,sys.argv[1:5])
S=trimesh.load(source,force='scene',process=False)
T=trimesh.load(stage,force='scene',process=False)
s=max(S.geometry.values(),key=lambda m:len(m.faces))
t=T.geometry['Mesh_0']
report=json.loads(align.read_text())
best=report['candidate_transformations'][0]
scale=best['scale'];R=np.asarray(best['rotation_local_to_stage14']);translation=np.asarray(best['translation_m'])
mapped=np.asarray(s.vertices)*scale@R+translation
target=np.asarray(t.vertices)
tree=scipy.spatial.cKDTree(target)
d,ids=tree.query(mapped)
assert d.max()<.000001,('Cannot identify original scan vertices precisely',d.max())
orig=np.asarray(s.faces,dtype=int)
mapped_faces=ids[orig]
present=np.asarray(t.faces,dtype=int)
# Detect raw face set that is currently present, not by face counts alone.
def key_tri(a):return tuple(sorted(map(int,a)))
existing=collections.Counter(map(key_tri,present))
source_counts=collections.Counter(map(key_tri,mapped_faces))
common=sum(min(q,existing[k]) for k,q in source_counts.items())
missing=[f for f in mapped_faces if existing[key_tri(f)]==0]
extra=[f for f in present if source_counts[key_tri(f)]==0]
# Check topology orientation of intersecting face triples.
orient_index={}
for face in present:
 k=key_tri(face)
 orient_index.setdefault(k,face)
same=opposite=0
def parity(a,b):
 a=list(a);b=list(b)
 return b in [a,a[1:]+a[:1],a[2:]+a[:2]]
for face in mapped_faces:
 k=key_tri(face)
 if k in orient_index:
  if parity(face,orient_index[k]):same+=1
  else:opposite+=1
vcounts=collections.Counter(ids)
lost=collections.Counter(np.asarray(missing).ravel())
unmapped_faces=np.asarray(missing).reshape(-1,3)
res={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'raw_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'stage14_sha256':hashlib.sha256(stage.read_bytes()).hexdigest(),
 'source_original_vertices':len(s.vertices),'original_faces':len(orig),
 'stage14_head_vertices':len(t.vertices),'stage14_head_faces':len(present),
 'matched_original_vertices':int((d<.000001).sum()),
 'raw_to_stage14_mapping_unique_ids':len(vcounts),
 'raw_to_stage14_duplicate_mapped_ids':int(sum(n-1 for n in vcounts.values() if n>1)),
 'mapped_source_degenerate_faces':int(np.sum(np.logical_or.reduce([mapped_faces[:,0]==mapped_faces[:,1],mapped_faces[:,0]==mapped_faces[:,2],mapped_faces[:,1]==mapped_faces[:,2]]))),
 'source_faces_matching_stage14':common,'source_faces_not_in_stage14':len(missing),
 'stage14_faces_not_in_source':len(extra),'matched_face_winding_same':same,'matched_face_winding_reverse':opposite,
 'missing_original_face_bounds_in_stage14_m':([np.min(target[unmapped_faces],axis=(0,1)).tolist(),np.max(target[unmapped_faces],axis=(0,1)).tolist()] if len(missing) else None),
 'missing_original_faces_center_y_stats':(np.percentile(np.mean(target[unmapped_faces][:,:,1],axis=1),[0,25,50,75,100]).tolist() if len(missing) else None),
 'source_original_protection_gate':'NO edits; even if face-correspondence supports restoring missing original faces, do not trim original partial shoulders. Measure G9 torso intersections and confirm original scan texture/material orientation first.',
 'geometry_modified':False}
out.write_text(json.dumps(res,indent=2))
print('SOURCE_FACE_CORRESPONDENCE',json.dumps(res))
