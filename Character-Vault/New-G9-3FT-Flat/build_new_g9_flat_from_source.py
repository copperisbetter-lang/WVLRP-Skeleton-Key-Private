#!/usr/bin/env python3
"""New independent 3ft G9 adult: SOURCE-NEUTRAL flat torso from the start.
Uses only authentic original DAZ Genesis9 geometry and the verified original
DAZ face/rig/photo-skin scaffold; explicitly NOT old Laura V1-V5 breast edits.
Screen-review required; original photo texture may include feminine breast paint.
"""
import base64,hashlib,io,json,math,re,struct,zipfile,gzip
from pathlib import Path
import numpy as np
ROOT=Path('/mnt/data')
BACKUP=ROOT/'Yan_V1-V9_Rebuildable_Models_Viewers_2026-11-10.zip'
EXPECTED='ee70c0587c70358781a009fd12dbaf0730ed6c07da5918d3a3bb47ade565eee6'
OWNER_MALE_PACK=ROOT/'IM00086958-01_Genesis9StarterEssentials1Of3.zip'
OWNER_MALE_PACK_SHA='4a4ad039683a9b1b877df26e92f7a57acd74cb120d2a6974587519f03b98a745'
BASE='NewG9_3FT_FlatNeutralSource_V1'
TARGET_H=0.9144
def sha(data):return hashlib.sha256(data).hexdigest()
assert sha(BACKUP.read_bytes())==EXPECTED
with OWNER_MALE_PACK.open('rb') as p:
 h=hashlib.sha256()
 for chunk in iter(lambda:p.read(1048576),b''):h.update(chunk)
assert h.hexdigest()==OWNER_MALE_PACK_SHA
with zipfile.ZipFile(BACKUP) as allzip:
 assert allzip.testzip() is None
 manifest=json.loads(allzip.read('YAN_V1_V9_ARCHIVE_MANIFEST.json'))
 known={x['name']:x['sha256'] for x in manifest['files']}
 files=['G9_First_Real_Base_Figure_Source_Inspection.zip','Yan_G9_Original_DAZ_SkinUV_Assets.zip',
        'Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs.glb',
        'Yan_Genesis9_V8_Three_Genuine_DAZ_Head_Morphs_Viewer.html']
 raw_src={}
 for name in files:
  data=allzip.read(name)
  assert sha(data)==known[name],name
  raw_src[name]=data

basezip=zipfile.ZipFile(io.BytesIO(raw_src[files[0]]))
uvzip=zipfile.ZipFile(io.BytesIO(raw_src[files[1]]))
def dsf(z,suffix):
 candidates=[f for f in z.namelist() if f.endswith(suffix)]
 assert len(candidates)==1,(suffix,candidates)
 data=z.read(candidates[0])
 if data[:2]==b'\x1f\x8b':data=gzip.decompress(data)
 return json.loads(data)
root=dsf(basezip,'/Base/Genesis9.dsf')
geo=root['geometry_library'][0]
original_cm=np.asarray(geo['vertices']['values'],dtype=np.float64)
assert len(original_cm)==25182
def morph(d):
 vals=np.asarray(d['modifier_library'][0]['morph']['deltas']['values'],dtype=np.float64)
 out=np.zeros_like(original_cm)
 if len(vals):
  ids=vals[:,0].astype(np.int64)
  assert ids.min()>=0 and ids.max()<len(out)
  np.add.at(out,ids,vals[:,1:4])
 return out
fem_body=morph(dsf(basezip,'BaseFeminine_body_bs_Body.dsf'))
fem_head=morph(dsf(basezip,'BaseFeminine_head_bs_Head.dsf'))
with zipfile.ZipFile(OWNER_MALE_PACK) as male_package:
 male_dsf_path='Content/data/Daz 3D/Genesis 9/Base/Morphs/Daz 3D/Base Masculine 9/BaseMasculine_body_bs_Body.dsf'
 source=male_package.read(male_dsf_path)
 if source[:2]==b'\x1f\x8b':source=gzip.decompress(source)
 male_delta=morph(json.loads(source))
scale_source=1.8034/((original_cm+fem_body+fem_head)[:,1].max()*.01)
assert .9<scale_source<1.2
native_neutral=original_cm*.01*scale_source
native_masculine=(original_cm+male_delta)*.01*scale_source

uv=dsf(uvzip,'Base Multi UDIM.dsf')['uv_set_library'][0]
patch={(int(pi),int(ci)):int(ui) for pi,ci,ui in uv['polygon_vertex_indices']}
seen=set();mapping=[]
for pi,poly in enumerate(geo['polylist']['values']):
 mat=int(poly[1])
 for ci,vid in enumerate(poly[2:]):
  vid=int(vid)
  key=(vid,patch.get((pi,ci),vid),mat)
  if key not in seen:
   seen.add(key);mapping.append(vid)
