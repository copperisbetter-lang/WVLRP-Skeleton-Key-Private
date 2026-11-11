#!/usr/bin/env python3
"""Laura 3ft V3: preserve old chest movement for automatic breathing and create
a much more localized two-breast volume morph, based on measured source G9 vertices.
Original Laura G9, all 138 skin joints, old hip morph, and V1/V2 saved intact.
Visual/owner acceptance still required.
"""
from pathlib import Path
import json,struct,re,base64,hashlib,numpy as np
ROOT=Path('/mnt/data')
PREFIX='Laura_Genesis9_3FT_BREAST_HIP_CONTROLS_V2'
DEST='Laura_Genesis9_3FT_LOCAL_BREAST_BREATHING_HIP_V3'
EXPECTED_GLB='b230649566c6a3e5b332aa9afa22fb9b76875608dfeb5216566c1eab0fc4b11e'
EXPECTED_HTML='73529d9e62f797091c89852f49024df790db04eeaede6bf74dcfa11ef45bfba2'
glbfile=ROOT/(PREFIX+'.glb');htmlfile=ROOT/(PREFIX+'_ChromeViewer.html')
assert hashlib.sha256(glbfile.read_bytes()).hexdigest()==EXPECTED_GLB
assert hashlib.sha256(htmlfile.read_bytes()).hexdigest()==EXPECTED_HTML
raw=glbfile.read_bytes();offset=12;chunks=[]
while offset<len(raw):
 n,k=struct.unpack_from('<II',raw,offset);offset+=8
 chunks.append((k,raw[offset:offset+n]));offset+=n
