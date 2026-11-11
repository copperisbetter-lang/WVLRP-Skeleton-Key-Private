#!/usr/bin/env python3
"""REAL, reversible, independent breast and hip vertex morph controls on authentic G9 Laura.
Reads checksum-verified previous private Laura GLB+viewer; preserves native rig,
original face morphs, skinning, geometry and textures, and 3-foot body height.
This is a 3D shape-control *preview*, not an owner-approved finished appearance.
"""
from pathlib import Path
import os,json,struct,hashlib,re,base64,numpy as np
ROOT=Path('/mnt/data')
BASE='Laura_Genesis9_3FT_FACE_FOUNDATION'
DEST='Laura_Genesis9_3FT_BREAST_HIP_CONTROLS_V2'
original=ROOT/(BASE+'.glb')
hsrc=ROOT/(BASE+'_ChromeViewer.html')
assert hashlib.sha256(original.read_bytes()).hexdigest()=='23c5a56dbf88d125acfb35a31501f700d828c8dad7beed6c1b991232ca67289c'
assert hashlib.sha256(hsrc.read_bytes()).hexdigest()=='d2311aebd5c816eea8bfb8aeb5a3089f6602aa705b78e0e3623906f7ddc794e1'
raw=original.read_bytes()
chunks=[];pos=12
while pos<len(raw):
 n,t=struct.unpack_from('<II',raw,pos);pos+=8
 chunks.append((t,raw[pos:pos+n]));pos+=n
assert pos==len(raw) and len(chunks)==2
assert chunks[0][0]==0x4e4f534a and chunks[1][0]==0x004e4942
J=json.loads(chunks[0][1]);DATA=bytearray(chunks[1][1])
assert len(J['skins'][0]['joints'])==138
body=J['meshes'][0];prims=body['primitives']
assert len(prims)>1 and all(len(p['targets'])==3 for p in prims)
assert list(body['weights'])==[1,0,0]
base_attr=prims[0]['attributes']
assert all(p['attributes']['POSITION']==base_attr['POSITION'] for p in prims)

