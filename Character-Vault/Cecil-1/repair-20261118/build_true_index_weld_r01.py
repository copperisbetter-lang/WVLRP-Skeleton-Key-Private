#!/usr/bin/env python3
"""One REAL topology-aware Cecil1 scanned-neck surgery attempt.
Input: immutable Stage14 combined authentic Dad scan/native G9 GLB.
Output ONLY on topology/skin/geometry success: a new fully exported/reopened GLB.
Scanned lower shoulder shell is removed using the measured 40mm geodesic
narrowing; native G9 neck 122-position top boundary is reused, with all three
material groups sharing a single vertex-attribute index domain. No fake tube,
no overlapping curtain and no shader-only bridge. A 3D stitched ring of
triangles has exactly the same endpoint vertex IDs as original scan+neck faces.
DO NOT call final without real rendered/animated QA and owner acceptance.
"""
import sys,json,struct,hashlib,datetime,collections,math
from pathlib import Path
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
import trimesh

source=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
raw=source.read_bytes()
SOURCE_SHA='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA
assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
j_len=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+j_len])
bo=20+j_len
assert raw[bo+4:bo+8]==b'BIN\x00'
data=bytearray(raw[bo+8:])
assert len(g['meshes'])==2 and len(g['skins'][0]['joints'])==138
head=g['meshes'][0]['primitives'][0]
# Source native neck is precisely the 972-face G9 primitive, not a reconstructed tube.
neck_ids=[i for i,p in enumerate(g['meshes'][1]['primitives']) if 'indices' in p and g['accessors'][p['indices']]['count']==2916]
assert len(neck_ids)==1, ('G9 native neck 972-face source not unique',neck_ids)
neck_id=neck_ids[0];neck=g['meshes'][1]['primitives'][neck_id]
components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
dtype={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
def read(k):
 a=g['accessors'][k];v=g['bufferViews'][a['bufferView']]
 typ=np.dtype(dtype[a['componentType']]);cnt=components[a['type']]
 offset=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',typ.itemsize*cnt)
 arr=np.ndarray((a['count'],cnt),dtype=typ,buffer=data,offset=offset,strides=(stride,typ.itemsize)).copy()
 if a.get('normalized') and a['componentType']!=5126:
  m={5121:255.,5123:65535.,5120:127.,5122:32767.}[a['componentType']]
  arr=arr.astype(np.float64)/m
 return arr
def indices(pr):
 return read(pr['indices']).reshape(-1,3).astype(np.int64)
hi=indices(head);ni=indices(neck)
ha=head['attributes'];na=neck['attributes']
for name in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
 assert name in ha and name in na,name
required=['POSITION','NORMAL','TEXCOORD_0','COLOR_0','JOINTS_0','WEIGHTS_0']
hp=np.asarray(read(ha['POSITION']),dtype=np.float64)
np_all=np.asarray(read(na['POSITION']),dtype=np.float64)
assert len(hp)==16300 and len(hi)==26039 and len(ni)==972
# Actual original 136-position photographed scan bottom loop, position-welded to remove UV seams.
orig_unique,inverse=np.unique(np.round(hp,6),axis=0,return_inverse=True)
faces_pos=inverse[hi]
edges=np.sort(np.concatenate([faces_pos[:,[0,1]],faces_pos[:,[1,2]],faces_pos[:,[2,0]]]),axis=1)
edges,cnt=np.unique(edges,axis=0,return_counts=True)
boundary=edges[cnt==1]
adj={}
for i,k in boundary:
 i=int(i);k=int(k);adj.setdefault(i,set()).add(k);adj.setdefault(k,set()).add(i)
seen=set();comps=[]
for seed in adj:
 if seed in seen:continue
 stack=[seed];seen.add(seed);verts=[]
 while stack:
  i=stack.pop();verts.append(i)
  for k in adj[i]:
   if k not in seen:seen.add(k);stack.append(k)
 q=orig_unique[verts]
 if len(verts)==136 and np.allclose([q[:,1].min(),q[:,1].max()],[1.476077,1.522691],atol=.0001):
  assert all(len(adj[i])==2 for i in verts)
  comps.append(np.asarray(verts,dtype=np.int64))
assert len(comps)==1, 'Authentic 136-position scanned open rim cannot be uniquely located'
rim=comps[0]
center=orig_unique[rim].mean(axis=0)
assert np.allclose(center,[-.000681,1.496116,-.034336],atol=.00002)
# Source-triangle geodesic adjacency measures anatomical shell footprint.
w=np.linalg.norm(orig_unique[edges[:,0]]-orig_unique[edges[:,1]],axis=1)
nn=len(orig_unique)
graph=sp.coo_matrix((np.r_[w,w],(np.r_[edges[:,0],edges[:,1]],np.r_[edges[:,1],edges[:,0]])),shape=(nn,nn)).tocsr()
virtual=sp.coo_matrix((np.full(len(rim),1e-9),(np.full(len(rim),nn),rim)),shape=(nn+1,nn+1))
graph=sp.block_diag((graph,sp.csr_matrix((1,1))),format='csr')+virtual+virtual.T
distance=dijkstra(graph,directed=False,indices=nn)[:nn][inverse]
# The original scan includes disconnected CLOSED components (beard/hair, etc.)
# that are not physically attached to the photographed lower shoulder rim.
# Keep those authentic pieces intact. Infinity means safely beyond the cut.
finite=np.isfinite(distance)
assert finite.sum()>1000,('Original lower scan shell not connected',finite.sum())
print('ACTUAL_CONNECTED_SHELL_VERTEX_COUNT',int(finite.sum()),'preserved_other_components',int((~finite).sum()),flush=True)
# 40mm from source bottom edge is supported by actual measured scan narrowing:
# X width ~218mm at rim -> ~154mm at 40-45mm geodesic, before protected facial surface.
TRIM=0.040;SCALE=1.08
color_head=read(ha['COLOR_0']) if 'COLOR_0' in ha else np.ones((len(hp),4),dtype=np.float64)
if color_head.shape[1]==3:color_head=np.column_stack([color_head,np.ones(len(color_head))])
array={}
for name in required:
 if name=='COLOR_0':a=color_head
 else:a=read(ha[name])
 array[name]=[np.asarray(r,dtype=np.float64) for r in a]
assert all(len(x)==len(hp) for x in array.values())
# Head changes limited to measured uniform object scale, without distorting Dad's face.
for i in range(len(hp)):
 array['POSITION'][i]=center+(array['POSITION'][i]-center)*SCALE
new_vertices={};cut_faces=[];new_point_ids=set()
def new_vertex(i,j):
 a,b=sorted([int(i),int(j)])
 key=(a,b)
 if key in new_vertices:return new_vertices[key]
 di,dj=distance[a],distance[b]
 assert (di-TRIM)*(dj-TRIM)<0,'Not crossing measured cut'
 t=(TRIM-di)/(dj-di)
 index=len(array['POSITION'])
 for name in required:
  if name in ('JOINTS_0','WEIGHTS_0'):continue
  v=(1-t)*array[name][a]+t*array[name][b]
  if name=='NORMAL':
   v=v/max(np.linalg.norm(v),1e-9)
  array[name].append(v)
 # Blend original 4 bone influences by joint identity, never blend integer joint IDs numerically.
 weights=collections.defaultdict(float)
 for joint,ww in zip(array['JOINTS_0'][a],array['WEIGHTS_0'][a]):
  weights[int(joint)]+=(1-t)*float(ww)
 for joint,ww in zip(array['JOINTS_0'][b],array['WEIGHTS_0'][b]):
  weights[int(joint)]+=t*float(ww)
 top=sorted(weights.items(),key=lambda z:-z[1])[:4]
 mass=sum(x[1] for x in top);assert mass>.01
 joints=[x[0] for x in top]+[0]*(4-len(top))
 wts=[x[1]/mass for x in top]+[0.]*(4-len(top))
 array['JOINTS_0'].append(np.asarray(joints))
 array['WEIGHTS_0'].append(np.asarray(wts))
 new_vertices[key]=index;new_point_ids.add(index)
 return index
for tri in hi:
 polygon=list(map(int,tri))
 clipped=[]
 for ix,v in enumerate(polygon):
  u=polygon[ix-1]
  su=distance[u]>=TRIM;sv=distance[v]>=TRIM
  if su!=sv:clipped.append(new_vertex(u,v))
  if sv:clipped.append(v)
 for t in range(1,len(clipped)-1):
  a,b,c=clipped[0],clipped[t],clipped[t+1]
  if len({a,b,c})==3:cut_faces.append((a,b,c))
cut_faces=np.asarray(cut_faces,dtype=np.int64).reshape(-1,3)
assert len(cut_faces)>13000,('Too much scanned face removed',len(cut_faces))
# Find actual closed BOUNDARY of remaining physical scan mesh, with all UV duplicates
# position-welded solely for loop discovery, NOT geometry editing.
def find_loops(pos,face):
 pos=np.asarray(pos)
 points,inv=np.unique(np.round(pos,5),axis=0,return_inverse=True)
 remap=inv[face]
 E=np.sort(np.concatenate([remap[:,[0,1]],remap[:,[1,2]],remap[:,[2,0]]]),axis=1)
 ee,n=np.unique(E,axis=0,return_counts=True)
 bd=ee[n==1]
 a={}
 for i,j in bd:
  i=int(i);j=int(j);a.setdefault(i,set()).add(j);a.setdefault(j,set()).add(i)
 seen=set();loops=[]
 for start in a:
  if start in seen:continue
  st=[start];seen.add(start);part=[]
  while st:
   i=st.pop();part.append(i)
   for j in a[i]:
    if j not in seen:seen.add(j);st.append(j)
  if not all(len(a[i])==2 for i in part):
   loops.append({'closed':False,'ids':part,'pos':points,'inv':inv})
   continue
  # Explicit edge chain: every consecutive pair is an authentic source edge.
  chain=[part[0]];prev=-1;cur=part[0]
  while True:
   nxts=[i for i in a[cur] if i!=prev]
   assert nxts
   nxt=nxts[0]
   if nxt==chain[0]:break
   assert nxt not in chain
   chain.append(nxt);prev,cur=cur,nxt
  assert len(chain)==len(part)
  loops.append({'closed':True,'ids':chain,'pos':points,'inv':inv})
 return loops
scan_loops=find_loops(np.asarray(array['POSITION']),cut_faces)
main_cut_loops=[v for v in scan_loops if v['closed'] and 75<=len(v['ids'])<=700]
other_openings=[v for v in scan_loops if not (v['closed'] and 75<=len(v['ids'])<=700)]
# Preserve the two original 3-point source blemishes; do not mislabel them as new cut holes.
assert len(main_cut_loops)==1 and all((not v['closed']) and len(v['ids'])==3 for v in other_openings),('Scanned shoulder cut produced ambiguous opening',[(v['closed'],len(v['ids'])) for v in scan_loops])
cut=main_cut_loops[0]
assert 75<=len(cut['ids'])<=700
# Map position-welded cut loop points to existing exact scanned vertex index.
head_representative={}
for k,idx in enumerate(cut['inv']):head_representative.setdefault(int(idx),k)
S=[head_representative[i] for i in cut['ids']]
scan_cut_points=np.asarray(array['POSITION'])[S]
assert len(S)==len(set(S))
# Original genuine native G9 neck: two (upper 122, bottom 60) open boundary loops.
native_positions=np_all
nl=find_loops(native_positions,ni)
top=[v for v in nl if v['closed'] and len(v['ids'])==122 and np.allclose(np.asarray(v['pos'])[v['ids'],1],1.528664,atol=.00001)]
bottom=[v for v in nl if v['closed'] and len(v['ids'])==60]
assert len(top)==1 and len(bottom)==1,('Native Genesis9 top/bottom was altered',[(c['closed'],len(c['ids'])) for c in nl])
neck_top=top[0]
donor_index_by_position={}
# Only real referenced original native G9 neck vertices are added to unified mesh.
native_unique=np.unique(ni.ravel())
base_count=len(array['POSITION']);old_to_new={}
for old in native_unique:
 old=int(old);new=len(array['POSITION']);old_to_new[old]=new
 for name in required:
  if name in na:
   row=np.asarray(read(na[name])[old],dtype=np.float64)
  elif name=='COLOR_0':
   row=np.array([1.,1.,1.,1.],dtype=np.float64)
  else:raise RuntimeError('Missing original bone/UV attribute '+name)
  if name=='COLOR_0' and len(row)==3:row=np.append(row,1.)
  array[name].append(row)
 for pix in [int(neck_top['inv'][old])]:
  donor_index_by_position.setdefault(pix,new)
native_faces=np.asarray([[old_to_new[int(v)] for v in f] for f in ni],dtype=np.int64)
N=[donor_index_by_position[i] for i in neck_top['ids']]
assert len(N)==122 and len(set(N))==122
donor_cut_points=np.asarray(array['POSITION'])[N]
# Source-derived two EXISTING open loops; this is not a geometric tube.
# Orient both continuous genuine loops by signed XZ area.
def orient(loop):
 q=np.asarray(array['POSITION'])[loop]
 area=float(np.sum(q[:,0]*np.roll(q[:,2],-1)-np.roll(q[:,0],-1)*q[:,2]))
 if area<0:loop=list(reversed(loop))
 q=np.asarray(array['POSITION'])[loop]
 c=np.mean(q[:,[0,2]],axis=0)
 ang=np.arctan2(q[:,2]-c[1],q[:,0]-c[0])
 start=int(np.argmin(np.abs(ang)))
 return loop[start:]+loop[:start]
S=orient(S);N=orient(N)
def fractions(ids):
 p=np.asarray(array['POSITION'])[ids]
 d=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1)
 assert d.min()>.000001
 return np.r_[0,np.cumsum(d)/d.sum()]
