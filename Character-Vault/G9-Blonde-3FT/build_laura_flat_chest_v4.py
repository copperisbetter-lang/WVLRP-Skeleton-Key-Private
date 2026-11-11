#!/usr/bin/env python3
"""Laura 3ft V4: replace erroneous inner-edge breast shape with flat chest,
leaving native G9 rig, selected Laura head, hips and simulated breathing intact.
Uses actual source G9 front-torso vertices and a measured smooth chest envelope.
Original V1 V2 V3 files never edited; this new release is owner-review pending.
"""
from pathlib import Path
import json,struct,re,base64,hashlib
import numpy as np
ROOT=Path('/mnt/data')
OLD='Laura_Genesis9_3FT_LOCAL_BREAST_BREATHING_HIP_V3'
NEW='Laura_Genesis9_3FT_FLAT_CHEST_HIP_BREATHING_V4'
V3_GLB_SHA='22f418e864258c016c029da4bc985a5be6660c898378b4fed116949c9339834f'
V3_HTML_SHA='b9c645c2460c03bda988d43e5cc3771fa38f85435f5d56941f9c7fd453b00ab3'
F_GLB=ROOT/(OLD+'.glb')
F_HTML=ROOT/(OLD+'_ChromeViewer.html')
assert hashlib.sha256(F_GLB.read_bytes()).hexdigest()==V3_GLB_SHA,'V3 model source verification failed'
assert hashlib.sha256(F_HTML.read_bytes()).hexdigest()==V3_HTML_SHA,'V3 viewer verification failed'
raw=F_GLB.read_bytes();pos=12;chunks=[]
while pos<len(raw):
 n,t=struct.unpack_from('<II',raw,pos);pos+=8;chunks.append((t,raw[pos:pos+n]));pos+=n
assert pos==len(raw) and [q[0] for q in chunks]==[0x4e4f534a,0x004e4942]
J=json.loads(chunks[0][1]);DB=bytearray(chunks[1][1])
assert len(J['skins'][0]['joints'])==138
body=J['meshes'][0];parts=body['primitives']
assert all(len(p['targets'])==6 for p in parts)
assert list(body['weights'])==[1.,0.,0.,0.,-.25,-.25]
assert all(p['attributes']['POSITION']==parts[0]['attributes']['POSITION'] for p in parts)
def read_acc(i):
 a=J['accessors'][i];v=J['bufferViews'][a['bufferView']]
 dt={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
 dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 off=v.get('byteOffset',0)+a.get('byteOffset',0)
 return np.frombuffer(DB,dtype=dt,count=a['count']*dims,offset=off).reshape((-1,dims)).copy()
p=parts[0]
base=read_acc(p['attributes']['POSITION'])
laura=read_acc(p['targets'][0]['POSITION'])
norm_base=read_acc(p['attributes']['NORMAL'])
assert len(base)>=25000 and base.shape==laura.shape==norm_base.shape
surface=base+laura
x,y,z=surface.T
y0,y1=float(y.min()),float(y.max());h=y1-y0
assert 1.6<h<2.1,(y0,y1,h)
fy=(y-y0)/h
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)

# Measure the existing sternum and outer-rib front surfaces at short vertical
# intervals. This estimates what the chest contour would be without the two
# projecting breast volumes. Avoid z-negative back vertices.
yl=np.arange(.645,.826,.008)
centre=[];sideR=[];sideL=[]
for f in yl:
 sel=(abs(fy-f)<.016)&(z>.005)
 core=z[sel&(np.abs(x)<.024)]
 right=z[sel&(x>.142)&(x<.176)]
 left=z[sel&(x<-.142)&(x>-.176)]
 assert len(core)>4 and len(right)>4 and len(left)>4,(f,len(core),len(right),len(left))
 centre.append(float(np.percentile(core,90)))
 sideR.append(float(np.percentile(right,90)))
 sideL.append(float(np.percentile(left,90)))
