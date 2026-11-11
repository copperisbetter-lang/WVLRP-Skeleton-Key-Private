#!/usr/bin/env python3
"""Laura V5: replace the still-rounded breast silhouette using original DAZ Genesis9
BaseMasculine-vs-BaseFeminine torso delta, plus smooth front ribcage contour.
Bake the final correction into base POSITION/NORMAL, not a viewer-only slider.
Retain original Laura face, all 138 G9 bones, skin, hip & breathing animation.
No original V1-V4 or source file overwritten. Visual acceptance remains pending.
"""
import base64,gzip,hashlib,json,re,struct,zipfile
from pathlib import Path
import numpy as np
R=Path('/mnt/data')
V4='Laura_Genesis9_3FT_FLAT_CHEST_HIP_BREATHING_V4'
NEW='Laura_Genesis9_3FT_NATIVE_FLAT_CHEST_V5'
V4_GLB_SHA='6bbc0cfa2dcd60c32edf923db9ba9d3fed87453fa12d0bb4b39db548fdbb1496'
V4_HTML_SHA='65e7ec67fa3243bdaa8afb8c9a621834f8d95934c7f51880b57d7c5b8ec91567'
PART1_SHA='4a4ad039683a9b1b877df26e92f7a57acd74cb120d2a6974587519f03b98a745'
GLB_IN=R/(V4+'.glb');HTML_IN=R/(V4+'_ChromeViewer.html')
ZIP=R/'IM00086958-01_Genesis9StarterEssentials1Of3.zip'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for d in iter(lambda:f.read(1024*1024),b''): h.update(d)
 return h.hexdigest()
for p,expected in ((GLB_IN,V4_GLB_SHA),(HTML_IN,V4_HTML_SHA),(ZIP,PART1_SHA)):
 assert sha(p)==expected,(p.name,'sha mismatch')
raw=GLB_IN.read_bytes();offset=12;chunks=[]
while offset<len(raw):
 n,t=struct.unpack_from('<II',raw,offset);offset+=8;chunks.append((t,raw[offset:offset+n]));offset+=n