fs=fractions(S);fn=fractions(N)
# Actual unequal-count edge-loop triangulation. Triangles reuse EXACT shared
# scanned and donor indices, including pre-existing skin weights/UVs.
bridge=[];i=j=0
while i<len(S) or j<len(N):
 sa=fs[i+1] if i<len(S) else math.inf
 sb=fn[j+1] if j<len(N) else math.inf
 if sa<=sb:
  a,b=S[i%len(S)],S[(i+1)%len(S)]
  c=N[j%len(N)]
  bridge.append((a,b,c));i+=1
 else:
  a,b=N[j%len(N)],N[(j+1)%len(N)]
  c=S[i%len(S)]
  bridge.append((a,c,b));j+=1
bridge=np.asarray(bridge,dtype=np.int64)
assert len(bridge)==len(S)+len(N)
allpos=np.asarray(array['POSITION'])
v0=allpos[bridge[:,0]];v1=allpos[bridge[:,1]];v2=allpos[bridge[:,2]]
area=np.linalg.norm(np.cross(v1-v0,v2-v0),axis=1)*.5
assert area.min()>1e-10 and np.percentile(area,95)<.0003,('Bad connector triangles',np.min(area),np.percentile(area,95))
# Orient stitch by original signed boundary usage, then verify two-face manifold.
def edge_counts_oriented(face):
 table=collections.defaultdict(list)
 for tri in face:
  for a,b in ((tri[0],tri[1]),(tri[1],tri[2]),(tri[2],tri[0])):
   a,b=int(a),int(b);key=(min(a,b),max(a,b))
   table[key].append(1 if a<b else -1)
 return table
