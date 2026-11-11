#!/usr/bin/env python3
"""Build an actual THREE.js Eve/Jennie V2 face 3D comparison viewer.
Single embedded real GLB V2 plus original Eve 4354*3 head positions for
instant before/after without doubling the huge model download.
Never modify canonical Eve. Childlike face is ALWAYS shown clothed.
"""
from pathlib import Path
import hashlib, json, base64
root=Path('Character-Vault/Eve-JennieFace-Experiment/V2')
v2=root/'Eve_Clone_Jennie_FaceMorph_V2.glb'
manifest=json.loads((root/'MORPH_REPORT.json').read_text())
assert hashlib.sha256(v2.read_bytes()).hexdigest()==manifest['v2_model_sha256']
ref=Path('Character-Vault/REFERENCE-IMAGES/Jennie/Jennie_Face_Closeup_Original_20261111.jpg')
assert hashlib.sha256(ref.read_bytes()).hexdigest()==manifest['photo_sha256']
headpos=(root/'EVE_ORIGINAL_HEAD_4354_FLOATS.b64').read_text()
assert len(base64.b64decode(headpos))==4354*3*4
model64=base64.b64encode(v2.read_bytes()).decode('ascii')
image64=base64.b64encode(ref.read_bytes()).decode('ascii')
# Strict body guard: no clothes-removal control for this youthful portrait recreation.
html=r'''<!doctype html><html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>The Wild — Eve Clone Jennie Face V2 Real 3D Comparison</title>
<style>
*{box-sizing:border-box}html,body{width:100%;height:100%;padding:0;margin:0;overflow:hidden;background:#28302e;color:#fff;font:13px system-ui}
canvas{display:block;touch-action:none}
#bar{position:fixed;top:calc(env(safe-area-inset-top) + 5px);left:5px;right:5px;z-index:7;display:flex;flex-direction:column;gap:7px;pointer-events:none}
#bar .head{max-width:370px;background:#102d2acc;border-radius:9px;padding:6px 9px;font-size:12px;line-height:1.3}
#bar .buttonrow{display:flex;flex-wrap:wrap;gap:4px;max-width:420px;pointer-events:auto}
button{border-radius:8px;border:1px solid #9cc4b5;background:#1e4c40ed;color:white;padding:9px 10px;font:bold 12px system-ui;cursor:pointer;touch-action:manipulation}
button.active{background:#d8eacc;color:#193d2f;border-color:#d8eacc}
#ref{position:fixed;right:6px;top:calc(env(safe-area-inset-top) + 5px);width:min(31vw,150px);max-height:35vh;object-fit:contain;z-index:5;border:2px solid #90b9a7;border-radius:9px;box-shadow:0 2px 13px #0009}
#status{position:fixed;left:8px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:8;padding:6px 8px;background:#122c2add;border-radius:7px;max-width:92vw;line-height:1.45;font-size:11px}
#note{position:fixed;right:8px;bottom:calc(10px + env(safe-area-inset-bottom));font-size:11px;text-align:right;color:#f1fbef;background:#142923aa;padding:6px;border-radius:7px;pointer-events:none}
@media(max-width:400px){button{padding:8px 7px;font-size:11px}#bar .buttonrow{max-width:67%}#note{display:none}#ref{max-height:24vh}}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.1/examples/jsm/"}}</script>
</head>
<body>
<div id="bar"><div class="head"><b>EVE CLONE → JENNIE V2 · REAL 3D</b>
<div>Original Eve untouched · Compare the actual face mesh</div></div>
<div class="buttonrow">
<button id="after" class="active">AFTER V2</button>
<button id="before">BEFORE EVE</button>
<button id="head" class="active">HEAD CLOSE-UP</button>
<button id="body">FULL BODY</button>
<button id="side">SIDE VIEW</button>
<button id="hair">HAIR ON/OFF</button>
</div></div>
<img id="ref" alt="Jennie's original face-reference photo" src="data:image/jpeg;base64,__REFERENCE_JPEG_B64__">
<div id="status" role="status">Loading actual 3D GLB, 101-bone original Eve clone…</div>
<div id="note">Drag to turn · Pinch to zoom</div>
<script type="module">
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const model64=__V2_MODEL_B64__;
const headBefore64=__BEFORE_HEAD_B64__;
const status=document.getElementById('status');
const scene=new T.Scene();scene.background=new T.Color(0x444a48);
scene.add(new T.HemisphereLight(0xf8f5ed,0x74797c,2.05));
const key=new T.DirectionalLight(0xffe5cc,2.3);key.position.set(1.8,2.7,3);scene.add(key);
const fill=new T.DirectionalLight(0xb2d5ee,.7);fill.position.set(-2,1,.5);scene.add(fill);
let renderer;
try{renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});}
catch(e){status.textContent='WebGL unavailable: '+String(e);throw e;}
renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.25));renderer.setSize(innerWidth,innerHeight);
renderer.outputColorSpace=T.SRGBColorSpace;
renderer.toneMapping=T.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.15;
document.body.prepend(renderer.domElement);
const camera=new T.PerspectiveCamera(36,innerWidth/innerHeight,.005,80);
const orbit=new OrbitControls(camera,renderer.domElement);
orbit.enableDamping=true;orbit.enablePan=false;orbit.minDistance=.22;orbit.maxDistance=4;
function setCamera(x,y,z,cx=0,cy=.982,cz=0){
 orbit.target.set(cx,cy,cz);camera.position.set(x,y,z);camera.lookAt(orbit.target);orbit.update();
}
setCamera(.05,1.01,.47);
const buttons=['after','before','head','body','side'];
const select=(id,others)=>{document.getElementById(id).classList.add('active');for(const b of others)document.getElementById(b).classList.remove('active')};
document.getElementById('head').onclick=()=>{setCamera(.05,1.01,.47);select('head',['body','side']);};
document.getElementById('body').onclick=()=>{setCamera(.12,.87,1.94,0,.58,0);select('body',['head','side']);};
document.getElementById('side').onclick=()=>{setCamera(.55,1.0,.08);select('side',['head','body']);};
const origBytes=Uint8Array.from(atob(headBefore64),c=>c.charCodeAt(0));
const originalPositions=new Float32Array(origBytes.buffer);
let headMesh=null;
let v2Positions=null;
let mode='after';
let root=null;
function applyMode(newMode){
 if(!headMesh){status.textContent='Still loading the skinned 3D face…';return;}
 const attr=headMesh.geometry.attributes.position;
 const arr=newMode==='before'?originalPositions:v2Positions;
 for(let i=0;i<4354;i++)attr.setXYZ(i,arr[3*i],arr[3*i+1],arr[3*i+2]);
 if(attr.isInterleavedBufferAttribute)attr.data.needsUpdate=true;
 else attr.needsUpdate=true;
 headMesh.geometry.computeVertexNormals();
 headMesh.geometry.computeBoundingBox();headMesh.geometry.computeBoundingSphere();
 mode=newMode;
 select(mode,mode==='before'?['after']:['before']);
 status.textContent=mode==='after'?
  'AFTER · 3,136 real 3D head vertices changed · Jennie photo-guided V2':
  'BEFORE · Original Eve head proportions (same cloned model)';
 window.__eveJennieState={loaded:true,mode,headVertices:4354,reference:'original Jennie photo',model:'Eve clone'};
}
document.getElementById('after').onclick=()=>applyMode('after');
document.getElementById('before').onclick=()=>applyMode('before');
let hairVisible=true;
document.getElementById('hair').onclick=()=>{
 if(!root)return;
 hairVisible=!hairVisible;
 root.traverse(o=>{if(o.isMesh&&/(hair|scalp|bun)/i.test(o.name))o.visible=hairVisible});
};
try{
 const bytes=Uint8Array.from(atob(model64),c=>c.charCodeAt(0));
 new GLTFLoader().parse(bytes.buffer,'',gltf=>{
  root=gltf.scene;scene.add(root);
  const candidates=[];
  root.traverse(obj=>{
    if((obj.isSkinnedMesh||obj.isMesh)&&obj.geometry?.getAttribute('position')?.count===4354)
      candidates.push(obj);
    // No outfit visibility toggle; this model always stays fully clothed.
    if((obj.isSkinnedMesh||obj.isMesh)&&/(topcloth|pants|sandals)/i.test(obj.name))obj.visible=true;
  });
  if(candidates.length!==1){
   status.textContent='3D head mesh inspection needed: found '+candidates.length+' candidates';
   console.error('Head mesh lookup:',candidates.map(x=>x.name));
   return;
  }
  headMesh=candidates[0];
  const attr=headMesh.geometry.getAttribute('position');
  v2Positions=new Float32Array(attr.count*3);
  let maxDifference=0,changed=0;
  for(let i=0;i<4354;i++){
   const x=attr.getX(i),y=attr.getY(i),z=attr.getZ(i);
   v2Positions.set([x,y,z],i*3);
   const delta=Math.hypot(x-originalPositions[3*i],y-originalPositions[3*i+1],z-originalPositions[3*i+2]);
   maxDifference=Math.max(maxDifference,delta);
   if(delta>.00005)changed++;
  }
  if(maxDifference<.008 || changed<1000){
    status.textContent='Morph audit failed: visible 3D change too small';return;
  }
  window.__eveJennieState={loaded:true,mode:'after',headVertices:4354,
     modifiedHeadVertices:changed,maxVertexDeltaMm:Math.round(maxDifference*1000*100)/100};
  status.textContent='AFTER V2 · '+changed+' real head vertices moved, up to '+(maxDifference*1000).toFixed(1)+' mm · Tap BEFORE';
  console.log('EVE_JENNIE_3D_READY',JSON.stringify(window.__eveJennieState));
 },e=>{status.textContent='3D GLB load error: '+String(e);console.error(e)});
}catch(e){status.textContent='Viewer error: '+String(e);console.error(e)}
function draw(){requestAnimationFrame(draw);orbit.update();renderer.render(scene,camera)}draw();
addEventListener('resize',()=>{
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
 renderer.setSize(innerWidth,innerHeight);
});
</script></body></html>'''
html=html.replace('__V2_MODEL_B64__',json.dumps(model64))
html=html.replace('__BEFORE_HEAD_B64__',json.dumps(headpos))
html=html.replace('__REFERENCE_JPEG_B64__',image64)
assert 'clothes' not in html.lower(), 'No clothes removal in youth-ref face viewer'
name='Eve_Jennie_Visible_Face_V2_COMPARE_3D_Viewer.html'
path=root/name
path.write_text(html,encoding='utf-8')
manifest_view={
 'viewer':name,'viewer_size_bytes':path.stat().st_size,
 'viewer_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
 'glb_sha256':hashlib.sha256(v2.read_bytes()).hexdigest(),
 'before_original_position_bytes':len(base64.b64decode(headpos)),
 'original_photo_embedded':True,'default_camera':'head close-up',
 'real_before_after_head_mesh_toggle':True,
 'separate_original_eve_preserved':True,
 'outfit_removal_enabled':False,
 'visual_phone_approval':False,
 'runtime_requires_internet_for_three_js':True,
}
(root/'VIEWER_MANIFEST.json').write_text(json.dumps(manifest_view,indent=2))
print('EVE_JENNIE_V2_COMPARE_VIEWER',json.dumps(manifest_view))