# Build a smooth ribcage bridge from actual surface, not an arbitrary broad
# chest push or a mask peaking only at the cleavage.
core_z=np.interp(fy,yl,centre)
outer_z=np.where(x>=0,np.interp(fy,yl,sideR),np.interp(fy,yl,sideL))
s=np.clip(np.abs(x)/.158,0.,1.)
bridge=core_z*(1-s)+outer_z*s
# Breast areas approximately: measured y fraction 0.70-0.78, x 0.04-0.14,
# +Z front; include entire lobe across inner, nipple, outer and lower edge.
lateral=smooth(.017,.042,np.abs(x))*(1.-smooth(.142,.174,np.abs(x)))
vertical=smooth(.665,.708,fy)*(1.-smooth(.77,.82,fy))
front=smooth(.006,.047,z)
mask=lateral*vertical*front
# Only remove protrusion ABOVE the interpolated chest wall, so flat parts of
# sternum / ribs and underlying torso aren't pulled inward. The 1.03 compensates
# slightly for edge taper and is clamped to avoid concave dents.
excess=np.maximum(z-(bridge+.0008),0.)
flat=np.zeros_like(surface,dtype=np.float32)
flat[:,2]=(-1.03*excess*mask).astype(np.float32)
assert np.isfinite(flat).all()
# The y coordinates are *never* changed: preserves true 3-ft measured height.
assert float(np.max(np.abs(flat[:,1])))==0
affected=int((np.abs(flat[:,2])>.001).sum())
biggest=float(-flat[:,2].min())
both={}
for key,sig in (('left',-1),('right',1)):
 m=(x*sig>.042)&(x*sig<.132)&(fy>.716)&(fy<.76)&(z>.06)
 assert int(m.sum())>20,(key,m.sum())
 before=float(np.percentile(z[m],85))
 after=float(np.percentile((z+flat[:,2])[m],85))
 both[key]={'sampled':int(m.sum()),'p85_original_front_z_m':before,'p85_flat_front_z_m':after,'reduction_m':before-after}
 assert before-after>.011,(key,before,after)
assert affected>180,(affected,biggest)
assert .012<biggest<.09,biggest
# A non-breast region should not move materially.
outside=(fy<.64)|(fy>.84)|(np.abs(x)>.20)|(z<0.)
assert float(np.max(np.abs(flat[outside,2])))<1e-5
assert all(len(q['targets'])==6 for q in parts)

tris=np.concatenate([read_acc(q['indices']).reshape(-1,3) for q in parts]).astype(np.int32)
assert tris.min()>=0 and tris.max()<len(base)
def calc_norm(v):
 t=v[tris]
 cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 sums=np.zeros_like(v,dtype=np.float32)
 for k in range(3):np.add.at(sums,tris[:,k],cross)
 norms=np.linalg.norm(sums,axis=1);norms[norms<1e-10]=1
 return sums/norms[:,None]
# Relative to existing Laura face normals; old V3 localized breast strength is
# now zero, so no conflicting inner-edge tweak.
delta_norm=calc_norm(surface+flat)-calc_norm(surface)
def append_view(buf):
 while len(DB)%4:DB.append(0)
 off=len(DB);DB.extend(buf)
 J['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(buf),'target':34962})
 while len(DB)%4:DB.append(0)
 return len(J['bufferViews'])-1
def add_acc(arr):
 a=np.ascontiguousarray(arr,dtype=np.float32)
 J['accessors'].append({'bufferView':append_view(a.tobytes()),'byteOffset':0,'componentType':5126,'count':len(a),'type':'VEC3',
 'min':a.min(axis=0).tolist(),'max':a.max(axis=0).tolist()})
 return len(J['accessors'])-1
target={'POSITION':add_acc(flat),'NORMAL':add_acc(delta_norm)}
for q in parts:q['targets'].append(target)
# Respect owner's screenshot of their actual slider settings: hips -86%,
# breathing intensity 6%, breathing checked. Breast slider removed and flat
# chest shape baked as a full-weight morph in separate GLB.
weights=[1.,0.,0.,0.,-.86,0.,1.]
body['weights']=weights
for node in J['nodes']:
 if node.get('mesh')==0:node['weights']=weights.copy()
body['extras'].update({'actualCharacterDefault':'Flat chested Laura','flatChestMorphIndex':6,
 'chestMorphModel':'source-measured sternum-to-side-rib smooth frontal bridge',
 'oldBreastSliderRemoved':True,'oldInnerBreastShapeWeight':0.,
 'hipDefaultFromOwnerScreenshot':-.86,'breathingIntensityFromOwnerScreenshot':.06})
J['asset']['generator']='Laura G9 3ft V4 owner-requested flat chest; preserving hip and breathing'
J['asset'].setdefault('extras',{})['laura3ftV4']={
 'ownerRequested':'Flat chested; previous controls were pinching inner breast edges',
 'sourceSnapshot':'Actual Laura V3 private verified release',
 'flatChestGeometryTarget':6,'flatChestEnabledByDefault':True,
 'breathingTarget':3,'hipTarget':4,'oldLocalizedWrongBreastTarget':5,
 'ownerScreenshotHipWidth':-.86,'ownerScreenshotBreathingIntensity':.06,
 'nativeRigJoints':138,'height_m':.9144,'ownerVisualQA':False}
J['buffers'][0]['byteLength']=len(DB)
jb=json.dumps(J,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
model_bytes=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(jb)+8+len(DB)))
model_bytes.extend(struct.pack('<II',len(jb),0x4e4f534a));model_bytes.extend(jb)
model_bytes.extend(struct.pack('<II',len(DB),0x004e4942));model_bytes.extend(DB)
assert struct.unpack_from('<I',model_bytes,8)[0]==len(model_bytes)
model=(ROOT/(NEW+'.glb'));model.write_bytes(model_bytes)