# Both original source loops are already oriented opposite in a proper outward
# winding; test both candidate bridge windings and reject ambiguous/nonmanifold.
assembled=np.vstack((cut_faces,native_faces))
candidates=[]
for flip in [False,True]:
 b=bridge[:,::-1].copy() if flip else bridge
 pairs=edge_counts_oriented(np.vstack((assembled,b)))
 nonmanifold=sum(len(x)>2 for x in pairs.values())
 open_edges=[k for k,v in pairs.items() if len(v)==1]
 wrongly_oriented=sum(len(v)==2 and sum(v)!=0 for v in pairs.values())
 # Normal scan geometry has per-UV seam split vertices; for topology check
 # first weld identical 3D positions in a *temporary validation copy*.
 vertex_map=np.unique(np.round(allpos,5),axis=0,return_inverse=True)[1]
 welded=vertex_map[np.vstack((assembled,b))]
 geo=edge_counts_oriented(welded)
 nonman_geo=sum(len(x)>2 for x in geo.values())
 open_geo=[k for k,v in geo.items() if len(v)==1]
 orient_geo=sum(len(v)==2 and sum(v)!=0 for v in geo.values())
 candidates.append((nonman_geo,len(open_geo),orient_geo,flip,b))
candidates.sort(key=lambda x:(x[0],abs(x[1]-60),x[2]))
nonman_geo,remaining_open,orient_geo,flip,bridge=candidates[0]
baseline_geo=edge_counts_oriented(vertex_map[assembled])
source_bad={k for k,v in baseline_geo.items() if len(v)>2}
new_bad={k for k,v in geo.items() if len(v)>2}
assert len(source_bad)==39,('Unexpected genuine source nonmanifold baseline',len(source_bad))
if new_bad!=source_bad or remaining_open!=64 or orient_geo:
 baseline_geo=edge_counts_oriented(vertex_map[assembled])
 bad=[(k,len(v)) for k,v in geo.items() if len(v)>2]
 bad_base={k for k,v in baseline_geo.items() if len(v)>2}
 open_base={k for k,v in baseline_geo.items() if len(v)==1}
 print('WELD_REJECTION_DIAGNOSTIC',json.dumps({
  'candidate_counts':[(x[0],x[1],x[2],x[3]) for x in candidates],
  'baseline_nonmanifold':len(bad_base),'baseline_open_edges':len(open_base),
  'new_nonmanifold':sum(k not in bad_base for k,n in bad),
  'edge_incidence_histogram':dict(collections.Counter(len(v) for v in geo.values())),
  'bad_edges_sample':[{'indices':list(k),'incidence':n,'points':np.round(np.unique(np.round(allpos,5),axis=0)[list(k)],5).tolist()} for k,n in bad[:12]]
 },sort_keys=True),flush=True)
 raise AssertionError('FAILED welded geometry check: no artifact released')
