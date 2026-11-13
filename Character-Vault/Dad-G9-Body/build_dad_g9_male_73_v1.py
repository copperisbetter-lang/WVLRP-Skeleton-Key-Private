#!/usr/bin/env python3
"""Dad age-73 stout broad shoulder male BODY using genuine original G9 and 138-joint rig.
Owner-approved photogrammetry HEAD is NOT modified or added in this first body review.
Private, source-only builder. Do not publish DAZ game assets without license review.
"""
import base64,hashlib,io,json,math,re,struct,zipfile,gzip
from pathlib import Path
import numpy as np
R=Path('/mnt/data')
ARCHIVE=R/'Yan_V1-V9_Rebuildable_Models_Viewers_2026-11-10.zip'
PART1=R/'IM00086958-01_Genesis9StarterEssentials1Of3.zip'
NAME='Dad_G9_Male_Stout_Age73_Body_V1'
ARCH_SHA='ee70c0587c70358781a009fd12dbaf0730ed6c07da5918d3a3bb47ade565eee6'
PART1_SHA='4a4ad039683a9b1b877df26e92f7a57acd74cb120d2a6974587519f03b98a745'
def sha(buf):return hashlib.sha256(buf).hexdigest()
assert sha(ARCHIVE.read_bytes())==ARCH_SHA
h=hashlib.sha256()
with PART1.open('rb') as f:
 for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
assert h.hexdigest()==PART1_SHA
with zipfile.ZipFile(ARCHIVE) as arc:
 assert arc.testzip() is None
 m=json.loads(arc.read('YAN_V1_V9_ARCHIVE_MANIFEST.json'))
 known={o['name']:o['sha256'] for o in m['files']}
 glbname='Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs.glb'
 htmlname='Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs_Viewer.html'
 uvname='Yan_G9_Original_DAZ_SkinUV_Assets.zip'
 originals={}
 for name in (glbname,htmlname,uvname):
  originals[name]=arc.read(name)
  assert sha(originals[name])==known[name],name

