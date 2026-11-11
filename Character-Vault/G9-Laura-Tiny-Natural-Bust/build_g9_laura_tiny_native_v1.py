#!/usr/bin/env python3
"""NEW independent adult G9 Laura at 3 feet, extremely small natural breast shape.

Genuine owner-provided original Genesis9 BaseFeminine + genuine DAZ breast
compression left/right morphs (both 100%, their authentic maximum). No previous
owner-rejected flat-shelf models, masculine torso meshes or hand-painted chest.
The result must have a soft natural contour, not a breastless geometric plane.
"""
import base64, hashlib, io, json, math, re, struct, zipfile, gzip
from pathlib import Path
import numpy as np

R=Path('/mnt/data')
ARCHIVE=R/'Yan_V1-V9_Rebuildable_Models_Viewers_2026-11-10.zip'
PART1=R/'IM00086958-01_Genesis9StarterEssentials1Of3.zip'
NAME='Laura_G9_3FT_VERY_SMALL_NATURAL_BREASTS_V1'
ARCH_SHA='ee70c0587c70358781a009fd12dbaf0730ed6c07da5918d3a3bb47ade565eee6'
PART1_SHA='4a4ad039683a9b1b877df26e92f7a57acd74cb120d2a6974587519f03b98a745'
# Owner: as small as the authentic source figure's original L/R controls go.
NATIVE_LEFT_MAX=1.0
NATIVE_RIGHT_MAX=1.0
# 65% native Feminine body balances tiny bust and small hips while retaining
# authentic adult woman's base anatomy; face Laura preserved unchanged.
NATIVE_FEM_BODY_AMOUNT=.65
HEIGHT_M=.9144
HIPS=-.86
BREATH=.06
def sha(buf):
 return hashlib.sha256(buf).hexdigest()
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
  d=daz.read(path)
  return json.loads(gzip.decompress(d) if d[:2]==b'\x1f\x8b' else d)
 geo=read('Content/data/Daz 3D/Genesis 9/Base/Genesis9.dsf')['geometry_library'][0]
 points=np.asarray(geo['vertices']['values'],dtype=np.float64)
 poly=geo['polylist']['values']
 assert len(points)==25182
 def native_delta(p):
  d=read('Content/data/Daz 3D/Genesis 9/Base/Morphs/Daz 3D/'+p)
  a=np.asarray(d['modifier_library'][0]['morph']['deltas']['values'],dtype=np.float64)
  result=np.zeros_like(points)
  ids=a[:,0].astype(np.int64)
  assert ids.min()>=0 and ids.max()<len(points)
  np.add.at(result,ids,a[:,1:4])
  return result
 femme=native_delta('Base Feminine 9/BaseFeminine_body_bs_Body.dsf')
 head=native_delta('Base Feminine 9/BaseFeminine_head_bs_Head.dsf')
 flattenL=native_delta('Base Pose/body_bs_BreastsFlattenLeft.dsf')
 flattenR=native_delta('Base Pose/body_bs_BreastsFlattenRight.dsf')
 assert int(np.count_nonzero(flattenL[:,2]))>=450
 assert int(np.count_nonzero(flattenR[:,2]))>=450
 # Crosscheck the exact figure source is in centimeters and source archived
 # V8 exporter used 1.8034m nominal before any owner uniform 3ft scaling.
 src_scale=1.8034/(float((points+femme+head)[:,1].max())*.01)
 assert .9<src_scale<1.2,src_scale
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
# This transformation never uses any failed old flat-chest geometry. The
# true native DAZ morphs modify original full-size feminine source model.
full_body_source=source_base+daZlaura
feminine_reduction=-(1.0-NATIVE_FEM_BODY_AMOUNT)*femme[mapping]*(.01*src_scale)
authentic_breast_change=(flattenL[mapping]*NATIVE_LEFT_MAX+flattenR[mapping]*NATIVE_RIGHT_MAX)*(.01*src_scale)
native_offset=(feminine_reduction+authentic_breast_change).astype(np.float32)
assert native_offset.shape==source_base.shape
assert np.all(np.isfinite(native_offset))
new_base=(source_base+native_offset).astype(np.float32)
laura_figure=new_base+daZlaura
assert np.all(np.isfinite(laura_figure))
fy=(laura_figure[:,1]-float(laura_figure[:,1].min()))/float(np.ptp(laura_figure[:,1]))
x,y,z=full_body_source.T
chest=(np.abs(x)>.045)&(np.abs(x)<.13)&(fy>.67)&(fy<.79)&(z>.04)
assert int(chest.sum())>300
comparisons={}
for side,sgn in [('left',-1),('right',1)]:
 m=chest&(x*sgn>.045)
 assert m.sum()>110,(side,m.sum())
 b=float(np.percentile(full_body_source[m,2],85))
 aft=float(np.percentile(laura_figure[m,2],85))
 comps={ 'vertices':int(m.sum()),'original_G9_feminine_p85_front_m':b,
  'tiny_source_p85_front_m':aft,'change_m':b-aft}
 comparisons[side]=comps
 print('AUTHENTIC_DAZ_TINIEST_BREAST_PROFILE',side,comps,flush=True)
 assert b-aft>.0065,('source authentic controls did not significantly reduce bust',side,b,aft)
