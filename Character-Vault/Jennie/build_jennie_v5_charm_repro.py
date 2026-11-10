import re,io,json,gzip,base64,zipfile,struct,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
v2=Path('/tmp/Jennie_Genesis8_V2_LongHair_Chrome_Viewer.html').read_text()
z=zipfile.ZipFile('/tmp/CharmHair_16164_Genuine_DAZ_Content_Extracted.zip')
assert z.testzip() is None and len(z.namelist())==120
def dson(path):
 b=z.read(path)
 return json.loads(gzip.decompress(b) if b[:2]==bytes((31,139)) else b)
# Recover exact G8 original from the verified private V2 viewer; never modify original.
m=re.search(r'<script id="glbData" type="application/octet-stream">\\s*([A-Za-z0-9+/=\\n\\r]+)\\s*</script>',v2)
assert m,'embedded original G8 model absent'
src=base64.b64decode(''.join(m.group(1).split()))
j=None; db=None; cursor=12
while cursor<len(src):
 n,k=struct.unpack_from('<II',src,cursor);cursor+=8
 data=src[cursor:cursor+n];cursor+=n
 if k==0x4e4f534a:j=json.loads(data)
 if k==0x004e4942:db=bytearray(data)
assert j and db and j['nodes'][174]['skin']==0
assert len(j['skins'][0]['joints'])==171
# Real DAZ 16164 Genesis2 hair, with original topology and supplied shape morphs.
geo=dson('data/Michelle/Hair/Charm Hair/ValCharmH.dsf')['geometry_library'][0]
pos=np.array(geo['vertices']['values'],dtype=np.float32)
uv=np.array(dson('data/Michelle/Hair/Charm Hair/UV Sets/Michelle/Base/default.dsf')['uv_set_library'][0]['uvs']['values'],dtype=np.float32)
poly=geo['polylist']['values']
assert len(pos)==len(uv)==24302 and len(poly)==21280
morphs={'BackLong':2.45,'BackFull':.27,'HairFull':.42,'TopFull':.38,'FrontBackL':.28,'FrontBackR':.28,'FrontSpreadL':.22,'FrontSpreadR':.22}
for key,factor in morphs.items():
 d=np.asarray(dson('data/Michelle/Hair/Charm Hair/Morphs/Michelle/Base/'+key+'.dsf')['modifier_library'][0]['morph']['deltas']['values'],dtype=np.float32)
 pos[d[:,0].astype(np.int32)]+=d[:,1:]*factor
pos*=1.165/180.7683
pos[:,2]-=.006
uv[:,1]=1-uv[:,1]
tri={i:[] for i in range(5)}
for f in poly:
 _,g,a,b,c,d=f;tri[g].extend((a,b,c,a,c,d))
norm=np.zeros_like(pos)
for value in tri.values():
 faces=np.array(value,dtype=np.int32).reshape(-1,3)
 n=np.cross(pos[faces[:,1]]-pos[faces[:,0]],pos[faces[:,2]]-pos[faces[:,0]])
 for i in range(3):np.add.at(norm,faces[:,i],n)
nm=np.linalg.norm(norm,axis=1);nm[nm==0]=1;norm/=nm[:,None]
def view(data,target=None):
 while len(db)%4:db.append(0)
 idx=len(j['bufferViews'])
 v={'buffer':0,'byteOffset':len(db),'byteLength':len(data)}
 if target is not None:v['target']=target
 j['bufferViews'].append(v);db.extend(data)
 while len(db)%4:db.append(0)
 return idx
def acc(data,kind,ctype,target=34962):
 data=np.ascontiguousarray(data)
 v=view(data.tobytes(),target)
 a={'bufferView':v,'byteOffset':0,'componentType':ctype,'count':len(data),'type':kind}
 if data.dtype.kind=='f':
  a['min']=data.min(axis=0).tolist();a['max']=data.max(axis=0).tolist()
 j['accessors'].append(a);return len(j['accessors'])-1
head_index=j['skins'][0]['joints'].index(102)
joints=np.zeros((24302,4),dtype=np.uint16);joints[:,0]=head_index
weights=np.zeros((24302,4),dtype=np.float32);weights[:,0]=1
attr={'POSITION':acc(pos,'VEC3',5126),'NORMAL':acc(norm,'VEC3',5126),'TEXCOORD_0':acc(uv,'VEC2',5126),'JOINTS_0':acc(joints,'VEC4',5123),'WEIGHTS_0':acc(weights,'VEC4',5126)}
textures={}
for part,prefix in [('cap','ValCharmC'),('hair','ValCharmH')]:
 root='Runtime/Textures/Michelle/CharmHair/'
 c=Image.open(io.BytesIO(z.read(root+prefix+'_T09.jpg'))).convert('RGB')
 alpha=Image.open(io.BytesIO(z.read(root+prefix+'_Tr.jpg'))).convert('L')
 c.putalpha(alpha)
 buffer=io.BytesIO();c.save(buffer,'PNG')
 j['images'].append({'name':'DAZ_Charm_Original_Platinum_'+part,'mimeType':'image/png','bufferView':view(buffer.getvalue())})
 j['textures'].append({'name':'DAZ_Charm_Original_'+part,'source':len(j['images'])-1,'sampler':0})
 textures[part]=len(j['textures'])-1