with zipfile.ZipFile(PART1) as daz:
 def read(path):
  b=daz.read(path)
  return json.loads(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
 geo=read('Content/data/Daz 3D/Genesis 9/Base/Genesis9.dsf')['geometry_library'][0]
 points=np.asarray(geo['vertices']['values'],dtype=np.float64)
 poly=geo['polylist']['values']
 assert len(points)==25182
 files=[p for p in daz.namelist() if '/Morphs/' in p and p.lower().endswith('.dsf')]
 choices={'Masculine':('BaseMasculine_body_bs_Body.dsf',1.0),
  'Stocky':('Stocky',0.74),'Portly':('Portly',0.48),
  'Older':('Older',0.65),'Heavy':('Heavy',0.22)}
 picked={}; total=np.zeros_like(points)
 def get_delta(path):
  m=read(path).get('modifier_library',[])
  for entry in m:
   values=entry.get('morph',{}).get('deltas',{}).get('values',[])
   if values:
    a=np.asarray(values,dtype=np.float64)
    d=np.zeros_like(points); ind=a[:,0].astype(np.int64)
    if np.any((ind<0)|(ind>=len(points))):continue
    np.add.at(d,ind,a[:,1:4])
    return d,len(a)
  return None,0
 for label,(needle,weight) in choices.items():
  candidates=[p for p in files if p.rsplit('/',1)[-1].lower()==needle.lower()]
  if not candidates:candidates=[p for p in files if needle.lower() in p.rsplit('/',1)[-1].lower()]
  candidates.sort(key=lambda p:(0 if '/Daz 3D/' in p else 1,0 if 'base morphs' in p.lower() else 1,len(p)))
  path=''; arr=np.zeros_like(points); n=0
  for p in candidates:
   a,k=get_delta(p)
   if k: path=p;arr=a;n=k;break
  if label=='Masculine':assert n>1000,'G9 original Base Masculine shape missing; cannot build true G9 male!'
  if n:total+=arr*weight
  picked[label]={'source':path,'vertex_deltas':n,'amount':weight}
  print('REAL_DAZ_G9_BODY_MORPH',label,picked[label],flush=True)
with zipfile.ZipFile(io.BytesIO(originals[uvname])) as uvzip:
 found=[s for s in uvzip.namelist() if s.endswith('Base Multi UDIM.dsf')]
 assert len(found)==1
 data=uvzip.read(found[0])
 uv=json.loads(gzip.decompress(data) if data[:2]==b'\x1f\x8b' else data)['uv_set_library'][0]
 extra={(int(pi),int(ci)):int(ii) for pi,ci,ii in uv['polygon_vertex_indices']}

native_indices=[];visited=set()
for pi,polygon in enumerate(poly):
 material=int(polygon[1])
 for corner,source_idx in enumerate(polygon[2:]):
  idx=int(source_idx)
  key=(idx,extra.get((pi,corner),idx),material)
  if key not in visited:
   native_indices.append(idx);visited.add(key)
mapping=np.asarray(native_indices,dtype=np.int64)
assert mapping.shape==(25772,),mapping.shape

baseGlb=originals[glbname]
assert baseGlb[:4]==b'glTF'
parts=[];cursor=12
while cursor<len(baseGlb):
 length,kind=struct.unpack_from('<II',baseGlb,cursor);cursor+=8
 parts.append((kind,baseGlb[cursor:cursor+length]));cursor+=length
assert cursor==len(baseGlb) and [p[0] for p in parts]==[0x4e4f534a,0x004e4942]
J=json.loads(parts[0][1]);BIN=bytearray(parts[1][1])
assert len(J['skins'][0]['joints'])==138
body=J['meshes'][0];prims=body['primitives']
assert len(prims)>=7 and all(len(p['targets'])==3 for p in prims)
assert all(p['attributes']['POSITION']==prims[0]['attributes']['POSITION'] for p in prims)
assert all(p['attributes']['NORMAL']==prims[0]['attributes']['NORMAL'] for p in prims)
def old_accessor(i):
 acc=J['accessors'][i];bv=J['bufferViews'][acc['bufferView']]
 type_id={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[acc['componentType']]
 dims={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1,'MAT4':16}[acc['type']]
 offset=bv.get('byteOffset',0)+acc.get('byteOffset',0)
 return np.frombuffer(BIN,dtype=type_id,count=acc['count']*dims,offset=offset).reshape(-1,dims).copy()
p=prims[0]
source_base=old_accessor(p['attributes']['POSITION'])
daZlaura=old_accessor(p['targets'][0]['POSITION'])
assert source_base.shape==(25772,3)
# The G9 V8 archived source is original neutral base geometry + optional DAZ head morphs.
# Apply genuine original DAZ male/older/stocky vertex deltas; do not bake a substitute human.
source_height=float(np.ptp(source_base[:,1]))
native_height=float(np.ptp(points[:,1]))*.01
src_scale=source_height/native_height
assert .85<src_scale<1.20,(source_height,native_height,src_scale)
native_offset=(total[mapping]*(.01*src_scale)).astype(np.float32)
new_base=(source_base+native_offset).astype(np.float32)
assert np.all(np.isfinite(new_base))
tri=np.concatenate([old_accessor(q['indices']).reshape(-1,3) for q in prims]).astype(np.int32)
assert tri.min()>=0 and tri.max()<len(source_base)
def normals(vertices):
 q=vertices[tri]
 cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
 result=np.zeros_like(vertices,dtype=np.float32)
 for k in range(3):np.add.at(result,tri[:,k],cross)
 lengths=np.linalg.norm(result,axis=1)
 lengths[lengths<1e-10]=1.
 return (result/lengths[:,None]).astype(np.float32)
def add_bv(data,target=34962):
 while len(BIN)%4:BIN.append(0)
 offset=len(BIN);BIN.extend(data)
 bv={'buffer':0,'byteOffset':offset,'byteLength':len(data)}
 if target is not None:bv['target']=target
 J['bufferViews'].append(bv)
 while len(BIN)%4:BIN.append(0)
 return len(J['bufferViews'])-1
def add_acc(arr):
 a=np.ascontiguousarray(arr,dtype=np.float32)
 J['accessors'].append({'bufferView':add_bv(a.tobytes()),'byteOffset':0,'componentType':5126,'count':len(a),'type':'VEC3',
 'min':a.min(axis=0).tolist(),'max':a.max(axis=0).tolist()})
 return len(J['accessors'])-1
base_norm=normals(new_base)
new_pos=add_acc(new_base)
new_norm=add_acc(base_norm)
for q in prims:
 q['attributes']['POSITION']=new_pos
 q['attributes']['NORMAL']=new_norm
# Optional pre-existing head presets intentionally disabled.
body['weights']=[0.,0.,0.]
body['extras']={'character':'Dad G9 male stocky body only V1',
 'nativeG9Rig':True,'broadShouldersViaStocky':True,'ageTargetYears':73,
 'nativeDazMorphs':picked,'approvedDadHeadAttached':False,
 'ownerReviewStatus':'pending','maleSkinFinal':'pending'}
for node in J['nodes']:
 if node.get('mesh')==0:node['weights']=[0.,0.,0.]
J['asset']['generator']='Real DAZ Genesis 9, stocky 73yo masculine BODY prototype'
J['asset'].setdefault('extras',{})['DadG9_73']={
 'sourcePreserved':True,'ownerHeadPreserved':True,'headAttachment':'pending',
 'morphs':picked,'genuineBones':138,'pendingRealMaleSkin':True}
J['buffers'][0]['byteLength']=len(BIN)
jd=json.dumps(J,separators=(',',':')).encode()
jd+=b' '*(-len(jd)%4)
out=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(jd)+8+len(BIN)))
out.extend(struct.pack('<II',len(jd),0x4e4f534a));out.extend(jd)
out.extend(struct.pack('<II',len(BIN),0x004e4942));out.extend(BIN)
assert struct.unpack_from('<I',out,8)[0]==len(out)
glb=R/(NAME+'.glb');glb.write_bytes(out)
# Proven same-family self-contained local Chrome WebGL viewer; embed the exact body GLB.
html=originals[htmlname].decode('utf-8')
html=re.sub(r'<title>.*?</title>','<title>Dad — Genuine G9 Male Stocky Body V1</title>',html,count=1,flags=re.S)
html=re.sub(r'<h1>.*?</h1>','<h1>DAD • G9 MALE BODY • AGE 73 • STOUT BROAD SHOULDERS</h1>',html,count=1,flags=re.S)
html=html.replace('Yan V8: Original DAZ Genesis 9','DAD • authentic Genesis 9 male body')
html=html.replace("setHead('Kat')","setHead(null)")
embed=re.search(r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)',html,re.S)
assert embed,'Original viewer GLB embedding slot not found'
b64=base64.b64encode(out).decode()
b64='\n'.join(b64[i:i+160] for i in range(0,len(b64),160))
html=html[:embed.start(2)]+b64+html[embed.end(2):]
html=html.replace('</head>','<style>#yanHeadLaura,#yanHeadKat,#yanHeadAmala{display:none!important}</style></head>',1)
neutralScript='<script>(function f(){const s=window.__YAN_V6_SCENE;if(s){s.traverse(o=>{if(o.isMesh&&o.morphTargetInfluences&&o.morphTargetInfluences.length===3)for(let i=0;i<3;i++)o.morphTargetInfluences[i]=0})}requestAnimationFrame(f)})()</script>'
html=html.replace('</body></html>','<div style="padding:6px;color:#cde5ef;background:#142a3b;font:12px system-ui">BODY FIT V1 ONLY. His new approved head is separate and untouched. Original G9 generic face and skin are temporary; head/neck, clothing and skin are pending.</div>'+neutralScript+'</body></html>')
viewer=R/(NAME+'_ChromeViewer.html');viewer.write_text(html)
found=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/\r\n=]+?)\s*</script>',html,re.S)
assert found and base64.b64decode(''.join(found.group(1).split()))==out
qa={'genuineGenesis9':True,'boneCount':len(J['skins'][0]['joints']),
 'meshVertices':len(new_base),'nativeDazMorphs':picked,
 'ageReference':73,'headApprovedYetAttached':False,
 'originalSHA256':sha(baseGlb),'resultSHA256':sha(out),
 'htmlSHA256':sha(html.encode()),'visualOwnerReview':'pending',
 'sourceRigPreserved':True,'genderSpecificSkinFinalized':False}
(R/(NAME+'_QA.json')).write_text(json.dumps(qa,indent=2))
print('DAD_REAL_G9_MALE_BODY_V1_GENERATED',json.dumps(qa),flush=True)