def accessor(i):
 a=J['accessors'][i];v=J['bufferViews'][a['bufferView']]
 off=v.get('byteOffset',0)+a.get('byteOffset',0)
 dt={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[a['componentType']]
 dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.frombuffer(DATA,dtype=dt,offset=off,count=a['count']*dim).reshape((-1,dim)).copy()

base=accessor(base_attr['POSITION'])
laura=accessor(prims[0]['targets'][0]['POSITION'])
normbase=accessor(base_attr['NORMAL'])
assert base.shape==laura.shape==normbase.shape and base.shape[0]>=25000
true=base+laura
min_y=float(true[:,1].min());height=float(np.ptp(true[:,1]))
assert 1.6<height<2.1
x=true[:,0];y=true[:,1];z=true[:,2]
fy=(y-min_y)/height

def bell(t,center,std):return np.exp(-.5*((t-center)/std)**2)
# Authentic source front = +Z (G9 face original export positive Z), derived
# from original Genesis9 source facial morph build_yan_g9_v8 (z>5.5cm).
# Chest: two separate smooth lobes over the anterior upper ribcage, no back bulge.
ant=np.clip((z-.022)/.075,0.,1.)
ant=ant*ant*(3-2*ant)
lobes=bell(np.abs(x),.087,.061)*bell(fy,.727,.052)*ant
bust=np.zeros_like(true,dtype=np.float32)
bust[:,2]=(.038*lobes).astype(np.float32)
bust[:,0]=(np.sign(x)*.006*lobes).astype(np.float32)
# Hips: horizontal lateral projection centered just below waist, no torso or
# leg/foot resizing. Fade at midline to avoid opening a seam.
hipmask=bell(fy,.50,.087)*np.clip((np.abs(x)-.017)/.14,0,1)
hip=np.zeros_like(true,dtype=np.float32)
hip[:,0]=(np.sign(x)*.037*hipmask).astype(np.float32)
hip[:,2]=(np.sign(z)*.004*hipmask).astype(np.float32)
assert int((np.linalg.norm(bust,axis=1)>.0005).sum())>100, 'Chest mask too sparse'
assert int((np.linalg.norm(hip,axis=1)>.0005).sum())>150, 'Hip mask too sparse'
assert float(np.max(np.abs(bust[:,1])))==0 and float(np.max(np.abs(hip[:,1])))==0
assert np.isfinite(bust).all() and np.isfinite(hip).all()
tris=np.concatenate([accessor(p['indices']).reshape(-1,3) for p in prims],axis=0).astype(np.int32)
assert tris.max()<len(base) and tris.min()>=0
def calc_norm(verts):
 tri=verts[tris]
 cr=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 normals=np.zeros_like(verts,dtype=np.float32)
 for k in range(3):np.add.at(normals,tris[:,k],cr)
 length=np.linalg.norm(normals,axis=1);length[length<1e-9]=1
 return (normals/length[:,None]).astype(np.float32)
# Tangent lighting adjustment: difference relative to native base normal, compatible
# with existing Laura head-normal target.
bust_n=calc_norm(base+bust)-normbase
hip_n=calc_norm(base+hip)-normbase
def view(b,target=34962):
 while len(DATA)%4:DATA.append(0)
 offset=len(DATA);DATA.extend(b)
 J['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(b),'target':target})
 while len(DATA)%4:DATA.append(0)
 return len(J['bufferViews'])-1
def acc(arr):
 a=np.ascontiguousarray(arr,dtype=np.float32)
 J['accessors'].append({'bufferView':view(a.tobytes()),'byteOffset':0,'componentType':5126,'count':len(a),'type':'VEC3','min':a.min(axis=0).tolist(),'max':a.max(axis=0).tolist()})
 return len(J['accessors'])-1
targets=[{'POSITION':acc(bust),'NORMAL':acc(bust_n)},{'POSITION':acc(hip),'NORMAL':acc(hip_n)}]
for p in prims:p['targets'].extend(targets)
# Small chest and slim hips are the owner's starting request. Negative controls
# narrow these regions; positive controls make them fuller. Keep face Laura.
body['weights']=[1.,0.,0.,-.25,-.25]
for node in J['nodes']:
 if node.get('mesh')==0:
  node['weights']=[1.,0.,0.,-.25,-.25]
body['extras'].update({'newG9BodyMorphControls':['BreastSize','HipWidth'],'breastControlShape':'two positive-Z front chest lobes with smooth anatomical falloff','hipControlShape':'lateral outer hip/upper pelvis width with smooth falloff','breastControlDefault':-.25,'hipControlDefault':-.25,'range':[-1.,1.]})
J['asset']['generator']='Private G9 Laura 3ft source-backed GLB with real breast/hip morph targets'
J['asset'].setdefault('extras',{})['laura3ftBreastHipV2']={
 'realPositionAndNormalMorphs':True,'nativeG9SkinJoints':138,
 'faceMorphsPreserved':['Laura','Kat','Amala'],'bodyControls':['BreastSize','HipWidth'],
 'heightConstant':True,'measurement':'3 ft / 0.9144 m from V1 parent node',
 'chestAffectedVertices':int((np.linalg.norm(bust,axis=1)>.0005).sum()),
 'hipAffectedVertices':int((np.linalg.norm(hip,axis=1)>.0005).sum()),
 'maxBreastDisplacement_m':float(np.max(np.linalg.norm(bust,axis=1))),
 'maxHipDisplacement_m':float(np.max(np.linalg.norm(hip,axis=1))),
 'userApproved':False,'hairReady':False,'eyesReady':False
}
J['buffers'][0]['byteLength']=len(DATA)
jb=json.dumps(J,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
out=bytearray(struct.pack('<4sII',b'glTF',2,12+8+len(jb)+8+len(DATA)))
out.extend(struct.pack('<II',len(jb),0x4e4f534a));out.extend(jb)
out.extend(struct.pack('<II',len(DATA),0x004e4942));out.extend(DATA)
assert len(out)==struct.unpack_from('<I',out,8)[0]
model=ROOT/(DEST+'.glb');model.write_bytes(out)

# New viewer embeds the exact revised real GLB, modifies native THREE.js morphTargetInfluences.
# Existing Laura/Kat/Amala controller changes only channels 0..2 and never resets body.
html=hsrc.read_text()
html=re.sub(r'<title>.*?</title>','<title>Laura 3ft - Breast and Hip Controls</title>',html,count=1,flags=re.S)
html=re.sub(r'<h1>.*?</h1>','<h1>LAURA G9 3FT • BREAST + HIP SHAPE CONTROLS</h1>',html,count=1,flags=re.S)
native=re.search(r'(<script id="glbData" type="application/octet-stream">\s*)([A-Za-z0-9+/=\r\n]+?)(\s*</script>)',html,flags=re.S)
assert native
packed=base64.b64encode(out).decode('ascii')
packed='\n'.join(packed[i:i+160] for i in range(0,len(packed),160))
html=html[:native.start(2)]+packed+html[native.end(2):]
assert '</body></html>' in html
panel="""<style id="laura-body-morph-styles">
#lauraBodyControls{position:fixed;right:8px;bottom:8px;z-index:99999;width:min(305px,94vw);max-height:49vh;overflow:auto;box-sizing:border-box;background:rgba(11,25,39,.97);color:#e1f0fa;border:1px solid #47728e;border-radius:12px;padding:8px 11px;font:13px system-ui,sans-serif;box-shadow:0 6px 24px #0009}
#lauraBodyControls summary{cursor:pointer;font-weight:750;touch-action:manipulation}
#lauraBodyControls label{display:flex;align-items:center;justify-content:space-between;margin-top:8px;font-size:12px}
#lauraBodyControls input[type=range]{display:block;width:100%;accent-color:#7bc6f3;min-height:25px;touch-action:pan-x}
#lauraBodyControls button{background:#244863;border:1px solid #5984a1;color:white;border-radius:7px;padding:5px 11px;margin-top:5px;cursor:pointer}
#lauraBodyControls small{display:block;font-size:10px;opacity:.8}
</style>
<details id="lauraBodyControls" open>
 <summary>Adjust Breast &amp; Hip Shape</summary>
 <label for="lauraBreastSlider">Breast size <output id="lauraBreastVal">-25%</output></label>
 <input type="range" id="lauraBreastSlider" min="-100" max="100" value="-25" step="1" aria-label="Breast size morph">
 <label for="lauraHipSlider">Hip width <output id="lauraHipVal">-25%</output></label>
 <input type="range" id="lauraHipSlider" min="-100" max="100" value="-25" step="1" aria-label="Hip width morph">
 <button type="button" id="lauraBodyReset">Small / narrow default</button>
 <button type="button" id="lauraSaveMorphSettings">Save settings JSON</button>
 <small>Real G9 vertex morphs. Laura face &amp; 3ft height stay unchanged. Changes are preview only until saved into the master character.</small>
</details>
<script id="laura-body-morph-js">
(function(){
"use strict";
const chest=document.getElementById('lauraBreastSlider');
const hip=document.getElementById('lauraHipSlider');
const outChest=document.getElementById('lauraBreastVal');
const outHip=document.getElementById('lauraHipVal');
let meshList=[];
function setBody(){
 const a=Number(chest.value)/100,b=Number(hip.value)/100;
 outChest.textContent=chest.value+'%';outHip.textContent=hip.value+'%';
 for(const m of meshList){
   m.morphTargetInfluences[3]=a;
   m.morphTargetInfluences[4]=b;
 }
}
function init(){
 const scene=window.__YAN_V6_SCENE;
 if(!scene){requestAnimationFrame(init);return;}
 scene.traverse(o=>{
   if(o.isMesh&&o.morphTargetInfluences&&o.morphTargetInfluences.length>=5)meshList.push(o);
 });
 if(!meshList.length){
  const box=document.getElementById('lauraBodyControls');
  box.open=true;box.querySelector('summary').textContent='Body controls unavailable: mesh not loaded';
  return;
 }
 chest.addEventListener('input',setBody);
 hip.addEventListener('input',setBody);
 document.getElementById('lauraBodyReset').onclick=()=>{
  chest.value='-25';hip.value='-25';setBody();
 };
 document.getElementById('lauraSaveMorphSettings').onclick=()=>{
  const data=JSON.stringify({character:'Laura_G9_3FT',face:'Laura',height_m:0.9144,breast:Number(chest.value)/100,hip:Number(hip.value)/100},null,2);
  const url=URL.createObjectURL(new Blob([data],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download='Laura_3FT_Breast_Hip_Settings.json';document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),2000);
 };
 setBody();
 document.body.dataset.lauraBreastHipControls='active';
}
init();
})();
</script>"""
html=html.replace('</body></html>',panel+'</body></html>')
assert all(t in html for t in ('lauraBreastSlider','lauraHipSlider','morphTargetInfluences[3]','morphTargetInfluences[4]'))
viewer=ROOT/(DEST+'_ChromeViewer.html');viewer.write_text(html)
match=re.search(r'<script id="glbData" type="application/octet-stream">\s*([A-Za-z0-9+/=\r\n]+)\s*</script>',html)
assert match and base64.b64decode(''.join(match.group(1).split()))==out
metrics={
 'source':'Existing owner private real Genesis9 Laura three-foot face foundation; 138 bones preserved',
 'height_m':0.9144,'face':'Laura','controls':[{'name':'BreastSize','morphIndex':3,'initial':-.25,'range':[-1,1],'affected_vertices':int((np.linalg.norm(bust,axis=1)>.0005).sum())},{'name':'HipWidth','morphIndex':4,'initial':-.25,'range':[-1,1],'affected_vertices':int((np.linalg.norm(hip,axis=1)>.0005).sum())}],
 'glb_has_5_actual_morph_targets':all(len(p['targets'])==5 for p in prims),
 'unmodified_original_glb_sha256':hashlib.sha256(raw).hexdigest(),
 'output_glb_sha256':hashlib.sha256(out).hexdigest(),
 'output_viewer_sha256':hashlib.sha256(html.encode()).hexdigest(),
 'owner_visual_approval':False,'hair_fitted':False,'iris_finalized':False,
 'note':'Not true Daz source-author breast/hip morphs; controlled procedural glTF shape deltas on real authentic G9 mesh; do not pretend they are SY-200 resource.'
}
(ROOT/(DEST+'_QA.json')).write_text(json.dumps(metrics,indent=2))
print('LAURA_BODY_MORPHS_V2_BUILT',json.dumps(metrics))