assert offset==len(raw) and [x[0] for x in chunks]==[0x4e4f534a,0x004e4942]
J=json.loads(chunks[0][1]);DB=bytearray(chunks[1][1])
assert len(J['skins'][0]['joints'])==138
body=J['meshes'][0];parts=body['primitives']
assert all(len(p['targets'])==7 for p in parts) and len(parts)>1
assert body['weights']==[1.,0.,0.,0.,-.86,0.,1.]
assert all(p['attributes']['POSITION']==parts[0]['attributes']['POSITION'] and p['attributes']['NORMAL']==parts[0]['attributes']['NORMAL'] for p in parts)
def acc_read(i):
 a=J['accessors'][i];v=J['bufferViews'][a['bufferView']]
 off=v.get('byteOffset',0)+a.get('byteOffset',0)
 kind={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
 dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.frombuffer(DB,dtype=kind,count=a['count']*dim,offset=off).reshape(-1,dim).copy()
p=parts[0]
old=acc_read(p['attributes']['POSITION'])
laura=acc_read(p['targets'][0]['POSITION'])
prior_flat=acc_read(p['targets'][6]['POSITION'])
assert old.shape==laura.shape==prior_flat.shape and len(old)==25772
original_current=old+laura+prior_flat
x,y,z=original_current.T
ymin=float(y.min());h=float(np.ptp(y));assert 1.6<h<2.1
fy=(y-ymin)/h
def smooth(a,b,v):
 u=np.clip((v-a)/(b-a),0.,1.);return u*u*(3.-2.*u)

# Exact original G9 vertex-to-render-vertex map already validated against the
# native morphs in the user's earlier V8 source-audit builder.
with zipfile.ZipFile(ZIP) as files:
 def dson(suffix):
  matches=[n for n in files.namelist() if n.startswith('Content/data/Daz 3D/Genesis 9/Base/') and n.endswith(suffix) and '/Tools/' not in n]
  assert len(matches)==1,(suffix,matches[:15])
  b=files.read(matches[0])
  if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
  return json.loads(b)
 geometry=dson('/Base/Genesis9.dsf')['geometry_library'][0]
 assert len(geometry['vertices']['values'])==25182
 uv=dson('/Base Multi UDIM.dsf')['uv_set_library'][0]
 feme=dson('/BaseFeminine_body_bs_Body.dsf')
 masc=dson('/BaseMasculine_body_bs_Body.dsf')

native_count=25182
def morph_delta(d):
 m=d['modifier_library'][0]['morph']
 vv=np.asarray(m['deltas']['values'],dtype=np.float64)
 out=np.zeros((native_count,3),dtype=np.float64)
 ids=vv[:,0].astype(np.int64)
 assert ids.min()>=0 and ids.max()<native_count
 np.add.at(out,ids,vv[:,1:4])
 return out
fem=morph_delta(feme);male=morph_delta(masc)
override={(int(i),int(j)):int(k) for i,j,k in uv['polygon_vertex_indices']}
seen=set();mapping=[]
for pi,poly in enumerate(geometry['polylist']['values']):
 mat=int(poly[1])
 for corner,o in enumerate(poly[2:]):
  orig=int(o);key=(orig,override.get((pi,corner),orig),mat)
  if key not in seen:seen.add(key);mapping.append(orig)
idx=np.asarray(mapping,dtype=np.int64)
assert len(idx)==len(old)==25772,(len(idx),len(old))
# G9 original DSF stores positions in centimeters; geometric source scale
# is recovered from the actual Laura GLB Y extent for repeatability.
native_base=np.asarray(geometry['vertices']['values'],dtype=np.float64)+fem
ratio=h/((native_base[:,1].max()-native_base[:,1].min())*.01)
assert .85<ratio<1.2,ratio
dMale=(male-fem)[idx]*(.01*ratio)
assert np.isfinite(dMale).all()
# Only change chest projection, not shoulders, head, hips or limb positions.
# Very broad mask deliberately includes underside & outer portions of BOTH
# breast mounds, unlike the earlier too-small nipple/inner-edge masks.
lateral=(1.-smooth(.164,.21,np.abs(x)))
vertical=smooth(.605,.678,fy)*(1.-smooth(.79,.85,fy))
forward=smooth(-.015,.039,z)
region=(lateral*vertical*forward).astype(np.float32)
masculine_dz=np.minimum(dMale[:,2],0.)
from_native=masculine_dz*region
after_native=original_current.copy()
after_native[:,2]+=from_native.astype(np.float32)

# Finish the chest wall across the WHOLE breast zone. Anchor the smooth
# lateral ribcage at the same height and an unaffected narrow sternum strip,
# then fit a continuous slightly recessed flat skin surface between them.
zN=after_native[:,2]
frac=np.linspace(.635,.84,28)
cvals=[];rvals=[]
for f in frac:
 ring=np.abs(fy-f)<.022
 mid=zN[ring&(np.abs(x)<.026)&(zN>0.)]
 side=zN[ring&(np.abs(x)>.14)&(np.abs(x)<.19)&(zN>-.025)]
 cvals.append(float(np.percentile(mid,85)) if len(mid)>=3 else np.nan)
 rvals.append(float(np.percentile(side,80)) if len(side)>=3 else np.nan)
def repair(vals):
 ar=np.asarray(vals,dtype=float)
 ok=np.isfinite(ar);assert ok.sum()>=8,('Too few torso cross sections',ok.sum())
 return np.interp(frac,frac[ok],ar[ok])
cvals=repair(cvals);rvals=repair(rvals)
c=np.interp(fy,frac,cvals);r=np.interp(fy,frac,rvals)
t=np.clip(np.abs(x)/.17,0.,1.)
# The small inward arc is about a flat adult ribcage, not a cup.
desired=c*(1-t)+r*t - .011*np.sin(np.pi*t)
# Restrict the actual surface projection correction to front torso and both
# breast bases (y 0.65-0.82 of standing height); never drag the back or arms.
full_region=(smooth(.004,.033,np.abs(x))*(1.-smooth(.158,.19,np.abs(x)))*
             smooth(.62,.67,fy)*(1.-smooth(.785,.837,fy))*
             smooth(-.012,.038,zN)).astype(np.float32)
extra=-(np.maximum(zN-desired,0.)+.008)*full_region
extra=np.maximum(extra,-.105)
total=prior_flat.copy()
total[:,2]+=from_native.astype(np.float32)+extra.astype(np.float32)
assert np.max(np.abs(total[:,1]))<1e-10
assert np.max(np.abs(total[:,0]))<1e-10
baked_base=old+total
flat_selected=baked_base+laura
assert np.isfinite(flat_selected).all()
# Quantitative check against the V4 that visibly failed on the owner's phone.
sides={}
for name,sign in (('left',-1),('right',1)):
 m=(x*sign>.045)&(x*sign<.13)&(fy>.68)&(fy<.785)&(z>.063)
 assert m.sum()>65,(name,m.sum())
 prior=float(np.percentile(original_current[m,2],85))
 now=float(np.percentile(flat_selected[m,2],85))
 sides[name]={'vertices':int(m.sum()),'v4_p85_z':prior,'v5_p85_z':now,'real_change_m':prior-now}
 assert prior-now>.015,(name,prior,now)
assert float(np.max(np.abs(total[(fy<.59)|(fy>.87),2])))<1e-6
print('TRUE_G9_MALE_CHEST_SOURCE',{'masculine_delta_cm_z_range':[float(dMale[:,2].min()*100),float(dMale[:,2].max()*100)],'gltf_scale':ratio,'breast_reductions':sides,'geometryCount':len(old)},flush=True)
tri=np.concatenate([acc_read(q['indices']).reshape(-1,3) for q in parts]).astype(np.int32)
assert tri.min()>=0 and tri.max()<len(old)
def normals(v):
 a=v[tri];cr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
 out=np.zeros_like(v,dtype=np.float32)
 for k in range(3):np.add.at(out,tri[:,k],cr)
 lengths=np.linalg.norm(out,axis=1);lengths[lengths<1e-10]=1.
 return out/lengths[:,None]
# glTF morph normal target (POSITION+NORMAL) must match the new baked baseline.
new_normal=normals(baked_base)
def bv(data):
 while len(DB)%4:DB.append(0)
 off=len(DB);DB.extend(data)
 J['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(data),'target':34962})
 while len(DB)%4:DB.append(0)
 return len(J['bufferViews'])-1
def new_accessor(v):
 a=np.ascontiguousarray(v,dtype=np.float32)
 J['accessors'].append({'bufferView':bv(a.tobytes()),'byteOffset':0,'componentType':5126,'count':len(a),'type':'VEC3',
 'min':a.min(axis=0).tolist(),'max':a.max(axis=0).tolist()})
 return len(J['accessors'])-1
pos_ai=new_accessor(baked_base)
norm_ai=new_accessor(new_normal)
for q in parts:
 q['attributes']['POSITION']=pos_ai;q['attributes']['NORMAL']=norm_ai
for i in range(7):
 d=acc_read(p['targets'][i]['POSITION'])
 if i==6:
  # Old failed flat target is intentionally disabled; keep its original
  # attribute for source provenance but ensure the viewer defaults to 0.
  continue
 normal_delta=normals(baked_base+d)-new_normal
 ai=new_accessor(normal_delta)
 for q in parts:q['targets'][i]['NORMAL']=ai
body['weights']=[1.,0.,0.,0.,-.86,0.,0.]
for node in J['nodes']:
 if node.get('mesh')==0:node['weights']=list(body['weights'])
body['extras'].update({'flatChestVersion':'V5 baked permanent torso in glTF base positions',
 'flatChestActualDazMorphSource':'BaseMasculine_body_bs_Body compared to original BaseFeminine_body_bs_Body, locally masked chest region only',
 'V4FlatMorphIndex6Default':0.0,'oldInnerBreastIndex5Default':0.0,
 'hipWidth':-.86,'breathingIntensity':.06})
J['asset']['generator']='Real DAZ G9 Laura V5 permanent chest flatten using original native DAZ body diff'
J['asset'].setdefault('extras',{})['laura3ftV5']={
 'originalG9Part1SHA256':PART1_SHA,'originalV4SHA256':V4_GLB_SHA,
 'nativeDAZBaseMaleFemaleGeometryComparison':True,'bakedIntoBasePOSITION':True,
 'morphWeightsNeverNeededForFlatChest':True,
 'originalFacePreset':'Laura','nativeBones':138,'height_m':.9144,
 'breastReductionComparedToV4':sides,'hip':-.86,'breathingIntensity':.06,
 'ownerVisualAcceptance':False}
J['buffers'][0]['byteLength']=len(DB)
jb=json.dumps(J,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
output=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(jb)+8+len(DB)))
output.extend(struct.pack('<II',len(jb),0x4e4f534a));output.extend(jb)
output.extend(struct.pack('<II',len(DB),0x004e4942));output.extend(DB)
assert struct.unpack_from('<I',output,8)[0]==len(output)
model=R/(NEW+'.glb');model.write_bytes(output)

# The viewer's camera and hip/breathing sliders remain interactive.
html=HTML_IN.read_text()
html=re.sub(r'<title>.*?</title>','<title>Laura G9 3ft V5 - Real Flat Chest Review</title>',html,count=1,flags=re.S)
html=re.sub(r'<h1>.*?</h1>','<h1>LAURA G9 3 FT - FLAT CHEST V5 - HIPS - BREATHING</h1>',html,count=1,flags=re.S)
pattern=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pattern,html,flags=re.S);assert m
encoded=base64.b64encode(output).decode();encoded='\n'.join(encoded[k:k+160] for k in range(0,len(encoded),160))
html=html[:m.start(2)]+encoded+html[m.end(2):]
# Current V4 viewer script applies morph index6 at 1, which would reapply the
# wrong older shape. It is now baked into base and must NOT be reapplied.
assert "mesh.morphTargetInfluences[6]=1;" in html
html=html.replace("mesh.morphTargetInfluences[6]=1;","mesh.morphTargetInfluences[6]=0;")
html=html.replace('Laura\'s chest is flat by default. The old breast slider was removed because it pinched the inner edges.',
 'Flat-chest V5 is built into her actual mesh. No breast slider or extra morph needed. Previous versions are preserved.')
