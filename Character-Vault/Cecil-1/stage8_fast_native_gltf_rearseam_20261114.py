"""Native-GLB emergency fallback, no Blender: small lower rear-neck only.
Edits exact POSITION accessor in existing skinned glTF binary, preserving all
bones, photo UVs, joints, weights and original source release.
No shirt, no fake seam claims; NOT a watertight stitch or approved model.
"""
from pathlib import Path
import struct,json,hashlib,math,collections
SRC=Path('/tmp/dad-stage8-fast-input/Dad_G9_Stage3_Lowered_18mm_Working.glb')
OUT=Path('/tmp/dad-stage8-fast-out');OUT.mkdir(parents=True,exist_ok=True)
EXPECTED='9915d7b11032fb6f733f0e8e43eaaa1eb2fe96f18f8b72615baf0b0ac8919981'
orig=SRC.read_bytes()
assert hashlib.sha256(orig).hexdigest()==EXPECTED
magic,version,length=struct.unpack_from('<4sII',orig,0)
assert magic==b'glTF' and version==2 and length==len(orig)
jsonlen,jsonkind=struct.unpack_from('<I4s',orig,12)
assert jsonkind==b'JSON'
g=json.loads(orig[20:20+jsonlen])
chunkstart=20+jsonlen
binlen,bintype=struct.unpack_from('<I4s',orig,chunkstart)
assert bintype==b'BIN\x00'
bin_data=bytearray(orig[chunkstart+8:chunkstart+8+binlen])
accessors=g['accessors'];views=g['bufferViews']
def position_data(i):
 a=accessors[i];v=views[a['bufferView']]
 assert a['componentType']==5126 and a['type']=='VEC3' and a.get('sparse') is None
 start=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',12)
 assert stride>=12
 return [(struct.unpack_from('<fff',bin_data,start+k*stride),start+k*stride)
         for k in range(a['count'])]
assert len(g.get('skins',[]))==1 and len(g['skins'][0]['joints'])==138
scan_name=g['nodes'][138]['name']
assert 'Dad_Original_Head' in scan_name and g['nodes'][138]['mesh']==0
assert 'G9_Cecil1_BODY_below' in g['nodes'][139]['name']
scan_idx=g['meshes'][0]['primitives'][0]['attributes']['POSITION']
assert scan_idx==0
orig_scan=position_data(scan_idx)
assert len(orig_scan)==16300
body=[]
for primitive in g['meshes'][1]['primitives']:
 pos=position_data(primitive['attributes']['POSITION'])
 normal=position_data(primitive['attributes']['NORMAL']) if 'NORMAL' in primitive['attributes'] else None
 for i,(p,_) in enumerate(pos):
  if 1.40<p[1]<1.535 and abs(p[0])<.22 and abs(p[2])<.20:
   n=normal[i][0] if normal else (0.,0.,0.)
   body.append((p,n))
assert len(body)>300
CELL=.022
grid=collections.defaultdict(list)
def cell(p):return tuple(math.floor(v/CELL) for v in p)
for p,n in body:grid[cell(p)].append((p,n))
def nearest(p):
 coord=cell(p);best=None;d2best=0.075**2
 for i in range(-4,5):
  for j in range(-4,5):
   for k in range(-4,5):
    for q,n in grid.get((coord[0]+i,coord[1]+j,coord[2]+k),()):
     d2=sum((p[t]-q[t])**2 for t in range(3))
     if d2<d2best:best=(q,n);d2best=d2
 return best,math.sqrt(d2best)
def clamp(x):return max(0.,min(1.,x))
changed=[];max_shift=0.
newpositions=[]
for i,(p,addr) in enumerate(orig_scan):
 x,up,forward=p
 # Original Blender local axes map to glTF [x, z, -y].
 source_y=-forward; source_z=up
 wz=clamp((1.545-source_z)/.075)
 wy=clamp((source_y+.07)/.07)
 weight=wz*wy
 if weight<1e-6:
  newpositions.append(p)
  continue
 hit,d=nearest(p)
 if hit is None:
  newpositions.append(p)
  continue
 q,n=hit
 nlen=math.sqrt(sum(c*c for c in n))
 target=tuple(q[t]+(.0025*n[t]/nlen if nlen>1e-6 else 0.) for t in range(3))
 updated=tuple(p[t]+(target[t]-p[t])*weight for t in range(3))
 shift=math.sqrt(sum((updated[t]-p[t])**2 for t in range(3)))
 assert shift<.080
 struct.pack_into('<fff',bin_data,addr,*updated)
 newpositions.append(updated)
 changed.append(i);max_shift=max(max_shift,shift)
assert 150<len(changed)<7000, len(changed)
# Literal protection: everything above lower neck and the entire anterior
# chin/beard photo region is byte-identical in mesh POSITION.
for (p,_),q in zip(orig_scan,newpositions):
 if p[1]>=1.545 or -p[2]<=-.070:
  assert p==q,'Protected head and beard moved'
for t in range(3):
 vals=[p[t] for p in newpositions]
 accessors[scan_idx]['min'][t]=float(min(vals))
 accessors[scan_idx]['max'][t]=float(max(vals))
# No other primitive/texture/skin/UV/weight value is touched in BIN.
ja=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf-8')
ja+=b' '*((-len(ja))%4)
bin_data+=b'\x00'*((-len(bin_data))%4)
total=12+8+len(ja)+8+len(bin_data)
out=struct.pack('<4sII',b'glTF',2,total)+struct.pack('<I4s',len(ja),b'JSON')+ja+struct.pack('<I4s',len(bin_data),b'BIN\x00')+bin_data
assert len(out)==total
p=OUT/'Dad_Stage8_Bare_Neck_Fast_GLB_Trial.glb'
p.write_bytes(out)
# Verify GLB and embedded source skin skeleton, node names & scan vertex count.
new=out
m,v,L=struct.unpack_from('<4sII',new,0)
assert m==b'glTF' and v==2 and L==len(new)
J=struct.unpack_from('<I',new,12)[0]
g2=json.loads(new[20:20+J])
assert len(g2['skins'][0]['joints'])==138
assert g2['nodes'][138]['mesh']==0 and g2['nodes'][139]['mesh']==1
qa={'source_stage3_glb_sha256':EXPECTED,'raw_scan_glb_vertices':len(orig_scan),
    'native_g9_joint_count':138,'lower_rear_vertices_repositioned':len(changed),
    'maximum_vertex_shift_m':max_shift,'face_beard_chin_front_and_upper_neck_untouched':True,
    'original_photo_UVs_and_bone_weights_untouched':True,
    'native_GLB_roundtrip_structure_pass':True,'shirt_added':False,
    'watertight_joint':False,'visually_tested':False,'owner_approved':False,
    'separate_provisional_native_GLTF_only':True,
    'export_sha256':hashlib.sha256(new).hexdigest(),'export_bytes':len(new)}
(OUT/'STAGE8_FAST_NATIVE_GLB_QA.json').write_text(json.dumps(qa,indent=2))
print('DAD_STAGE8_REAL_RAW_SKINNED_GLB_SEAM_TRIAL_CREATED',json.dumps(qa),flush=True)
