"""Dad Stage13 correct naked mesh, no artificial connector/garment.
Replicate the exact *verified visually cleaner* Stage11 PHOTO SCAN TRIM ONLY,
keeping Genesis9's authentic original anatomical neck as the visible
connection. Avoid white square created by the failed synthetic connector.
No actual weld is claimed; original Stage3 always preserved.
"""
from pathlib import Path
import struct,json,hashlib,math
SRC=Path('/tmp/dad-stage13-in/Dad_G9_Stage3_Lowered_18mm_Working.glb')
OUT=Path('/tmp/dad-stage13-out');OUT.mkdir(exist_ok=True,parents=True)
SOURCE_SHA='9915d7b11032fb6f733f0e8e43eaaa1eb2fe96f18f8b72615baf0b0ac8919981'
b=SRC.read_bytes()
assert hashlib.sha256(b).hexdigest()==SOURCE_SHA
assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
J=struct.unpack_from('<I',b,12)[0]
g=json.loads(b[20:20+J]);pos=20+J+8
assert b[pos-4:pos]==b'BIN\x00'
bin=bytearray(b[pos:])
def accessor(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 fmt={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]
 unit=struct.calcsize(fmt);stride=v.get('byteStride',unit*m)
 base=v.get('byteOffset',0)+a.get('byteOffset',0)
 return [struct.unpack_from('<'+fmt*m,bin,base+k*stride) for k in range(a['count'])]
assert len(g['skins'][0]['joints'])==138
assert g['nodes'][138]['mesh']==0 and g['nodes'][139]['mesh']==1
assert len(g['meshes'])==2, 'Source must have zero added synthetic bridge meshes'
scan=g['meshes'][0]['primitives'][0]
scan_p=accessor(scan['attributes']['POSITION'])
idx=[v[0] for v in accessor(scan['indices'])]
assert len(scan_p)==16300 and len(idx)//3>28000
def cut(p):
 t=max(0.,min(1.,(.05-p[2])/.15))
 return 1.471+0.041*(t*t*(3-2*t))
kept=[];deleted=0
for k in range(0,len(idx),3):
 t=idx[k:k+3]
 if all(scan_p[i][1]>=cut(scan_p[i]) for i in t):
  kept.extend(t)
 else:
  deleted+=1
assert 500<deleted<10000,deleted
while len(bin)%4:bin.append(0)
start=len(bin)
for n in kept:bin.extend(struct.pack('<I',n))
g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(kept)*4,'target':34963})
newview=len(g['bufferViews'])-1
g['accessors'].append({'bufferView':newview,'byteOffset':0,'componentType':5125,
                      'count':len(kept),'type':'SCALAR'})
scan['indices']=len(g['accessors'])-1
g['buffers'][0]['byteLength']=len(bin)
jsonbytes=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
jsonbytes+=b' '*((-len(jsonbytes))%4)
total=12+8+len(jsonbytes)+8+len(bin)
output=(struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(jsonbytes),b'JSON')+
        jsonbytes+struct.pack('<I4s',len(bin),b'BIN\x00')+bin)
assert len(output)==total
g2=json.loads(output[20:20+struct.unpack_from('<I',output,12)[0]])
assert len(g2['meshes'])==2 and len(g2['skins'][0]['joints'])==138
assert g2['meshes'][0]['primitives'][0]['indices']==len(g2['accessors'])-1
file=OUT/'Dad_Stage13_Clean_Bare_Neck_NO_CONNECTOR.glb'
file.write_bytes(output)
qa={'version':'Stage13 original Dad neck + real native G9 skin ONLY; no fake connector',
 'source_stage3_GLTF_sha256':SOURCE_SHA,'source_head_and_G9_untouched_vertex_coordinates':True,
 'source_head_face_beard_and_throat_UVs_materials_unchanged':True,
 'source_G9_rig_joints':138,'native_original_source_meshes':2,'new_synthetic_meshes':0,
 'actual_original_photo_mesh_triangles_kept':len(kept)//3,
 'ragged_back_scan_triangles_excluded':deleted,
 'surgery_localized_to_original_lower_rear_scan_indices':True,
 'shirt_added':False,'neck_watertight_stitch':False,'animation_QA_passed':False,
 'owner_approved':False,'source_GLTF_immutable_backup':True,
 'stage13_binary_sha256':hashlib.sha256(output).hexdigest(),'bytes':len(output)}
(OUT/'STAGE13_REAL_BARE_SCAN_TRIM_QA.json').write_text(json.dumps(qa,indent=2))
print('DAD_STAGE13_ACTUAL_ORIGINAL_SKIN_2_MESH_NO_CONNECTOR',json.dumps(qa),flush=True)