# preserve face/head 100% Laura; native breast reductions are body, not head.
# DO NOT create a flat-chested shelf, interpolated rib wall or chest region
# mask; native 490-vertex-per-side DAZ continuous shape is authoritative.
# Apply real thigh/hip owner slider, breathing only subtle chest movement.
def gaussian(v,c,s):return np.exp(-.5*((v-c)/s)**2)
hipmask=gaussian(fy,.50,.087)*np.clip((np.abs(laura_figure[:,0])-.017)/.14,0,1)
hip=np.zeros_like(source_base,dtype=np.float32)
hip[:,0]=(np.sign(laura_figure[:,0])*.037*hipmask).astype(np.float32)
hip[:,2]=(np.sign(laura_figure[:,2])*.004*hipmask).astype(np.float32)
breathmask=gaussian(fy,.726,.085)*np.clip((.2-np.abs(laura_figure[:,0]))/.06,0,1)*np.clip((laura_figure[:,2]+.017)/.08,0,1)
breath=np.zeros_like(source_base,dtype=np.float32)
breath[:,2]=(.007*breathmask).astype(np.float32)
breath[:,0]=(np.sign(laura_figure[:,0])*.0015*breathmask).astype(np.float32)
deltas=[hip,breath]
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
headtargets=[]
for i in range(3):
 d=old_accessor(p['targets'][i]['POSITION']).astype(np.float32)
 nn=normals(new_base+d)-base_norm
 headtargets.append({'POSITION':add_acc(d),'NORMAL':add_acc(nn)})
for d in deltas:
 headtargets.append({'POSITION':add_acc(d),'NORMAL':add_acc(normals(new_base+d)-base_norm)})
for q in prims:
 q['attributes']['POSITION']=new_pos
 q['attributes']['NORMAL']=new_norm
 q['targets']=headtargets
body['weights']=[1.,0.,0.,HIPS,0.]
body['extras']={
 'character':'Fresh Laura G9 tiny natural-bust original-only',
 'nativeFullOriginalDAZBreastFlattenLeft':NATIVE_LEFT_MAX,
 'nativeFullOriginalDAZBreastFlattenRight':NATIVE_RIGHT_MAX,
 'sourceBaseFeminineBodyStrength':NATIVE_FEM_BODY_AMOUNT,
 'initialFace':'Laura',
 'morphTargets':['LauraFace','KatFace','AmalaFace','HipWidth','Breathing'],
 'originalDAZSourceNoHandmadeFlatChest':True,
 'actualG9RigJoints':138,
 'source_Flat_V1_and_V2_rejected':True
}
for node in J['nodes']:
 if node.get('mesh')==0:node['weights']=list(body['weights'])
original_ht=float(np.ptp(laura_figure[:,1]))
assert 1.6<original_ht<2.1,original_ht
factor=HEIGHT_M/original_ht
bottom=float(laura_figure[:,1].min())
oldroots=list(J['scenes'][J.get('scene',0)]['nodes'])
idx=len(J['nodes'])
J['nodes'].append({'name':'NEW_REAL_GENESIS9_LAURA_36_INCH_INDEPENDENT',
 'children':oldroots,'scale':[factor]*3,'translation':[0,-bottom*factor,0]})
