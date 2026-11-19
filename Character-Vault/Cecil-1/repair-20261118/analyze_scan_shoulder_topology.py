#!/usr/bin/env python3
"""Source-only scanned shell diagnostic; identifies safe shoulder-cap trim region
using authentic source geodesic contour and native donor triangle distances.
No mesh changes or viewer changes permitted in this script."""
from pathlib import Path
import json,hashlib,datetime
import numpy as np
import trimesh,scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
src=Path('/tmp/cecil1/source/Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
sc=trimesh.load(src,force='scene',process=False)
assert 'Mesh_0' in sc.geometry
mesh=sc.geometry['Mesh_0']
p=np.asarray(mesh.vertices,dtype=np.float64)
face=np.asarray(mesh.faces,dtype=np.int64)
unique,inv=np.unique(np.round(p,6),axis=0,return_inverse=True)
faces=inv[face]
edges=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1)
ed,cnt=np.unique(edges,axis=0,return_counts=True)
open_edges=ed[cnt==1]
adj={}
for a,b in open_edges:
 a=int(a);b=int(b);adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
components=[];seen=set()
for seed in adj:
 if seed in seen:continue
 stack=[seed];seen.add(seed);vertices=[]
 while stack:
  i=stack.pop();vertices.append(i)
  for j in adj[i]:
   if j not in seen:seen.add(j);stack.append(j)
 q=unique[vertices]
 components.append({'ids':vertices,'n':len(vertices),'closed':all(len(adj[z])==2 for z in vertices),'bounds':np.asarray([q.min(0),q.max(0)]).tolist()})
rims=[c for c in components if c['n']==136 and np.allclose(np.asarray(c['bounds'])[:,1],[1.476077,1.522691],atol=.0001)]
assert len(rims)==1, 'Real photographed scan lower border must have one 136-point loop'
rim=np.asarray(rims[0]['ids'])
# This is actual scanned triangle mesh adjacency, not fabricated cylinders.
all_edges=np.unique(edges,axis=0)
weights=np.linalg.norm(unique[all_edges[:,0]]-unique[all_edges[:,1]],axis=1)
n=len(unique)
graph=sp.coo_matrix((np.concatenate([weights,weights]),(np.r_[all_edges[:,0],all_edges[:,1]],np.r_[all_edges[:,1],all_edges[:,0]])),shape=(n,n)).tocsr()
from scipy.sparse.csgraph import shortest_path
# Dijkstra with min distance to any rim point; connect virtual source 0.001 micron.
sources=sp.coo_matrix((np.full(len(rim),1e-9), (np.full(len(rim),n),rim)), shape=(n+1,n+1))
up=sp.block_diag((graph,sp.csr_matrix((1,1))),format='csr')
up=up+sources+sources.T
dist=dijkstra(up,directed=False,indices=n)[:n]
# nearest-position to original mesh mapped to graph index
dverts=dist[inv]
candidates=[]
for a,b in zip(np.arange(0,.08,.005),np.arange(.005,.085,.005)):
 mask=(dverts>=a)&(dverts<b)
 q=p[mask]
 if len(q)==0:continue
 center=np.median(q,axis=0)
 candidates.append({'geodesic_ring_mm':[int(round(a*1000)),int(round(b*1000))],'point_count':len(q),
 'actual_source_y_min_med_max_m':np.percentile(q[:,1],[0,50,100]).round(6).tolist(),
 'actual_source_x_p02_p98_m':np.percentile(q[:,0],[2,98]).round(6).tolist(),
 'actual_source_z_p02_p98_m':np.percentile(q[:,2],[2,98]).round(6).tolist(),
 'center_m':np.round(center,6).tolist(),
 'normal_direction_p50':np.median(np.asarray(mesh.vertex_normals)[mask],axis=0).round(4).tolist()})
bands=[]
for lo in np.arange(1.47,1.67,.01):
 q=p[(p[:,1]>=lo)&(p[:,1]<lo+.01)]
 if len(q)<4:continue
 bands.append({'y_interval_m':[round(lo,3),round(lo+.01,3)],'point_count':len(q),'x_width_p98_p02_m':round(float(np.percentile(q[:,0],98)-np.percentile(q[:,0],2)),5),'z_depth_p98_p02_m':round(float(np.percentile(q[:,2],98)-np.percentile(q[:,2],2)),5)})
donor={}
for name,m in sc.geometry.items():
 if name=='Mesh_0':continue
 verts=np.asarray(m.vertices);f=np.asarray(m.faces)
 cover=np.mean(verts[f],axis=1)
 region=(cover[:,1]>=1.43)&(cover[:,1]<=1.60)
 v=verts[np.unique(f[region].ravel())] if region.any() else np.empty((0,3))
 donor[name]={'faces_total':len(f),'faces_y_143_to_160':int(region.sum()),
 'actual_roi_bounds_m':np.asarray([v.min(0),v.max(0)]).round(6).tolist() if len(v) else None}
result={'checkpoint':'Cecil1_20261118_geometry_preserving_surgical_cut_preflight','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
'original_source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
'actual_136_point_lower_boundary':rims[0]['bounds'],'full_scan_faces':len(face),
'position_welded_actual_scan_vertices':len(unique),'geodesic_shell_rings':candidates,
'global_height_cross_sections':bands,
'original_donor_primitive_roi':donor,
'geometry_edited':False,
'next':'Review shoulder-shell geodesic rings and genuine donor neck/torso connectivity, then choose protected upper-neck cut candidate only if an actual closed boundary and valid matching donor contour exist. Do not generate a curtain or invent closed donor loops.'}
out=Path('Character-Vault/Cecil-1/repair-20261118/checkpoint006_scan_shoulder_trim_topology.json')
out.write_text(json.dumps(result,indent=2))
print('ACTUAL_SCAN_SHOULDER_RING_PREFLIGHT',json.dumps({'rings':candidates[:10], 'donor':donor}),flush=True)
