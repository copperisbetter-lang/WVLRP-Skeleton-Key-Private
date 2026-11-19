#!/usr/bin/env python3
"""Rebuild immutable Dad original photographed scan ALL faces into original Stage14 world.
No cutting of the scanned head OR Genesis 9 body. Private restoration baseline only.
NOT a final head/body fit; do not present as owner-approved model.
"""
import json,struct,sys,hashlib,datetime
from pathlib import Path
import numpy as np,trimesh
from scipy.spatial import cKDTree
original,stage,reg,out=map(Path,sys.argv[1:5])
out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(original)=='9b65dc8954a4b9ea62f1fa4f81959749c4382ac65a80fae805511b088ece5bb3'
assert sha(stage)=='937b7507d0e75fad2d3b2a49d56b71cf7c994f8397d8a76f06ddb07444c95abc'
def parse(path):
 b=path.read_bytes();assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
 n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);o=20+n
 assert b[o+4:o+8]==b'BIN\\x00'
 size=struct.unpack_from('<I',b,o)[0]
 return g,bytearray(b[o+8:o+8+size])
sg,sdata=parse(original)
g,data=parse(stage)
ra=sg['meshes'][0]['primitives'][0]
h=g['meshes'][0]['primitives'][0]
assert len(sg['meshes'])==1 and len(sg['skins'][0]['joints'])==23
assert len(g['skins'][0]['joints'])==138 and len(g['meshes'])==2
sizes={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
def read(glb,raw,acc):
 a=glb['accessors'][acc];v=glb['bufferViews'][a['bufferView']]
 dt=np.dtype(dtype[a['componentType']]);count=sizes[a['type']]
 ofs=v.get('byteOffset',0)+a.get('byteOffset',0)
 step=v.get('byteStride',dt.itemsize*count)
 return np.ndarray((a['count'],count),dtype=dt,buffer=raw,offset=ofs,strides=(step,dt.itemsize)).copy()
p=read(sg,sdata,ra['attributes']['POSITION']).astype(float)
normal=read(sg,sdata,ra['attributes']['NORMAL']).astype(float)
uv=read(sg,sdata,ra['attributes']['TEXCOORD_0'])
color=read(sg,sdata,ra['attributes']['COLOR_0'])
orig_f=read(sg,sdata,ra['indices']).reshape(-1,3).astype(np.uint32)
assert len(p)==16298 and len(orig_f)==28717
alignment=json.loads(reg.read_text())['candidate_transformations'][0]
assert alignment['source_positions_within_0_25mm']==16298
scale=float(alignment['scale'])
R=np.asarray(alignment['rotation_local_to_stage14'])
trans=np.asarray(alignment['translation_m'])
assert abs(np.linalg.det(R)-1)<1e-5 and .25<scale<.35
positions=(scale*p@R+trans).astype(np.float32)
normals=(normal@R)
normals=(normals/np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-12)).astype(np.float32)
oldpos=read(g,data,h['attributes']['POSITION']).astype(float)
assert len(oldpos)==16300
dist,near=cKDTree(oldpos).query(positions)
assert dist.max()<1e-6,('Unable to transfer original G9 rig weights',dist.max())
joints=read(g,data,h['attributes']['JOINTS_0'])[near]
weights=read(g,data,h['attributes']['WEIGHTS_0'])[near]
assert weights.shape==(16298,4) and np.max(np.abs(weights.sum(axis=1)-1))<.005
# Source photo's own original texture UV and vertex colors remain unchanged.
# Both models use the same original Tripo material name and preserved photo slot.
assert sg['materials'][ra['material']]['name']==g['materials'][h['material']]['name']
orig_g9=json.dumps(g['meshes'][1],sort_keys=True)
orig_skin=json.dumps(g['skins'],sort_keys=True)
orig_material=json.dumps(g['materials'],sort_keys=True)
orig_images=json.dumps(g.get('images'),sort_keys=True)
def append(arr,component,kind,target=34962):
 dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[component]
 arr=np.ascontiguousarray(arr,dtype=np.dtype(dt))
 while len(data)%4:data.append(0)
 o=len(data);data.extend(arr.tobytes())
 g['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':arr.nbytes,'target':target})
 ac={'bufferView':len(g['bufferViews'])-1,'componentType':component,
     'count':len(arr),'type':kind}
 if kind=='VEC3' and component==5126:
  ac['min']=arr.min(axis=0).astype(float).tolist();ac['max']=arr.max(axis=0).astype(float).tolist()
 g['accessors'].append(ac)
 return len(g['accessors'])-1
newattr={
 'POSITION':append(positions,5126,'VEC3'),
 'NORMAL':append(normals,5126,'VEC3'),
 'TEXCOORD_0':append(uv,5126,'VEC2'),
 'JOINTS_0':append(joints,5121,'VEC4'),
 'WEIGHTS_0':append(weights,5126,'VEC4'),
 'COLOR_0':append(color,5126,'VEC3')}
g['meshes'][0]['primitives']=[{'attributes':newattr,'indices':append(orig_f.reshape(-1,1),5125,'SCALAR',target=34963),'material':h['material'],'mode':4}]
assert json.dumps(g['meshes'][1],sort_keys=True)==orig_g9
assert json.dumps(g['skins'],sort_keys=True)==orig_skin
assert json.dumps(g['materials'],sort_keys=True)==orig_material
assert json.dumps(g.get('images'),sort_keys=True)==orig_images
g['buffers'][0]['byteLength']=len(data)
while len(data)%4:data.append(0)
b=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
b+=b' '*((-len(b))%4)
size=12+8+len(b)+8+len(data)
glb=struct.pack('<4sII',b'glTF',2,size)+struct.pack('<I4s',len(b),b'JSON')+b+struct.pack('<I4s',len(data),b'BIN\\x00')+data
assert len(glb)==size
path=out/'Dad_Cecil1_UNCUT_OriginalHead_RealG9_Donor_BASELINE.glb'
path.write_bytes(glb)
model=trimesh.load(path,force='scene',process=False)
assert len(model.geometry)>=7
new_head=model.geometry['Mesh_0']
assert len(new_head.vertices)==16298 and len(new_head.faces)==28717
assert np.max(np.linalg.norm(np.asarray(new_head.vertices)-positions,axis=1))<.000001
assert np.array_equal(np.asarray(new_head.faces),orig_f)
qa={'source_original_photogrammetry_sha256':sha(original),'reference_stage14_sha256':sha(stage),
 'original_photographed_head_all_vertices_preserved':16298,
 'original_photographed_head_all_triangles_preserved':28717,
 'original_photo_uv_and_vertex_colors_preserved':True,
 'actual_stage14_rig_weight_transfer_error_max_mm':float(dist.max()*1000),
 'original_genesis9_body_glTF_unchanged':True,'original_138_joint_skin_unchanged':True,
 'original_material_and_image_references_unchanged':True,
 'geometry_cut_or_deleted':False,'head_scale_from_verified_registration':scale,
 'reimported_real_glb':True,'candidate_glb':path.name,'candidate_glb_bytes':path.stat().st_size,
 'candidate_glb_sha256':sha(path),'date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'UNCUT ORIGINAL HEAD RESTORATION BASELINE ONLY. G9 donor contact/overlap not repaired. Not a visual-approved anatomical head-to-body fit. Rig animation and actual renders unverified. PRIVATE.'}
(out/'Cecil1_UNCUT_Restore_Baseline_QA.json').write_text(json.dumps(qa,indent=2))
print('ORIGINAL_HEAD_FULLY_RESTORED_UNCUT',json.dumps(qa),flush=True)