J['scenes'][J.get('scene',0)]['nodes']=[idx]
J['asset']['generator']='Original DAZ Genesis9 Laura female, stock tiny-breast max L+R, owner-independent'
J['asset'].setdefault('extras',{})['freshTinyNaturalLaura']={
 'ownerAge':18,'ownerFinalHeightMeters':HEIGHT_M,'actualOriginalBodyHeight':original_ht,
 'scaleFactor':factor,'actualOriginalDAZBreastFlattenLR':[1.,1.],
 'originalDAZFemaleBodyFraction':NATIVE_FEM_BODY_AMOUNT,
 'ownerRequested':'as small as native DAZ morphs can be while still natural, NOT flat',
 'breastProfileBeforeAfterFullSize':comparisons,'flatPlateHandEditing':False,
 'nativeRigJoints':138,'originalProprietarySkinMaterialsPreserved':True,
 'hipDefault':HIPS,'breathingIntensity':BREATH,
 'longBlondeHairFitted':False,'greyGreenEyesFinalized':False,'fullLipsFinalized':False,
 'ownerAccepted':False}
J['buffers'][0]['byteLength']=len(BIN)
jd=json.dumps(J,separators=(',',':')).encode()
jd+=b' '*(-len(jd)%4)
out=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(jd)+8+len(BIN)))
out.extend(struct.pack('<II',len(jd),0x4e4f534a));out.extend(jd)
out.extend(struct.pack('<II',len(BIN),0x004e4942));out.extend(BIN)
assert struct.unpack_from('<I',out,8)[0]==len(out)
glb=R/(NAME+'.glb');glb.write_bytes(out)
# Original authentic, previously tested standalone G9 viewer.
html=originals[htmlname].decode('utf-8')
html=re.sub(r'<title>.*?</title>','<title>Laura • 3-foot Genesis 9 • very tiny natural bust</title>',html,count=1,flags=re.S)
html=re.sub(r'<h1>.*?</h1>','<h1>NEW LAURA G9 3 FT • TINY NATURAL BUST • HIPS / BREATHING</h1>',html,count=1,flags=re.S)
# SOURCE BUG: old 3-face viewer only initialized face control when 3 morphs;
# our genuine new figure has 5 (3 heads + hips + breathing).
assert 'obj.morphTargetInfluences.length===3' in html
html=html.replace('obj.morphTargetInfluences.length===3','obj.morphTargetInfluences.length>=5')
assert "setHead('Kat')" in html
html=html.replace("setHead('Kat')","setHead('Laura')")
html=html.replace('<button type="button" id="yanHeadKat" aria-pressed="true">Kat</button>',
                  '<button type="button" id="yanHeadKat">Kat</button>')
html=html.replace('<button type="button" id="yanHeadLaura">Laura</button>',
                  '<button type="button" id="yanHeadLaura" aria-pressed="true">Laura</button>')
html=html.replace('<span>Hair/lashes hidden for face comparison</span>',
                  '<span>Laura selected • stock DAZ ultra-small natural breast shape</span>')