html=F_HTML.read_text()
html=re.sub(r'<title>.*?</title>','<title>Laura G9 3ft - Flat Chest + Breathing + Hips</title>',html,count=1,flags=re.S)
html=re.sub(r'<h1>.*?</h1>','<h1>LAURA G9 3 FT - FLAT CHEST - HIPS - BREATHING</h1>',html,count=1,flags=re.S)
pat=r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)'
m=re.search(pat,html,flags=re.S);assert m
b64=base64.b64encode(model_bytes).decode()
b64='\n'.join(b64[i:i+160] for i in range(0,len(b64),160))
html=html[:m.start(2)]+b64+html[m.end(2):]
# New panel removes the known defective localized breast slider; users can still
# adjust hips and breathing. Model defaults match screenshot values.
panel='''<style id="laura-flat-v4-css">
#lauraBodyControls{position:fixed;right:8px;bottom:8px;z-index:99999;width:min(300px,92vw);max-height:55vh;overflow:auto;box-sizing:border-box;background:rgba(11,25,39,.97);color:#e1f0fa;border:1px solid #47728e;border-radius:12px;padding:9px 11px;font:13px system-ui,sans-serif;box-shadow:0 6px 24px #0009}
#lauraBodyControls summary{cursor:pointer;font-weight:750;touch-action:manipulation}
#lauraBodyControls label{display:flex;align-items:center;justify-content:space-between;margin-top:7px;font-size:12px}
#lauraBodyControls input[type=range]{display:block;width:100%;accent-color:#7bc6f3;min-height:26px;touch-action:pan-x}
#lauraBodyControls button{background:#244863;border:1px solid #5984a1;color:white;border-radius:7px;padding:6px 10px;margin-top:6px;cursor:pointer}
#lauraBodyControls small{display:block;font-size:10px;opacity:.83}
#lauraBodyControls input[type=checkbox]{width:17px;height:17px;accent-color:#7bc6f3}
</style>
<details id="lauraBodyControls" open>
<summary>Flat chest • Hips • Breathing</summary>
<small>Laura's chest is flat by default. The old breast slider was removed because it pinched the inner edges.</small>
<label for="lauraHipSlider">Hip width <output id="lauraHipVal">-86%</output></label>
<input type="range" id="lauraHipSlider" min="-100" max="100" value="-86" step="1" aria-label="Hip width">
<label for="lauraBreatheToggle"><input type="checkbox" id="lauraBreatheToggle" checked> Simulated breathing</label>
<label for="lauraBreatheStrength">Breathing intensity <output id="lauraBreatheVal">6%</output></label>
<input type="range" id="lauraBreatheStrength" min="0" max="100" value="6" step="1" aria-label="Breathing intensity">
<button type="button" id="lauraBodyReset">Reset to your screenshot settings</button>
<button type="button" id="lauraSaveMorphSettings">Save my settings</button>
<small>New flat-chest 3D surface; original Laura face, native 138-bone rig and 36-inch height remain intact. Needs visual review.</small>
</details>
<script id="laura-flat-v4-js">
(function(){
"use strict";
const hips=document.getElementById('lauraHipSlider'),breath=document.getElementById('lauraBreatheToggle'),intensity=document.getElementById('lauraBreatheStrength');
const clockStart=performance.now();let meshes=[];
function update(){
 document.getElementById('lauraHipVal').textContent=hips.value+'%';
 document.getElementById('lauraBreatheVal').textContent=intensity.value+'%';
 for(const mesh of meshes){
   mesh.morphTargetInfluences[4]=Number(hips.value)/100;
   mesh.morphTargetInfluences[5]=0;
   mesh.morphTargetInfluences[6]=1;
 }
}
function animate(now){
 if(meshes.length){
   const cycle=(1-Math.cos((now-clockStart)/4200*2*Math.PI))/2;
   const w=breath.checked?.20*Number(intensity.value)/100*cycle:0;
   for(const mesh of meshes)mesh.morphTargetInfluences[3]=w;
 }
 requestAnimationFrame(animate);
}
function init(){
 const scene=window.__YAN_V6_SCENE;
 if(!scene){requestAnimationFrame(init);return;}
 scene.traverse(node=>{if(node.isMesh&&node.morphTargetInfluences&&node.morphTargetInfluences.length>=7)meshes.push(node);});
 if(!meshes.length){document.querySelector('#lauraBodyControls summary').textContent='Flat chest model not initialized';return;}
 hips.addEventListener('input',update);intensity.addEventListener('input',update);
 document.getElementById('lauraBodyReset').onclick=()=>{hips.value=-86;intensity.value=6;breath.checked=true;update();};
 document.getElementById('lauraSaveMorphSettings').onclick=()=>{
 const data=JSON.stringify({character:'Laura_G9_3FT_V4',face:'Laura',height_m:.9144,flatChest:true,hip:Number(hips.value)/100,breathing:breath.checked,breathingIntensity:Number(intensity.value)/100},null,2);
 const url=URL.createObjectURL(new Blob([data],{type:'application/json'}));
 const a=document.createElement('a');a.href=url;a.download='Laura_3FT_FLAT_CHEST_Hips_Breathing.json';document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),2000);
 };
 update();document.body.dataset.lauraFlatChestV4='ready';
 requestAnimationFrame(animate);
}
init();
})();
</script>'''
html,count=re.subn(r'<style id="laura-v3-body-css">.*?</script>',lambda _:panel,html,count=1,flags=re.S)
assert count==1,'V3 UI not found'
viewer=(ROOT/(NEW+'_ChromeViewer.html'));viewer.write_text(html)
check=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html,flags=re.S)
assert check and base64.b64decode(''.join(check.group(1).split()))==model_bytes
assert 'lauraBreastSlider' not in html,'Defective breast slider is still present'
assert all(s in html for s in ('morphTargetInfluences[6]','morphTargetInfluences[4]','lauraBreatheToggle','value="-86"','value="6"'))
report={
 'built':'Laura G9 V4 user requested flat chest actual mesh','ownerScreenFeedback':'V3 slider deforms inner breast edge instead of whole breast',
 'nativeRigJoints':len(J['skins'][0]['joints']),'height_m':.9144,'morphTargetCount':len(parts[0]['targets']),
 'newFlatChestMorphDefaultWeight':1.,'oldLocalizedBreastMorphDefaultWeight':0.,
 'flatChestAffectedVerticesOver1mm':affected,'maxOriginalBreastSurfaceReduction_m':biggest,
 'bothBreastsP85FrontReduction_m':both,'sourceSternumLateralProfiles':{'centerYMid':float(centre[len(yl)//2]),'sideRightYMid':float(sideR[len(yl)//2]),'sideLeftYMid':float(sideL[len(yl)//2])},
 'previousDefaultHip':-.25,'screenshotHip':-.86,'screenshotBreathingIntensity':.06,
 'originalV3GLBSHA256':V3_GLB_SHA,
 'newGLBSHA256':hashlib.sha256(model_bytes).hexdigest(),'newViewerSHA256':hashlib.sha256(html.encode()).hexdigest(),
 'userVisualAcceptancePending':True,
 'notes':'Breast projection removed by measured sternum-to-outer-rib envelope, not merely scaling inner edge. Original native DAZ skin, Laura source morph and topology retained. Blonde hair/eyes/lips pending.'
}
(ROOT/(NEW+'_QA.json')).write_text(json.dumps(report,indent=2))
print('LAURA_FLAT_CHEST_V4_BUILT_VERIFIED',json.dumps(report),flush=True)