html=html.replace('New flat-chest 3D surface; original Laura face, native 138-bone rig and 36-inch height remain intact. Needs visual review.',
 'V5 baked original-G9 flat-torso correction; Laura face, G9 rig, 36-inch height, hips and breathing preserved. Check front and side views.')
# Keep the controls accessible without covering the mesh in portrait layout.
html=html.replace('<details id="lauraBodyControls" open>','<details id="lauraBodyControls">')
html=html.replace('<summary>Flat chest • Hips • Breathing</summary>','<summary>Hips • Breathing (tap to open)</summary>')
viewer=R/(NEW+'_ChromeViewer.html');viewer.write_text(html)
check=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html,flags=re.S)
assert check and base64.b64decode(''.join(check.group(1).split()))==output
assert "mesh.morphTargetInfluences[6]=0;" in html
qa={'native3Dsource':'Genuine owner-provided Genesis9 Part1 male/female DSF morphology, independently SHA verified',
    'sourceV4':V4_GLB_SHA,'nativeG9bones':138,'height_m':.9144,'flatChestBakedIntoBaseVertexPositions':True,
    'oldFailedBreastTargetDisabled':True,'hipControlPreserved':True,'breathingControlPreserved':True,
    'breastReductionsVsV4FullSizeGeometry':sides,'modelSHA256':hashlib.sha256(output).hexdigest(),
    'viewerSHA256':hashlib.sha256(html.encode()).hexdigest(),'ownerVisualAcceptance':False}
(R/(NEW+'_QA.json')).write_text(json.dumps(qa,indent=2))
print('LAURA_V5_NATIVE_DAZ_FLAT_CHEST_BAKED_VALIDATED',json.dumps(qa),flush=True)