html=html.replace('Yan V8: Original DAZ Genesis 9','NEW ORIGINAL DAZ Laura tiny-natural G9')
# Match actual real GLB; never put another source-neutral flat torso in viewer.
embedded=re.search(r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)',html,flags=re.S)
assert embedded
b64=base64.b64encode(out).decode()
b64='\n'.join(b64[i:i+160] for i in range(0,len(b64),160))
html=html[:embedded.start(2)]+b64+html[embedded.end(2):]
controls='''<style id="tinyNaturalControlStyles">
#newTinyControls{position:fixed;right:8px;bottom:8px;z-index:9999;width:min(308px,92vw);max-height:54vh;overflow:auto;color:#e0f0fa;background:#0c1d2ff5;border:1px solid #4a6b85;border-radius:12px;padding:10px 12px;font:13px system-ui,sans-serif}
#newTinyControls summary{font-weight:750;cursor:pointer}
#newTinyControls label{display:flex;align-items:center;justify-content:space-between;margin:9px 0 4px}
#newTinyControls input[type=range]{width:100%;min-height:26px;accent-color:#7bc6f3}
#newTinyControls input[type=checkbox]{width:18px;height:18px;accent-color:#7bc6f3}
#newTinyControls small{display:block;font-size:11px;opacity:.85;margin-top:8px}
</style>
<details id="newTinyControls"><summary>Hips &amp; gentle breathing • tap</summary>
<small>True original DAZ maximum small-breast morphs on the model. No breast shaper or flat torso plate.</small>
<label for="tinyHips">Hip width <output id="tinyHipsOut">-86%</output></label>
<input id="tinyHips" type="range" min="-100" max="100" value="-86" step="1">
<label for="tinyBreath"><input id="tinyBreath" type="checkbox" checked> Simulated breathing</label>
<label for="tinyBreathIntensity">Breath intensity <output id="tinyBreathOut">6%</output></label>
<input id="tinyBreathIntensity" type="range" min="0" max="100" value="6" step="1">
<small>Laura face is default. Her final height is 3 feet. This is a separate new original G9 character.</small>
</details>
<script id="tinyNaturalBreathingController">
(function(){"use strict";
const hip=document.getElementById('tinyHips'),enabled=document.getElementById('tinyBreath'),strength=document.getElementById('tinyBreathIntensity');
let objects=[],start=performance.now();
function update(){
 document.getElementById('tinyHipsOut').textContent=hip.value+'%';
 document.getElementById('tinyBreathOut').textContent=strength.value+'%';
 for(const o of objects)o.morphTargetInfluences[3]=Number(hip.value)/100;
}
function tick(t){
 const cycle=(1-Math.cos(2*Math.PI*(t-start)/4200))/2;
 const val=enabled.checked?Number(strength.value)/100*cycle:0;
 for(const o of objects)o.morphTargetInfluences[4]=val;
 requestAnimationFrame(tick);
}
function init(){
 const scene=window.__YAN_V6_SCENE;
 if(!scene){requestAnimationFrame(init);return;}
 scene.traverse(o=>{if(o.isMesh&&o.morphTargetInfluences&&o.morphTargetInfluences.length>=5)objects.push(o)});
 if(!objects.length){document.querySelector('#newTinyControls summary').textContent='3D model not yet loaded';return;}
 hip.addEventListener('input',update);strength.addEventListener('input',update);
 update();document.body.dataset.tinyNaturalG9Ready='yes';requestAnimationFrame(tick);
}
init();
})();
</script>'''
assert '</body></html>' in html
html=html.replace('</body></html>',controls+'</body></html>')
viewer=R/(NAME+'_ChromeViewer.html');viewer.write_text(html)
check=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html,flags=re.S)
assert check and base64.b64decode(''.join(check.group(1).split()))==out
assert "setHead('Laura')" in html and 'obj.morphTargetInfluences.length>=5' in html
qa={
 'built':'New independent authentic original DAZ G9 3-foot LAURA figure with maximum original DAZ tiny natural breasts',
 'notDerivedFromOwnerRejectedFlatV1V2':True,
 'authenticOriginalDAZMorphLeftRightMax':[1,1],
 'originalDAZFeminineBodyFraction':NATIVE_FEM_BODY_AMOUNT,
 'realSourceMeshVertexCount':len(source_base),'nativeG9RigBones':138,'height_m':HEIGHT_M,
 'nativeOriginalBodyHeight_m':original_ht,
 'faceDefault':'Laura',
 'breastProfileBeforeAfter':comparisons,
 'hasNoFlatPanelOrRibSurfacePatch':True,'hipDefault':HIPS,'breathingDefault':BREATH,
 'newGLBSHA256':sha(out),'newHTMLSHA256':sha(html.encode()),'realSkinPreserved':True,
 'hairNotFitted':True,'greyGreenEyesNotFinal':True,'fullLipsNotFinal':True,'ownerVisualAcceptance':False
}
(R/(NAME+'_QA.json')).write_text(json.dumps(qa,indent=2))
print('FRESH_LAURA_TINY_NATIVE_BREASTS_REAL_MODEL_BUILT',json.dumps(qa),flush=True)