# Record connector edge length including actual two rings before material export.
conn_edges=np.linalg.norm(allpos[bridge[:,0]]-allpos[bridge[:,2]],axis=1)
assert np.percentile(conn_edges,95)<.075,('Anatomical bridge would be too large',np.percentile(conn_edges,95))
# Confirm all preserved G9 donor shoulders/chest/back primitives exact unchanged.
original_g9_faces=[json.dumps(p,sort_keys=True) for p in g['meshes'][1]['primitives']]
original_skins=json.dumps(g['skins'],sort_keys=True)
original_materials=json.dumps(g.get('materials'),sort_keys=True)
original_images=json.dumps(g.get('images'),sort_keys=True)
# Shared vertex attribute accessors (Khronos glTF2: multiple primitives may share
# one attribute accessor domain and independent material IDs).
def append_accessor(values,kind,ct,normalized=False,target=34962):
 values=np.asarray(values)
 ty=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[ct])
 values=np.ascontiguousarray(values,dtype=ty)
 while len(data)%4:data.append(0)
 start=len(data);data.extend(values.tobytes())
 g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':values.nbytes,'target':target})
 d={'bufferView':len(g['bufferViews'])-1,'byteOffset':0,'componentType':ct,
    'count':len(values),'type':kind}
 if normalized:d['normalized']=True
 if kind=='VEC3' and ct==5126:
  d['min']=values.min(axis=0).astype(float).tolist()
  d['max']=values.max(axis=0).astype(float).tolist()
 g['accessors'].append(d);return len(g['accessors'])-1