prims=[]
for g,name in enumerate(['Skullcap','Base','Bangs','Top','Wisps']):
 j['materials'].append({'name':'Authentic_DAZ_G2F_CharmHair_16164_'+name+'_Platinum','alphaMode':'MASK','alphaCutoff':.17 if g==0 else .11,'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':textures['cap' if g==0 else 'hair']},'baseColorFactor':[1,1,1,1],'metallicFactor':0,'roughnessFactor':.62}})
 ix=acc(np.array(tri[g],dtype=np.uint32).reshape(-1,1),'SCALAR',5125,34963)
 prims.append({'attributes':attr,'indices':ix,'material':len(j['materials'])-1,'mode':4})
j['meshes'].append({'name':'Authentic_DAZ_CharmHair_16164_24302_vertices_G8_HeadFit','primitives':prims})
j['nodes'][174]['mesh']=len(j['meshes'])-1
j['nodes'][174]['name']='JennieV5Hair_RealDAZ_Charm_G2F_FitTest'
j.setdefault('asset',{}).setdefault('extras',{})['charmHairV5']={'originalSource':'DAZ 16164 verified private release','originalMorphs':morphs,'status':'G8 head-bone fit TEST; full rig retarget and owner visual approval PENDING'}
j['buffers'][0]['byteLength']=len(db)
jb=json.dumps(j,separators=(',',':')).encode()
jb+=b' '*(-len(jb)%4)
glb=bytearray(12+8+len(jb)+8+len(db))
struct.pack_into('<4sII',glb,0,b'glTF',2,len(glb))
struct.pack_into('<II',glb,12,len(jb),0x4e4f534a)
glb[20:20+len(jb)]=jb
pos0=20+len(jb)
struct.pack_into('<II',glb,pos0,len(db),0x004e4942)
glb[pos0+8:]=db
g=Path('/tmp/Jennie_Genesis8_V5_Authentic_CharmHair_FitTest.glb');g.write_bytes(glb)
v2=v2.replace('Jennie Genesis 8 - 3 ft 10 in V2 Longer Hair','Jennie Genesis 8 - V5 Authentic Charm Hair')
v2=v2.replace('Jennie · Genesis 8 · V2 Long Hair Real Hair + Soft Face','Jennie · Genesis 8 · V5 Genuine Charm Hair')
v2=v2.replace('JennieV2Hair_RealDAZ_Toulouse_LowerBack_35228','JennieV5Hair_RealDAZ_Charm_G2F_FitTest')
v2=v2.replace('document.body.dataset.authenticToulouse="true"','document.body.dataset.authenticCharm="true"')
v2=v2.replace('Jennie Genesis 8 V2 long hair loaded. Genuine DAZ Toulouse Hair lengthened to lower back, no bangs, and softer adult face. Outfit off; drag to rotate.','Jennie V5 authentic Charm Hair loaded. First Genesis 8 visual fit: inspect Front, Side and Back. Owner approval and full rig retarget pending.')
v2=v2.replace('35,228 actual DAZ Toulouse Hair vertices','24,302 authentic DAZ Charm Hair vertices')
v2=v2.replace('Private Jennie V2 Long Hair inspection','Private Jennie V5 genuine DAZ Charm Hair fit test')
v2=v2.replace('Authentic original DAZ Toulouse hair figure object not found','Authentic original DAZ Charm Hair figure object not found')
packed=base64.b64encode(glb).decode()
packed='\n'.join(packed[i:i+160] for i in range(0,len(packed),160))
v2,k=re.subn(r'(<script id="glbData" type="application/octet-stream">\\s*)([A-Za-z0-9+/=\\n\\r]+?)(\\s*</script>)',lambda m:m.group(1)+packed+m.group(3),v2,count=1,flags=re.S)
assert k==1,'viewer GLB replacement failed'
h=Path('/tmp/Jennie_Genesis8_V5_Authentic_CharmHair_Chrome_Viewer.html')
h.write_text(v2)
assert base64.b64decode(''.join(re.search(r'<script id="glbData" type="application/octet-stream">\\s*([A-Za-z0-9+/=\\n\\r]+)\\s*</script>',h.read_text()).group(1).split()))==glb
for file in (g,h):print('BUILD_OK',file.name,file.stat().st_size,hashlib.sha256(file.read_bytes()).hexdigest())
