#!/usr/bin/env python3
"""Read real original Dad + G9 + original Stage14 carrier; report actual surface topology.
NO MESH EDITS.  Fail closed instead of guessing geometry or alignment."""
import json,hashlib,struct,datetime
from pathlib import Path
import numpy as np,trimesh
from scipy.spatial import cKDTree
root=Path('/tmp/cecil1/input')
dst=Path('Character-Vault/Cecil-1/repair-20261118')
def get(name):
 b=(root/name).read_bytes();assert b[:4]==b'glTF'
 n=struct.unpack_from('<I',b,12)[0];assert b[16:20]==b'JSON'
 g=json.loads(b[20:20+n]);return b,g
head,hg=get('Dad_Original_Head.glb')
body,bg=get('Cecil_1_Genesis9_Clean_Male.glb')
stage,sg=get('Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb')
assert hashlib.sha256(stage).hexdigest()=='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
def scene(p):
 return trimesh.load(root/p,force='scene',process=False)
head_scene=scene('Dad_Original_Head.glb')
body_scene=scene('Cecil_1_Genesis9_Clean_Male.glb')
stage_scene=scene('Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb')
h=list(head_scene.geometry.values())[0]
# Extract open edges from real scan triangles, directly from source face indices.
edge_use=h.edges_unique_inverse
counts=np.bincount(edge_use,minlength=len(h.edges_unique))
boundary_edge=h.edges_unique[counts==1]
adj={}
for a,b in boundary_edge:
 adj.setdefault(int(a),set()).add(int(b));adj.setdefault(int(b),set()).add(int(a))
components=[];seen=set()
for seed in adj:
 if seed in seen:continue
 stack=[seed];verts=[];seen.add(seed)
 while stack:
  u=stack.pop();verts.append(u)
  for v in adj[u]:
   if v not in seen:seen.add(v);stack.append(v)
 points=np.asarray(h.vertices[verts])
 components.append({'edge_vertices':len(verts),'closed':all(len(adj[u])==2 for u in verts),'bounds':np.vstack((points.min(axis=0),points.max(axis=0))).tolist(),'centroid':points.mean(axis=0).tolist()})
components.sort(key=lambda x:-x['edge_vertices'])
out={'checkpoint':'Cecil1_20261118_real_source_boundary_and_stage14_alignment','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_sha256':{'head':hashlib.sha256(head).hexdigest(),'clean_g9':hashlib.sha256(body).hexdigest(),'stage14':hashlib.sha256(stage).hexdigest()},'head_open_edge_count':int(len(boundary_edge)),'original_head_boundary_components':components,'scene_nodes':{},'status':'MEASURED; NO MESH EDIT','owner_visual_approved':False}
for key,sc in [('head',head_scene),('clean_g9',body_scene),('stage14',stage_scene)]:
 nodes=[]
 for nod in sc.graph.nodes_geometry:
  M,geom_name=sc.graph[nod]; geom=sc.geometry[geom_name]
  mins,maxs=geom.bounds
  nodes.append({'node':nod,'geometry':geom_name,'vertex_count':len(geom.vertices),'triangle_count':len(geom.faces),'matrix':np.round(M,7).tolist(),'local_bounds':np.round([mins,maxs],7).tolist()})
 out['scene_nodes'][key]=nodes[:30]
print('ACTUAL_SCAN_OPEN_BOUNDARY',[(x['edge_vertices'],x['closed']) for x in components],flush=True)
print('STAGE14_NODES',len(stage_scene.graph.nodes_geometry), 'MESHES',len(sg.get('meshes',[])),flush=True)
for n in out['scene_nodes']['stage14']:
 print('STAGE14_MESH',n['geometry'],'triangles',n['triangle_count'],'worldTransform',n['matrix'][:3],flush=True)
# For safety, this checkpoint only establishes real topology and alignment.
# Blender bridge and nearest-face weight transfer demand compatible surfaces.
out['next']='Compare actual scanned open boundary in combined Stage14 space against clean native G9 upper-neck/shoulder cut. Only then trim local native head and rework actual matched shared seam; no synthetic tube or guessed 50mm translation.'
(dst/'checkpoint002_real_head_boundary_stage14_geometry.json').write_text(json.dumps(out,indent=2))