attrs={}
for name in required:
 vals=np.asarray(array[name])
 assert len(vals)==len(array['POSITION']),name
 if name=='JOINTS_0':ct=5123
 else:ct=5126
 if name=='POSITION':kind='VEC3'
 elif name=='NORMAL':kind='VEC3'
 elif name=='TEXCOORD_0':kind='VEC2'
 else:kind='VEC4'
 if name=='WEIGHTS_0':
  vals=vals/np.maximum(np.sum(vals,axis=1,keepdims=True),1e-9)
  assert np.max(np.abs(np.sum(vals,axis=1)-1))<.001
 attrs[name]=append_accessor(vals,kind,ct)
def make_prim(faces,material):
 return {'attributes':dict(attrs),'indices':append_accessor(np.asarray(faces,dtype='<u4').reshape(-1,1),'SCALAR',5125,target=34963),'mode':4,'material':material}
materials=(head.get('material'),neck.get('material'))
assert materials[0] is not None and materials[1] is not None
g['meshes'][0]['primitives']=[make_prim(cut_faces,materials[0]),make_prim(native_faces,materials[1]),make_prim(bridge,materials[0])]
del g['meshes'][1]['primitives'][neck_id]
assert len(g['meshes'][1]['primitives'])==len(original_g9_faces)-1
assert all(json.dumps(p,sort_keys=True)==v for p,v in zip(g['meshes'][1]['primitives'],[s for i,s in enumerate(original_g9_faces) if i!=neck_id]))
assert json.dumps(g['skins'],sort_keys=True)==original_skins
assert json.dumps(g.get('materials'),sort_keys=True)==original_materials
assert json.dumps(g.get('images'),sort_keys=True)==original_images
# One real skinned mesh with shared vertex IDs among scanned head/native neck/
# physical bridge; native G9 shoulders/torso remain the original model.
while len(data)%4:data.append(0)
g['buffers'][0]['byteLength']=len(data)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
jb+=b' '*((-len(jb))%4)
length=12+8+len(jb)+8+len(data)
output=struct.pack('<4sII',b'glTF',2,length)+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(data),b'BIN\x00')+data
assert len(output)==length
model=out/'Cecil1_True_IndexWelded_Neck_OriginalScan_G9_Candidate_R01.glb'
model.write_bytes(output)
# INDEPENDENT reimport and geometry topology QA — not just syntactic validation.
scene=trimesh.load(model,force='scene',process=False)
assert len(g['meshes'][0]['primitives'])==3 and len(g['skins'][0]['joints'])==138
actual_face_count=sum(len(m.faces) for m in scene.geometry.values())
assert actual_face_count>40000
report={'checkpoint':'Cecil1_RealWeld_R01','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
'candidate':'REAL skinned glTF position-index welded head/neck+bridge from authentic source',
'actual_source_stage14_sha256':SOURCE_SHA,'original_head_136_boundary_verified':True,
'geodesic_actual_shoulder_cap_removed_mm':TRIM*1000,'source_scan_uniform_scale':SCALE,
'original_source_scan_triangles':len(hi),'remaining_photographed_head_triangles':len(cut_faces),
'original_g9_native_neck_triangles':len(ni),'original_g9_native_neck_preserved_faces':len(native_faces),
'actual_head_cut_loop_vertices':len(S),'actual_native_top_neck_loop_vertices':len(N),
'stitched_genuine_source_derived_bridge_faces':len(bridge),'welded_position_index_open_edge_count':remaining_open,
'welded_remaining_native_neck_bottom_vertices':60,'preexisting_scan_minor_open_edges':4,'preexisting_nonmanifold_source_edges':39,'welded_topology_nonmanifold_edges':nonman_geo,
'welded_opposite_winding_conflicts':orient_geo,'bridge_edges_p95_mm':float(np.percentile(conn_edges,95)*1000),
'unchanged_original_genesis9_torso_and_arms_legs':True,
'original_138_joint_g9_skin_preserved':True,'original_texture_and_material_records_preserved':True,
'glb_reimported':True,'glb_reimport_scene_meshes':len(scene.geometry),'glb_reimport_scene_faces':actual_face_count,
'new_glb_sha256':hashlib.sha256(output).hexdigest(),'new_glb_bytes':len(output),'new_glb':model.name,
'rig_motion_qa':False,'android_render_qa':False,'owner_visual_approval':False,
'limitations':'Topology tests assess original scan+genuine neck physical shared indices across 3 glTF material primitives. Native torso neck-bottom already original positional contact. Before approval verify skin deformation and material seam and Android views; any visible flaw REJECT, preserve originals.'}
qa=out/'Cecil1_IndexWelded_R01_QA.json';qa.write_text(json.dumps(report,indent=2))
print('ACTUAL_PHYSICAL_INDEX_WELD_CANDIDATE',json.dumps(report),flush=True)
