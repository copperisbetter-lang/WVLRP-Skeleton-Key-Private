#!/usr/bin/env python3
"""Measured authentic scan rim. Source-safe: read-only mesh analysis."""
from pathlib import Path
import numpy as np,trimesh,scipy.spatial as spatial,hashlib,json,datetime
root=Path('/tmp/cecil1/input')
out=Path('Character-Vault/Cecil-1/repair-20261118')
st=root/'Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb'
assert hashlib.sha256(st.read_bytes()).hexdigest()=='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
sc=trimesh.load(st,force='scene',process=False)
scan=sc.geometry['Mesh_0'];v=np.asarray(scan.vertices);f=np.asarray(scan.faces)
_,inverse=np.unique(np.round(v,6),axis=0,return_inverse=True)
faces=inverse[f]
edges=np.sort(np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]])),axis=1)
unique,counts=np.unique(edges,axis=0,return_counts=True)
border=unique[counts==1]
coords=np.zeros((len(np.unique(inverse)),3));uni=np.unique(inverse,return_index=True)[1];coords[:]=v[uni] if False else 0
# np.unique return order correspondence: inverse IDs refer to sorted unique coordinates.
coords=np.unique(np.round(v,6),axis=0)
adj={}
for a,b in border:
 adj.setdefault(int(a),set()).add(int(b));adj.setdefault(int(b),set()).add(int(a))
seen=set();comps=[]
for seed in adj:
 if seed in seen:continue
 stack=[seed];seen.add(seed);part=[]
 while stack:
  a=stack.pop();part.append(a)
  for b in adj[a]:
   if b not in seen:seen.add(b);stack.append(b)
 q=coords[part]
 comps.append({'n':len(part),'closed':all(len(adj[a])==2 for a in part),'bounds':np.array([q.min(axis=0),q.max(axis=0)]).tolist(),'centroid':q.mean(axis=0).tolist(),'ids':part})
comps.sort(key=lambda x:-x['n'])
# Match original scan's lower edge by its documented measured 1.476..1.523m interval.
def score(c):
 b=c['bounds']
 return (abs(b[0][1]-1.47608)+abs(b[1][1]-1.52269),abs(c['n']-136))
matching=sorted(comps,key=score)
selected=matching[0]
print('ACTUAL_WELDED_LOWER_BOUNDARY',selected['n'],selected['closed'],selected['bounds'],'candidateDistanceScore',score(selected),flush=True)
g9=[mesh for name,mesh in sc.geometry.items() if name!='Mesh_0']
g9verts=np.vstack([x.vertices for x in g9])
edgepositions=coords[selected['ids']]
selectneck=g9verts[(g9verts[:,1]>=1.44)&(g9verts[:,1]<=1.56)]
dists=spatial.cKDTree(selectneck).query(edgepositions,k=1)[0]
report={'checkpoint':'Cecil1_20261118_original_scan_position_welded_lower_rim','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
'actual_original_source_scan_faces':len(f),'scan_native_vertices':len(v),'position_welded_vertices':len(coords),'raw_border_edges_after_position_weld':len(border),'border_components':len(comps),
'candidate_rim':{k:v for k,v in selected.items() if k!='ids'},'candidate_matches_prior_136_vertex_rim':bool(120<=selected['n']<=150 and score(selected)[0]<.02),
'nearby_source_native_g9_vertex_distance_mm':np.round(np.percentile(dists,[0,50,90,95,100])*1000,3).tolist(),
'limitations':'Vertex-nearest distance only; donor triangle surface/contact loops and welded joining STILL NOT VERIFIED. We have not cut or modified ANY triangles.',
'status':'SOURCE OPENED / MEASURED ORIGINAL LOWER BORDER / NO EDIT'}
(out/'checkpoint003_position_welded_scan_rim.json').write_text(json.dumps(report,indent=2))
assert report['candidate_matches_prior_136_vertex_rim'], 'FAIL-CLOSED original rim identification not verified'