assert offset==len(raw) and [c[0] for c in chunks]==[0x4e4f534a,0x004e4942]
J=json.loads(chunks[0][1]);DB=bytearray(chunks[1][1])
assert len(J['skins'][0]['joints'])==138
body=J['meshes'][0];parts=body['primitives']
assert all(len(p['targets'])==5 for p in parts)
assert list(body['weights'])==[1,0,0,-.25,-.25]
assert all(p['attributes']['POSITION']==parts[0]['attributes']['POSITION'] for p in parts)
def acc_read(index):
 a=J['accessors'][index];v=J['bufferViews'][a['bufferView']]
 off=v.get('byteOffset',0)+a.get('byteOffset',0)
 dtype={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
 dim={'VEC3':3,'SCALAR':1,'VEC4':4}[a['type']]
 return np.frombuffer(DB,dtype=dtype,count=a['count']*dim,offset=off).reshape(-1,dim).copy()
p=parts[0]
rest=acc_read(p['attributes']['POSITION'])
laura=acc_read(p['targets'][0]['POSITION'])
vertex=rest+laura
normal=acc_read(p['attributes']['NORMAL'])
assert len(rest)>=25000 and len(rest)==len(laura)==len(normal)
x,y,z=vertex.T
ymin,ymax=float(y.min()),float(y.max());ht=ymax-ymin
assert 1.6<ht<2.1
fy=(y-ymin)/ht
# Surface audit run 42935826447: frontal breast lobe sits on source Laura at
# y fraction ~0.72-.75, lateral x ~0.06-0.11m, front z ~0.108-0.125m.
# Distinct lobe masks, strongly exclude sternum, clavicle, shoulders, back:
def smoothstep(a,b,v):
 t=np.clip((v-a)/(b-a),0,1)
 return t*t*(3-2*t)
front=smoothstep(.079,.119,z)
left_right=np.exp(-.5*((np.abs(x)-.080)/.031)**2)
breast_vertical=np.exp(-.5*((fy-.735)/.0235)**2)
mask=(front*left_right*breast_vertical).astype(np.float32)
mask[mask<.003]=0.0
# The target changes primarily only the existing left/right breast volumes.
# Full size can project ~2.8cm after 3-foot global scaling; range -1..+1.
breast=np.zeros_like(vertex,dtype=np.float32)
breast[:,2]=.054*mask
breast[:,0]=np.sign(x)*.006*mask
under=np.clip((.735-fy)/.035,0,1)
breast[:,1]=-.005*under*mask
affected=int((np.linalg.norm(breast,axis=1)>.0005).sum())
strong=int((mask>.25).sum())
centers=((np.abs(x)>.045)&(np.abs(x)<.115)&(fy>.715)&(fy<.755)&(z>.105))
center_max=float(mask[centers].max())
outside=(np.abs(x)>.16)|(fy<.66)|(fy>.81)|(z<.064)
outside_max=float(mask[outside].max())
assert affected>60 and strong>20 and center_max>.45, (affected,strong,center_max)
assert outside_max<.05,('Morph leaks beyond breast zones',outside_max)
tris=np.concatenate([acc_read(q['indices']).reshape(-1,3) for q in parts]).astype(np.int32)
assert int(tris.max())<len(vertex) and int(tris.min())>=0
def normals(v):
 t=v[tris];cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 result=np.zeros_like(v,dtype=np.float32)
 for c in range(3):np.add.at(result,tris[:,c],cross)
 n=np.linalg.norm(result,axis=1);n[n<1e-10]=1
 return result/n[:,None]
delta_n=normals(rest+breast)-normal
def view(data):
 while len(DB)%4:DB.append(0)
 off=len(DB);DB.extend(data)
 J['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(data),'target':34962})
 while len(DB)%4:DB.append(0)
 return len(J['bufferViews'])-1
def add_accessor(a):
 arr=np.ascontiguousarray(a,dtype=np.float32)
 J['accessors'].append({'bufferView':view(arr.tobytes()),'byteOffset':0,'componentType':5126,'count':len(arr),'type':'VEC3','min':arr.min(axis=0).tolist(),'max':arr.max(axis=0).tolist()})
 return len(J['accessors'])-1
morph={'POSITION':add_accessor(breast),'NORMAL':add_accessor(delta_n)}
for q in parts:q['targets'].append(morph)
# index 3 old broad chest target now oscillates gently as breathing (0..~0.13).
# index 4 hip remains. index 5 truly localized two-breast volume.
body['weights']=[1.,0.,0.,0.,-.25,-.25]
for node in J['nodes']:
 if node.get('mesh')==0:node['weights']=list(body['weights'])
body['extras'].update({'newG9BodyMorphControls':['Breathing (old broad chest target)','HipWidth','BreastSizeLocalized'],'breastControlDefault':-.25,'hipControlDefault':-.25,'breathingAmplitudeDefault':.13,'breathingPeriodDefaultSeconds':4.2,'sourceBreastTopographyAudit':'run 42935826447','breastStrongVertexCount':strong,'breastAffectedVertices':affected})
J['asset']['generator']='Laura genuine G9 3ft V3 localized breast shape + animated breathing + hip'
J['asset'].setdefault('extras',{})['laura3ftV3']={
 'originalLAURAHeadAndDAZPhotoSkinPreserved':True,'originalNativeG9Bones':138,
 'morphIndices':{'Laura':0,'Kat':1,'Amala':2,'Breathing':3,'HipWidth':4,'BreastSize':5},
 'breastMorphFromActualMeshMeasuredRegions':True,'affectedBreastVertices':affected,
 'chestBreathAutomatic':True,'breathControlRange':[0,.25],
 'totalHeightMeters':.9144,'visualOwnerApproved':False
}
J['buffers'][0]['byteLength']=len(DB)
jb=json.dumps(J,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4)
output=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(jb)+8+len(DB)))
output.extend(struct.pack('<II',len(jb),0x4e4f534a));output.extend(jb)
output.extend(struct.pack('<II',len(DB),0x004e4942));output.extend(DB)
assert len(output)==struct.unpack_from('<I',output,8)[0]
model=ROOT/(DEST+'.glb');model.write_bytes(output)
html=htmlfile.read_text()
html=re.sub(r'<title>.*?</title>','<title>Laura 3ft - Breast shape, Breathing and Hips</title>',html,count=1,flags=re.S)
html=re.sub(r'<h1>.*?</h1>','<h1>LAURA G9 3FT • BREAST SIZE · BREATHING · HIP WIDTH</h1>',html,count=1,flags=re.S)
match=re.search(r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)',html,flags=re.S)
assert match
packed=base64.b64encode(output).decode()
packed='\n'.join(packed[i:i+160] for i in range(0,len(packed),160))
html=html[:match.start(2)]+packed+html[match.end(2):]
panel='''<style id="laura-v3-body-css">
#lauraBodyControls{position:fixed;right:8px;bottom:8px;z-index:99999;width:min(310px,94vw);max-height:65vh;overflow:auto;box-sizing:border-box;background:rgba(11,25,39,.97);color:#e1f0fa;border:1px solid #47728e;border-radius:12px;padding:9px 11px;font:13px system-ui,sans-serif;box-shadow:0 6px 24px #0009}
#lauraBodyControls summary{cursor:pointer;font-weight:750;touch-action:manipulation}
#lauraBodyControls label{display:flex;align-items:center;justify-content:space-between;margin-top:8px;font-size:12px}
#lauraBodyControls input[type=range]{display:block;width:100%;accent-color:#7bc6f3;min-height:26px;touch-action:pan-x}
#lauraBodyControls button{background:#244863;border:1px solid #5984a1;color:white;border-radius:7px;padding:5px 11px;margin-top:6px;cursor:pointer}
#lauraBodyControls small{display:block;font-size:10px;opacity:.82}
#lauraBodyControls .breath-toggle{display:flex;gap:8px;justify-content:flex-start;align-items:center}
#lauraBodyControls input[type=checkbox]{width:17px;height:17px;accent-color:#7bc6f3}
</style>
<details id="lauraBodyControls" open>
<summary>Breasts • Hips • Breathing</summary>
<label for="lauraBreastSlider">Localized breast size <output id="lauraBreastVal">-25%</output></label>
<input type="range" id="lauraBreastSlider" min="-100" max="100" value="-25" step="1">
<label for="lauraHipSlider">Hip width <output id="lauraHipVal">-25%</output></label>
<input type="range" id="lauraHipSlider" min="-100" max="100" value="-25" step="1">
<label class="breath-toggle" for="lauraBreatheToggle"><input type="checkbox" id="lauraBreatheToggle" checked> Simulated breathing</label>
<label for="lauraBreatheStrength">Breath intensity <output id="lauraBreatheVal">65%</output></label>
<input type="range" id="lauraBreatheStrength" min="0" max="100" value="65" step="1">
<button type="button" id="lauraBodyReset">Reset small &amp; narrow</button>
<button type="button" id="lauraSaveMorphSettings">Save my settings</button>
<small>Breast shape is localized; breathing animates only broad chest gently. Face remains Laura, height remains 3 ft. Inspection model, not approved final.</small>
</details>
<script id="laura-body-v3-js">
(function(){
"use strict";
const c=document.getElementById('lauraBreastSlider'),
 h=document.getElementById('lauraHipSlider'),
 breath=document.getElementById('lauraBreatheToggle'),
 strength=document.getElementById('lauraBreatheStrength');
let meshes=[],started=performance.now();
function values(){
 document.getElementById('lauraBreastVal').textContent=c.value+'%';
 document.getElementById('lauraHipVal').textContent=h.value+'%';
 document.getElementById('lauraBreatheVal').textContent=strength.value+'%';
 for(const m of meshes){m.morphTargetInfluences[5]=Number(c.value)/100;m.morphTargetInfluences[4]=Number(h.value)/100;}
}
function tick(now){
 if(meshes.length){
  let phase=(now-started)/4200*2*Math.PI;
  let breathPulse=(1-Math.cos(phase))/2;
  let weight=breath.checked ? .20*(Number(strength.value)/100)*breathPulse : 0;
  for(const m of meshes)m.morphTargetInfluences[3]=weight;
 }
 requestAnimationFrame(tick);
}
function init(){
 const model=window.__YAN_V6_SCENE;
 if(!model){requestAnimationFrame(init);return;}
 model.traverse(obj=>{if(obj.isMesh&&obj.morphTargetInfluences&&obj.morphTargetInfluences.length>=6)meshes.push(obj);});
 if(!meshes.length){document.querySelector('#lauraBodyControls summary').textContent='Body controls unavailable; check model';return;}
 c.addEventListener('input',values);h.addEventListener('input',values);strength.addEventListener('input',values);
 document.getElementById('lauraBodyReset').onclick=()=>{c.value=-25;h.value=-25;strength.value=65;breath.checked=true;values();};
 document.getElementById('lauraSaveMorphSettings').onclick=()=>{
  const data=JSON.stringify({character:'Laura_G9_3FT_V3',face:'Laura',height_m:0.9144,localizedBreast:Number(c.value)/100,hip:Number(h.value)/100,breathing:breath.checked,breathingIntensity:Number(strength.value)/100},null,2);
  const url=URL.createObjectURL(new Blob([data],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='Laura_3FT_Breasts_Hips_Breathing_V3.json';document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),2000);
 };
 values();document.body.dataset.lauraBodyV3='localized-breast-hips-auto-breath';
 requestAnimationFrame(tick);
}
init();
})();
</script>'''
# Replace the entire old V2 floating control panel, not the source body/skin viewer.
html,n=re.subn(r'<style id="laura-body-morph-styles">.*?</script>',lambda _:panel,html,count=1,flags=re.S)
assert n==1,'Cannot locate previous breast+hip UI'
viewer=ROOT/(DEST+'_ChromeViewer.html');viewer.write_text(html)
verify=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html,flags=re.S)
assert verify and base64.b64decode(''.join(verify.group(1).split()))==output
assert all(t in html for t in ['morphTargetInfluences[3]','morphTargetInfluences[4]','morphTargetInfluences[5]','lauraBreatheToggle'])
metrics={'version':3,'originV2SHA256':EXPECTED_GLB,'faceSelected':'Laura','threeFootHeightMeters':.9144,'nativeG9SkinBones':len(J['skins'][0]['joints']),
 'targetCount':len(parts[0]['targets']),'index3':'gentle automatically animated broad chest breathing',
 'index4':'original independent hip width', 'index5':'new localized left/right breast volume',
 'newBreastAffectedVertices':affected,'newBreastStrongVertices':strong,'maxBreastMaskAtBreastCentres':center_max,
 'leakOutsideBreastZones':outside_max,
 'breathingPeakWeightDefault':.13,'breathingPeriodSecs':4.2,
 'originalImageAndSkinTexturesPreserved':True,'original3FaceMorphsPreserved':True,'bodyMorphedYRangeUnchanged':True,
 'newGLBSHA256':hashlib.sha256(output).hexdigest(),'newViewerSHA256':hashlib.sha256(html.encode()).hexdigest(),
 'ownerVisualQA':False}
(ROOT/(DEST+'_QA.json')).write_text(json.dumps(metrics,indent=2))
print('G9_LAURA_V3_BREAST_ISOLATION_AND_BREATHING_PASS',json.dumps(metrics),flush=True)
