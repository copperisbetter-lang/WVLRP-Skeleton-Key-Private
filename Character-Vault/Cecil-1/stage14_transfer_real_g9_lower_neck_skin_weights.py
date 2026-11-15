"""Stage14: fix actual Dad neck seam's G9 skinning under head turns.
Source Stage13 had good clean neutral geometry but failed +/-14° head yaw:
lower photogrammetry scan followed neck/head too far from original native
Genesis9 shoulder skin. Transfer ORIGINAL G9 neck/shoulder vertex weighting
into bottom of Dad scan, fade to untouched source head weights up the neck.
No shirt, no fake neck patch, no vertex/UV/photographic face changes.
"""
from pathlib import Path
import struct,json,math,hashlib,collections
SRC=Path('/tmp/dad-stage14-input/Dad_Stage13_Clean_Bare_Neck_NO_CONNECTOR.glb')
OUT=Path('/tmp/dad-stage14-output');OUT.mkdir(parents=True,exist_ok=True)
SHA='8524c36fe86c78f6939fca129fe96623300d80578e197a18f8abef29f9f96bba'
b=SRC.read_bytes()
assert hashlib.sha256(b).hexdigest()==SHA
assert b[:4]==b'glTF'
J=struct.unpack_from('<I',b,12)[0]
g=json.loads(b[20:20+J])
BSTART=20+J+8
blob=bytearray(b[BSTART:])
assert len(g['skins'][0]['joints'])==138 and len(g['meshes'])==2
assert g['nodes'][138]['mesh']==0 and g['nodes'][139]['mesh']==1
types={5121:('B',1),5123:('H',2),5125:('I',4),5126:('f',4)}
ncomp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def get(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 fmt,sz=types[a['componentType']];n=ncomp[a['type']]
 base=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',n*sz)
 return [struct.unpack_from('<'+fmt*n,blob,base+stride*k) for k in range(a['count'])]
def add(vals,ct,typ,kind=34962):
 fmt,sz=types[ct];n=ncomp[typ]
 assert all(len(x)==n for x in vals)
 data=b''.join(struct.pack('<'+fmt*n,*tuple(row)) for row in vals)
 while len(blob)%4:blob.append(0)
 start=len(blob);blob.extend(data)
 g['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(data),'target':kind})
 g['accessors'].append({'bufferView':len(g['bufferViews'])-1,'byteOffset':0,
      'componentType':ct,'count':len(vals),'type':typ})
 return len(g['accessors'])-1
scan=g['meshes'][0]['primitives'][0]
coords=get(scan['attributes']['POSITION'])
oldjs=get(scan['attributes']['JOINTS_0'])
oldws=get(scan['attributes']['WEIGHTS_0'])
assert len(coords)==len(oldjs)==len(oldws)==16300
bone_nodes=g['skins'][0]['joints']
bone_names=[g['nodes'][i].get('name','') for i in bone_nodes]
print('STAGE14_ACTUAL_BONES',[name for name in bone_names if any(x in name.lower() for x in ('neck','spine','clav','shoulder'))],flush=True)
assert 'DAZ_G9_spine4' in bone_names and 'DAZ_G9_neck1' in bone_names
# Full available donor G9 geometry in genuine existing 138-joint skinned base,
# not invented joint weights or bones.
donors=[]
for prim in g['meshes'][1]['primitives']:
 if not all(k in prim['attributes'] for k in ('POSITION','JOINTS_0','WEIGHTS_0')):continue
 pp=get(prim['attributes']['POSITION'])
 jj=get(prim['attributes']['JOINTS_0'])
 ww=get(prim['attributes']['WEIGHTS_0'])
 for p,j,w in zip(pp,jj,ww):
  if 1.385<p[1]<1.535 and abs(p[0])<.235 and abs(p[2])<.20:
   donors.append((p,j,w))
assert len(donors)>150,len(donors)
# 3D grid of real neck and shoulder body vertices for exact nearest skin weight.
CELL=.034
grid=collections.defaultdict(list)
def cell(p):return tuple(math.floor(float(x)/CELL) for x in p)
for p,j,w in donors:grid[cell(p)].append((p,j,w))
def nearest(p):
 base=cell(p);best=None;d2best=.16**2
 for i in range(-4,5):
  for j in range(-4,5):
   for k in range(-4,5):
    for q,ji,w in grid.get((base[0]+i,base[1]+j,base[2]+k),()):
     d2=sum((float(q[c])-float(p[c]))**2 for c in range(3))
     if d2<d2best:best=(q,ji,w);d2best=d2
 return best,math.sqrt(d2best)
def clamp(t):return max(0.,min(1.,t))
def blend(original_j,original_w,body_j,body_w,t):
 weights=collections.defaultdict(float)
 for j,w in zip(original_j,original_w):weights[int(j)]+=float(w)*t
 for j,w in zip(body_j,body_w):weights[int(j)]+=float(w)*(1-t)
 vals=sorted(weights.items(),key=lambda z:z[1],reverse=True)[:4]
 total=sum(w for j,w in vals)
 assert total>.08
 vals=[(j,w/total) for j,w in vals]
 return (tuple([j for j,w in vals]+[0]*(4-len(vals))),
         tuple([w for j,w in vals]+[0.]*(4-len(vals))))
newj=[];neww=[];changed=0;nearest_dists=[]
for p,j,w in zip(coords,oldjs,oldws):
 z=p[1]
 if z>=1.570:
  newj.append(j);neww.append(w);continue
 low=1.476;high=1.570
 t=clamp((z-low)/(high-low))
 t=t*t*(3-2*t)
 donor,d=nearest(p)
 if donor is None:
  newj.append(j);neww.append(w);continue
 nearest_dists.append(d)
 d_p,d_j,d_w=donor
 nj,nw=blend(j,w,d_j,d_w,t)
 newj.append(nj);neww.append(nw)
 if nj!=j or any(abs(float(a)-float(bb))>1e-5 for a,bb in zip(nw,w)):changed+=1
assert 300<changed<7000,changed
assert len(newj)==len(coords)
# Original weight JOINT format is preserved byte width and direct rig references.
j_ct=g['accessors'][scan['attributes']['JOINTS_0']]['componentType']
w_ct=g['accessors'][scan['attributes']['WEIGHTS_0']]['componentType']
assert j_ct in (5121,5123) and w_ct==5126
scan['attributes']['JOINTS_0']=add(newj,j_ct,'VEC4')
scan['attributes']['WEIGHTS_0']=add(neww,w_ct,'VEC4')
# Protect exact original photographic geometry and materials (only skin weight
# accessors on lower scan changed). G9 body source and joints remain untouched.
g['buffers'][0]['byteLength']=len(blob)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf-8')
jb+=b' '*((-len(jb))%4)
blob.extend(b'\x00'*((-len(blob))%4))
g['buffers'][0]['byteLength']=len(blob)
jb=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf-8')
jb+=b' '*((-len(jb))%4)
total=12+8+len(jb)+8+len(blob)
out=(struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(jb),b'JSON')+
     jb+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
assert total==len(out)
newg=json.loads(out[20:20+struct.unpack_from('<I',out,12)[0]])
assert len(newg['skins'][0]['joints'])==138 and len(newg['meshes'])==2
assert newg['meshes'][0]['primitives'][0]['attributes']['POSITION']==scan['attributes']['POSITION']
assert newg['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0']==scan['attributes']['TEXCOORD_0']
assert newg['meshes'][1]==g['meshes'][1]
dest=OUT/'Dad_Stage14_NativeG9_Lower_Neck_Weight_Fit.glb'
dest.write_bytes(out)
qa={'source_stage13_sha256':SHA,'native_G9_bone_count':138,
 'scan_photo_original_vertex_positions_UV_materials_unchanged':True,
 'G9_native_donor_body_mesh_and_weights_unchanged':True,
 'new_synthetic_connector_meshes':0,'shirt_added':False,
 'native_lower_scan_weights_transferred_from_nearest_G9':changed,
 'weight_blend_z_low':1.476,'weight_blend_z_high':1.570,
 'median_body_donor_distance_m':sorted(nearest_dists)[len(nearest_dists)//2],
 'source_head_top_and_face_above_1p570_unchanged':True,
 'GLB_structural_reimport_parse':True,
 'real_14_degree_headturn_visual_QA_passed':False,
 'owner_approved':False,'watertight_stitch':False,
 'SHA256':hashlib.sha256(out).hexdigest(),'bytes':len(out)}
(OUT/'STAGE14_LOWER_NECK_WEIGHT_TRANSFER_QA.json').write_text(json.dumps(qa,indent=2))
print('DAD_STAGE14_ACTUAL_DAZ_NECK_WEIGHTS_APPLIED',json.dumps(qa),flush=True)