mapping=np.asarray(mapping,dtype=np.int64)
assert len(mapping)==25772
neutral=native_neutral[mapping].astype(np.float32)
masculine=native_masculine[mapping].astype(np.float32)
flat_donor=neutral.copy()
flat_donor[:,2]=np.minimum(neutral[:,2],masculine[:,2])
raw=raw_src[files[2]]
assert raw[:4]==b'glTF'
parts=[];off=12
while off<len(raw):
 length,kind=struct.unpack_from('<II',raw,off);off+=8
 parts.append((kind,raw[off:off+length]));off+=length
assert off==len(raw) and [q[0] for q in parts]==[0x4e4f534a,0x004e4942]
J=json.loads(parts[0][1]);DB=bytearray(parts[1][1])
assert len(J['skins'][0]['joints'])==138
mesh=J['meshes'][0]
prims=mesh['primitives']
assert len(prims)>1 and all(len(p['targets'])==3 for p in prims)
assert all(p['attributes']['POSITION']==prims[0]['attributes']['POSITION'] for p in prims)
assert all(p['attributes']['NORMAL']==prims[0]['attributes']['NORMAL'] for p in prims)
def read_ai(i):
 a=J['accessors'][i];v=J['bufferViews'][a['bufferView']]
 types={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
 dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 off=v.get('byteOffset',0)+a.get('byteOffset',0)
 return np.frombuffer(DB,types,count=a['count']*dim,offset=off).reshape((-1,dim)).copy()
p=prims[0]
render=read_ai(p['attributes']['POSITION'])
laura=render+read_ai(p['targets'][0]['POSITION'])
kat=render+read_ai(p['targets'][1]['POSITION'])
amala=render+read_ai(p['targets'][2]['POSITION'])
assert kat.shape==neutral.shape==(25772,3)
# Owner's current screenshot has Kat highlighted, even though original face
# selection was Laura. Preserve both; Kat initially active to match screenshot.
face_default='Kat'
selected=kat.copy()
x,y,z=selected.T
bottom=float(y.min());top=float(y.max());height=top-bottom
assert 1.6<height<2.1,height
fy=(y-bottom)/height
def smooth(a,b,arr):
 t=np.clip((arr-a)/(b-a),0,1)
 return t*t*(3-2*t)
# Body is not a reduced-breast clone. Build surface by using actual original
# non-feminized Genesis9 neutral body in the entire front chest region.
# Smooth blend at edges, never touching arms, waist, head, or back.
side_mask=(1.-smooth(.17,.225,np.abs(x)))
vertical=smooth(.605,.67,fy)*(1.-smooth(.81,.866,fy))
front=smooth(-.030,.018,z)
mask=(side_mask*vertical*front).astype(np.float32)
# The neutral body is the authority for upper chest contour. Full replacement
# across central frontal torso, with feathering near sides/neck/underarm.
new_base=selected*(1.-mask[:,None])+flat_donor*mask[:,None]
new_base=new_base.astype(np.float32)
# Restrict to physical breast anterior region for comparative numeric QA.
zone=(np.abs(x)>.044)&(np.abs(x)<.13)&(fy>.69)&(fy<.785)&(z>.045)
assert zone.sum()>175,zone.sum()
center_mask=mask[zone]
assert np.quantile(center_mask,.75)>.88,('central chest not mostly neutral',np.quantile(center_mask,.75))
change=(selected[:,2]-new_base[:,2])
stats={}
for label,sign in (('left',-1),('right',1)):
 region=zone&(x*sign>.045)
 assert region.sum()>60,label
 v_before=float(np.percentile(selected[region,2],85))
 v_after=float(np.percentile(new_base[region,2],85))
 v_neutral=float(np.percentile(flat_donor[region,2],85))
 stats[label]={'vertices':int(region.sum()),'previous_native_feminine_front_z_m':v_before,
               'fresh_flat_masculine_neutral_front_z_m':v_neutral,'output_front_z_m':v_after,
               'reduction_m':v_before-v_after}
 print('SOURCE_FLAT_SIDE_TEST',label,v_before,v_after,v_neutral,flush=True)
 assert v_before-v_after>.012,(label,v_before,v_after)
 assert abs(v_after-v_neutral)<.014,(label,'not sufficiently flat at source',v_after,v_neutral)
# New blank figure keeps source chest flat because we will NOT apply any
# source feminine-body morph after construction; face alternatives are head-only.
assert np.allclose(new_base[(fy<.57)|(fy>.9)],selected[(fy<.57)|(fy>.9)],atol=1e-7)
assert np.allclose(new_base[:,1],selected[:,1],atol=.03)
tris=np.concatenate([read_ai(q['indices']).reshape(-1,3) for q in prims]).astype(np.int32)
assert tris.min()>=0 and tris.max()<len(new_base)
def calc_norm(v):
 t=v[tris]
 n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 out=np.zeros_like(v,dtype=np.float32)
 for k in range(3):np.add.at(out,tris[:,k],n)
 length=np.linalg.norm(out,axis=1);length[length<1e-9]=1
 return out/length[:,None]

# Head-only DAZ morphs preserve the source-neutral chest for every face.
headmask=smooth(.805,.875,fy).astype(np.float32)
deltas=[(laura-selected)*headmask[:,None],
        np.zeros_like(selected,dtype=np.float32),
        (amala-selected)*headmask[:,None]]
def bell(a,center,width):return np.exp(-.5*((a-center)/width)**2)
# Hip slider is a standalone new shape built on the source-neutral figure,
# independent from discarded Laura V1-V5 mesh targets.
hipmask=bell(fy,.50,.087)*np.clip((np.abs(x)-.017)/.14,0,1)
hip=np.zeros_like(new_base,dtype=np.float32)
hip[:,0]=(np.sign(x)*.037*hipmask).astype(np.float32)
hip[:,2]=(np.sign(z)*.004*hipmask).astype(np.float32)
# Light front ribcage expansion only for breathing, not a breast inflation.
breathmask=bell(fy,.72,.083)*(1.-smooth(.175,.23,np.abs(x)))*smooth(-.016,.042,new_base[:,2])
breath=np.zeros_like(new_base,dtype=np.float32)
breath[:,2]=(.008*breathmask).astype(np.float32)
breath[:,0]=(np.sign(x)*.0015*breathmask).astype(np.float32)
deltas.extend([hip,breath])
assert len(deltas)==5
def view(data,target=34962):
 while len(DB)%4:DB.append(0)
 at=len(DB);DB.extend(data)
 J['bufferViews'].append({'buffer':0,'byteOffset':at,'byteLength':len(data),'target':target})
 while len(DB)%4:DB.append(0)
 return len(J['bufferViews'])-1
def accessor(a):
 arr=np.ascontiguousarray(a,dtype=np.float32)
 J['accessors'].append({'bufferView':view(arr.tobytes()),'byteOffset':0,'componentType':5126,
                       'count':len(arr),'type':'VEC3','min':arr.min(axis=0).tolist(),
                       'max':arr.max(axis=0).tolist()})
 return len(J['accessors'])-1
pos_id=accessor(new_base)
normbase=calc_norm(new_base)
norm_id=accessor(normbase)
new_targets=[]
for d in deltas:
 d=d.astype(np.float32)
 nd=calc_norm(new_base+d)-normbase
 new_targets.append({'POSITION':accessor(d),'NORMAL':accessor(nd)})
for q in prims:
 q['attributes']['POSITION']=pos_id
 q['attributes']['NORMAL']=norm_id
 q['targets']=new_targets
# There is NO feminine-body chest morph and NO flattening morph to reapply.
# Kat = second original face, selected in the user's current actual screenshot.
default_weights=[0.0,1.0,0.0,-.86,0.0]
mesh['weights']=default_weights
mesh['extras']={'freshFlatNeutralGenesis9FromOriginalDAZ':True,
                'nativeOriginalGenesis9NeutralMeshVertices':25182,
                'renderBodyVertices':25772,'facePresetChoices':['Laura','Kat','Amala'],
                'initialFace':face_default,
                'morphIndices':{'LauraHead':0,'KatHead':1,'AmalaHead':2,'HipWidth':3,'Breathing':4},
                'originalBodyChestSource':'TRUE unmodified neutral DAZ Genesis9.dsf, not a previous reduced breast mesh',
                'flatTorsoShapeIsBaseMesh':True,
                'preservedNativeG9BoneJoints':138}
for n in J['nodes']:
 if n.get('mesh')==0:n['weights']=default_weights.copy()
# Original user old custom V8 hidden hair/brow/lash nodes stay hidden for now.
model_height=float(np.ptp(new_base[:,1]))
assert 1.6<model_height<2.1
scale=TARGET_H/model_height
lowest=float(new_base[:,1].min())
oldroots=list(J['scenes'][J.get('scene',0)]['nodes'])
rootidx=len(J['nodes'])
J['nodes'].append({'name':'GENESIS9_NEW_FLAT_BASE_REAL_36_INCH_RIG',
                   'children':oldroots,'scale':[scale]*3,
                   'translation':[0,-lowest*scale,0]})
J['scenes'][J.get('scene',0)]['nodes']=[rootidx]
J['asset']['generator']='New genuine DAZ Genesis9 neutral-flat torso female adult face 3ft separate asset'
J['asset'].setdefault('extras',{})['newFlatG9V1']={
 'body_source':'Original owner DAZ Genesis9 neutral AND original masculine base figure at chest only, source files not V1-V5 edits',
 'face_source':'Original verified DAZ Kat selected + Laura/Amala head-only alternatives',
 'ownerScreenshotHasKatSelected':True,'ownerPreviousLauraFaceAlsoSelectable':True,
 'originalFileSHA256':EXPECTED,'originalMalePart1OriginalSHA256':OWNER_MALE_PACK_SHA,'originalNativeG9Bones':138,
 'modelHeightBeforeScale_m':model_height,'uniformFullRigScale':scale,'height_m':TARGET_H,
 'bodyNativeFlatSourceFromOutset':True,'notDerivedFromV1V2V3V4V5Laura':True,
 'breastlessBaseBody':True,'hipDefault':-.86,'breathingStrengthDefault':.06,
 'longBlondeHair':'not yet fitted','greyGreenEyes':'not yet finalized',
 'fullLips':'source head not yet adjusted','ownerVisualApproval':False}
J['buffers'][0]['byteLength']=len(DB)
packed=json.dumps(J,separators=(',',':')).encode()
packed+=b' '*((-len(packed))%4)
glb=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(packed)+8+len(DB)))
glb.extend(struct.pack('<II',len(packed),0x4e4f534a));glb.extend(packed)
glb.extend(struct.pack('<II',len(DB),0x004e4942));glb.extend(DB)
assert struct.unpack_from('<I',glb,8)[0]==len(glb)
model=ROOT/(BASE+'.glb');model.write_bytes(glb)
# Start from original reusable native G9 V8 phone viewer, not V4/V5 viewer code.
html=raw_src[files[3]].decode('utf-8')
html=re.sub(r'<title>.*?</title>','<title>NEW Genesis9 3ft Flat-Neutral Chest from Source</title>',html,count=1,flags=re.S)
html=re.sub(r'<h1>.*?</h1>','<h1>NEW G9 3FT - ORIGINAL FLAT BASE - HIPS / BREATHING</h1>',html,count=1,flags=re.S)
html=html.replace('Yan V8: Try Laura / Kat / Amala','NEW 3-foot G9: genuine original neutral flat-torso geometry; choose Laura/Kat/Amala face.')
html=html.replace('Yan V8: Original DAZ Genesis 9','NEW original flat-base Genesis9 DAZ')
# The true figure is neutral flat already; face actions only affect head mesh.
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pat,html,flags=re.S);assert m
encoded=base64.b64encode(glb).decode('ascii')
encoded='\n'.join(encoded[i:i+160] for i in range(0,len(encoded),160))
html=html[:m.start(2)]+encoded+html[m.end(2):]
# New compact panel hidden until tapped to avoid covering character on phone.
ctrl='''<style id="fresh-g9-flat-controls-css">
#freshG9Panel{position:fixed;right:9px;bottom:8px;z-index:9999;width:min(310px,94vw);max-height:55vh;overflow:auto;background:rgba(13,27,41,.96);color:#dcefff;border:1px solid #4b7590;border-radius:12px;padding:9px 12px;font:13px system-ui,sans-serif}
#freshG9Panel summary{cursor:pointer;font-weight:700}
#freshG9Panel label{display:flex;justify-content:space-between;align-items:center;margin-top:8px}
#freshG9Panel input[type=range]{width:100%;min-height:27px;accent-color:#7bc6f3;touch-action:pan-x}
#freshG9Panel input[type=checkbox]{width:18px;height:18px;accent-color:#7bc6f3}
#freshG9Panel button{background:#294966;color:white;border:1px solid #6285a2;border-radius:8px;margin-top:6px;padding:7px}
#freshG9Panel small{display:block;font-size:11px;color:#b6c7d9;margin-top:7px}
</style>
<details id="freshG9Panel">
 <summary>Hips &amp; breathing — tap to open</summary>
 <small>Flat source torso is built into this NEW model. No breast controls or flattening patches.</small>
 <label for="freshHip">Hip width <output id="freshHipOut">−86%</output></label>
 <input type="range" id="freshHip" min="-100" max="100" value="-86" step="1">
 <label for="freshBreathCheck"><input type="checkbox" id="freshBreathCheck" checked> Simulated breathing</label>
 <label for="freshBreathPower">Breath intensity <output id="freshBreathOut">6%</output></label>
 <input type="range" id="freshBreathPower" min="0" max="100" value="6" step="1">
 <button id="freshReset" type="button">Reset -86% hips / 6% breathing</button>
 <button id="freshSave" type="button">Save settings JSON</button>
 <small>Original Genesis9, 138 skin joints, 3ft. Face options don't reintroduce breasts.</small>
</details>
<script id="fresh-g9-controls-js">
(function(){
"use strict";
const hips=document.getElementById('freshHip'),breath=document.getElementById('freshBreathCheck'),power=document.getElementById('freshBreathPower');
let meshes=[],t0=performance.now();
function update(){
 document.getElementById('freshHipOut').textContent=hips.value+'%';
 document.getElementById('freshBreathOut').textContent=power.value+'%';
 for(const m of meshes){m.morphTargetInfluences[3]=Number(hips.value)/100;}
}
function tick(t){
 const k=(1-Math.cos(2*Math.PI*(t-t0)/4200))/2;
 const intensity=breath.checked?.5*Number(power.value)/100*k:0;
 for(const m of meshes)m.morphTargetInfluences[4]=intensity;
 requestAnimationFrame(tick);
}
function init(){
 const scene=window.__YAN_V6_SCENE;
 if(!scene){requestAnimationFrame(init);return;}
 scene.traverse(o=>{if(o.isMesh&&o.morphTargetInfluences&&o.morphTargetInfluences.length>=5)meshes.push(o)});
 if(!meshes.length){document.querySelector('#freshG9Panel summary').textContent='Source mesh unavailable';return;}
 hips.addEventListener('input',update);power.addEventListener('input',update);
 document.getElementById('freshReset').onclick=()=>{hips.value=-86;power.value=6;breath.checked=true;update();};
 document.getElementById('freshSave').onclick=()=>{
  const data=JSON.stringify({model:'NEW_G9_3FT_SOURCE_FLAT',flatTorsoNative:true,face:document.body.dataset.yanDazHeadPreset||'Kat',height_m:.9144,hip:Number(hips.value)/100,breathing:breath.checked,breathingIntensity:Number(power.value)/100},null,2);
  const url=URL.createObjectURL(new Blob([data],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='NEW_G9_3FT_FlatBase_Settings.json';a.click();
  setTimeout(()=>URL.revokeObjectURL(url),2000);
 };
 update();document.body.dataset.freshG9FlatSource='true';requestAnimationFrame(tick);
}
init();
})();
</script>'''
assert '</body></html>' in html
html=html.replace('</body></html>',ctrl+'</body></html>')
viewer=ROOT/(BASE+'_ChromeViewer.html');viewer.write_text(html)
emb=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html,flags=re.S)
assert emb and base64.b64decode(''.join(emb.group(1).split()))==glb
assert all(s in html for s in ('freshHip','freshBreathPower','morphTargetInfluences[4]','setHead(\'Kat\')'))
report={
 'actualFreshNewModelFromOriginalDAZ':True,'noOldLauraV1V2V3V4V5Mesh':True,
 'originalSourceArchiveSHA256':EXPECTED,'sourceOriginalNativeG9Vertices':25182,'renderVertices':25772,
 'nativeSkinJoints':138,'originalNeutralAndMasculineBodyTorso':True,
 'selectedFace':'Kat - chosen in owner V5 screenshot; Laura button retained',
 'finalHeightMeters':TARGET_H,'originalModelHeightMeters':model_height,'fullRigScale':scale,
 'breastProfileBeforeAndTrueNeutralAfter':stats,
 'flatNativeSourceMaskMax':float(mask.max()),'flatNativeSourceMaskBreastP75':float(np.percentile(center_mask,75)),
 'reconstructedMorphNames':['Laura head','Kat head','Amala head','Hip width','Breathing'],
 'sourceSkinFamilyDefault':'04 natural','hipScreenshotSetting':-.86,'breathScreenshotSetting':.06,
 'sourceGLBBinPreservedExceptNewVertexAndNormalAccessors':True,
 'GLBSHA256':sha(glb),'HTMLSHA256':sha(html.encode()),
 'hairLongBlondeFitted':False,'irisGreyGreenFitted':False,'lipsFinalApproved':False,
 'ownerVisualApproval':False}
(ROOT/(BASE+'_QA.json')).write_text(json.dumps(report,indent=2))
print('FRESH_G9_THREE_FOOT_FLAT_NEUTRAL_BODY_BUILT',json.dumps(report),flush=True)
