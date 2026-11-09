#!/usr/bin/env python3
"""Versioned Zin G8F joint test viewer; never modifies the original rig or archive."""
import base64, hashlib, json, struct
from pathlib import Path

ROOT = Path("Character-Vault/Zin")
SOURCE = ROOT / "Zin_G8F_Rigged_Model.glb"
OUT = ROOT / "Zin_Elbow_Knee_Test_V1.html"
QA = ROOT / "ZIN_ELBOW_KNEE_TEST_V1_QA.json"
EXPECTED = "6f7f43b937bff8eb6a3824cffd850319a4288411ba1e1beffe7d9eaf657115be"
data = SOURCE.read_bytes()
assert len(data) == 7428060
assert hashlib.sha256(data).hexdigest() == EXPECTED, "Original Zin GLB altered or wrong"
assert data[:4] == b"glTF" and struct.unpack_from("<I", data, 8)[0] == len(data)
jsize, jtype = struct.unpack_from("<I4s", data, 12)
assert jtype == b"JSON"
gltf = json.loads(data[20:20 + jsize])
names = [n.get("name", "") for n in gltf.get("nodes", [])]
bone_names = [n for n in names if any(x in n.lower() for x in ("shin", "forearm", "elbow", "calf"))]
assert len(gltf.get("skins", [])) >= 1, "No real skinned skeleton in source"
assert len(bone_names) >= 4, "Missing native limb bones in actual Zin GLB"

html = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
<title>Zin · Genesis 8 Elbow & Knee Bend Test</title>
<style>
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#111a1d;color:#f0f4f5;font:14px system-ui,Arial}
#stage{position:absolute;inset:0;touch-action:none}
#top{position:absolute;top:0;left:0;right:0;padding:12px 12px 8px;display:flex;gap:8px;align-items:center;justify-content:space-between;background:linear-gradient(#0a1216e8,transparent);pointer-events:none}
#top strong{font-size:18px}#top small{color:#c1d0d3;display:block;font-size:11px}
#status{padding:5px 9px;background:#0e2930;border:1px solid #45809688;border-radius:20px;font-size:11px;max-width:48%;text-align:right}
#panel{position:absolute;bottom:0;right:0;left:0;padding:0 12px max(12px,env(safe-area-inset-bottom));background:#0d171cf0;border-top:1px solid #48616c;max-height:52vh;overflow:auto;border-radius:16px 16px 0 0;box-shadow:0 -5px 26px #0006}
#bar{display:flex;gap:7px;align-items:center;position:sticky;top:0;padding:12px 0 8px;background:#0d171c;z-index:2}
button,select{color:#eef6f8;background:#17313b;border:1px solid #567380;border-radius:8px;padding:8px 10px;min-height:36px;font-size:13px}
button:active{background:#285d6b}
#bar button{flex:1}#bar .shrink{flex:0 0 auto}
#content{display:block}#panel.closed #content{display:none}#panel.closed{padding-bottom:0}
.note{font-size:11px;color:#acbfc4;margin:2px 0 10px}
.axes{display:flex;gap:8px;margin:8px 0 12px;align-items:center;flex-wrap:wrap}
.axes label{display:flex;align-items:center;gap:5px;font-size:12px}
.axes select{min-width:70px}
.sliderrow{display:grid;grid-template-columns:94px minmax(70px,1fr) 43px;align-items:center;gap:8px;margin:10px 0}
.sliderrow span{font-size:12px}
.sliderrow output{text-align:right;font-variant-numeric:tabular-nums;color:#c3e2e4}
input[type=range]{width:100%;accent-color:#71d1dc;min-height:25px}
.actions{display:flex;gap:7px;flex-wrap:wrap;padding:9px 0 12px}
#bones{font-size:11px;color:#a5bec3;max-height:70px;overflow:auto}
#fail{position:absolute;left:5%;top:25%;width:90%;padding:15px;background:#4b1717;border-radius:8px;display:none}
@media (min-width:850px){#panel{left:auto;right:14px;bottom:14px;width:360px;border:1px solid #48616c;border-radius:16px;max-height:84vh}}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.1/examples/jsm/"}}</script>
</head><body>
<div id="stage"></div>
<div id="top"><div><strong>ZIN · G8F</strong><small>Actual preserved model · elbow & knee rig test · V1</small></div><div id="status">Loading original rig…</div></div>
<div id="fail"></div>
<div id="panel">
<div id="bar"><button id="collapse" class="shrink">Hide controls ▾</button><button id="front">Front</button><button id="side">Side</button><button id="back">Back</button></div>
<div id="content">
<div class="note">Drag model to rotate · pinch to zoom. Joint sliders are independent. Original Zin model stays unchanged.</div>
<div class="axes">
<label>Elbow axis <select id="elbowAxis"><option value="x">X</option><option value="y">Y</option><option value="z">Z</option></select></label>
<label>Knee axis <select id="kneeAxis"><option value="x">X</option><option value="y">Y</option><option value="z">Z</option></select></label>
</div>
<div id="sliders">
<div class="sliderrow"><span>Left elbow</span><input id="le" type="range" min="-145" max="145" step="1" value="0"><output id="leVal">0°</output></div>
<div class="sliderrow"><span>Right elbow</span><input id="re" type="range" min="-145" max="145" step="1" value="0"><output id="reVal">0°</output></div>
<div class="sliderrow"><span>Left knee</span><input id="lk" type="range" min="-145" max="145" step="1" value="0"><output id="lkVal">0°</output></div>
<div class="sliderrow"><span>Right knee</span><input id="rk" type="range" min="-145" max="145" step="1" value="0"><output id="rkVal">0°</output></div>
</div>
<div class="axes"><label><input id="markers" type="checkbox"> Show skeleton</label>
<label><input id="reverseRight" type="checkbox"> Mirror right-joint angle</label></div>
<div class="actions"><button id="elbow90">Elbows 90°</button><button id="knee70">Knees 70°</button><button id="auto">Auto bend ▶</button><button id="reset">Reset pose</button></div>
<div id="bones">Searching original Genesis 8 joints…</div>
</div></div>
<script id="glbData" type="text/plain">__GLB_BASE64__</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const $=id=>document.getElementById(id), status=$('status');
const scene=new THREE.Scene();scene.background=new THREE.Color('#18262a');
const camera=new THREE.PerspectiveCamera(37,innerWidth/innerHeight,0.01,80);
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.75));
renderer.setSize(innerWidth,innerHeight);
renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.35;
$('stage').appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xf2f6ff,0x29333b,2.0));
const key=new THREE.DirectionalLight(0xffffff,2.2);key.position.set(3,5,6);scene.add(key);
const rim=new THREE.DirectionalLight(0xb1d4ee,1.1);rim.position.set(-3,3,-5);scene.add(rim);
const ground=new THREE.Mesh(new THREE.CircleGeometry(3,64),new THREE.MeshStandardMaterial({color:0x28363a,roughness:1}));
ground.rotation.x=-Math.PI/2;ground.position.y=-0.008;scene.add(ground);
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.target.set(0,.95,0);
camera.position.set(0,1,3.7);controls.update();
let root=null, skelHelper=null, auto=false, t0=0;
const boneByID={};const baseQuat={};const inputIDs=['le','re','lk','rk'];
const findBone=(bones,side,part)=>{
  const exact=part==='elbow' ? (side==='l'?'lForearmBend':'rForearmBend') : (side==='l'?'lShin':'rShin');
  return bones.find(b=>b.name===exact) || bones.find(b=>b.name.toLowerCase()===exact.toLowerCase()) ||
    bones.find(b=>{let n=b.name.toLowerCase().replace(/[^a-z0-9]/g,'');return (n.startsWith(side)||n.includes(side==='l'?'left':'right')) && (part==='elbow'? /forearmbend|lowerarm|elbow/.test(n) : /shin|calf|lowerleg/.test(n));});
};
const axes={x:new THREE.Vector3(1,0,0),y:new THREE.Vector3(0,1,0),z:new THREE.Vector3(0,0,1)};
function pose(){
 if(!root)return;
 for(const id of inputIDs){
  let b=boneByID[id];if(!b)continue;
  let a=Number($(id).value);
  let axis=$(id[1]==='e'?'elbowAxis':'kneeAxis').value;
  if($('reverseRight').checked && id[0]==='r')a=-a;
  b.quaternion.copy(baseQuat[id]).multiply(new THREE.Quaternion().setFromAxisAngle(axes[axis],THREE.MathUtils.degToRad(a)));
  $(id+'Val').textContent=$(id).value+'°';
 }
 root.updateMatrixWorld(true);
 if(skelHelper)skelHelper.visible=$('markers').checked;
}
function setAngles(obj){for(const [id,deg] of Object.entries(obj))$(id).value=deg;pose();}
for(const id of inputIDs)$(id).addEventListener('input',()=>{auto=false;$('auto').textContent='Auto bend ▶';pose()});
for(const id of ['elbowAxis','kneeAxis','markers','reverseRight'])$(id).addEventListener('change',pose);
$('elbow90').onclick=()=>{auto=false;setAngles({le:90,re:90})};
$('knee70').onclick=()=>{auto=false;setAngles({lk:70,rk:70})};
$('reset').onclick=()=>{auto=false;$('auto').textContent='Auto bend ▶';setAngles({le:0,re:0,lk:0,rk:0})};
$('auto').onclick=()=>{auto=!auto;t0=performance.now();$('auto').textContent=auto?'Stop auto ■':'Auto bend ▶'};
$('collapse').onclick=()=>{let closed=$('panel').classList.toggle('closed');$('collapse').textContent=closed?'Show controls ▴':'Hide controls ▾'};
function view(which){const d=3.65;camera.position.set(which==='side'?d:0,1,which==='front'?d:which==='back'?-d:0);controls.target.set(0,.95,0);controls.update();}
$('front').onclick=()=>view('front');$('side').onclick=()=>view('side');$('back').onclick=()=>view('back');
function fit(){
 const w=innerWidth,h=innerHeight;camera.aspect=w/h;camera.fov=w<700?46:37;camera.updateProjectionMatrix();renderer.setSize(w,h);
}
addEventListener('resize',fit);fit();
function animate(now){
 requestAnimationFrame(animate);
 if(auto&&root){
  const a=(now-t0)*.0018;
  setAngles({le:Math.round(20+70*(.5+.5*Math.sin(a))),
    re:Math.round(20+70*(.5+.5*Math.sin(a+1.3))),
    lk:Math.round(5+75*(.5+.5*Math.sin(a+2.2))),
    rk:Math.round(5+75*(.5+.5*Math.sin(a+3.2)))});
 }
 controls.update();renderer.render(scene,camera);
}requestAnimationFrame(animate);
try{
 const textData=$('glbData').textContent.trim(),bin=Uint8Array.from(atob(textData),c=>c.charCodeAt(0));
 $('glbData').textContent='';
 new GLTFLoader().parse(bin.buffer,'',gltf=>{
  root=gltf.scene;const bbox=new THREE.Box3().setFromObject(root);const size=bbox.getSize(new THREE.Vector3());
  if(size.y<=0)throw Error('Zero height mesh');
  const center=bbox.getCenter(new THREE.Vector3());const s=1.78/size.y;root.scale.multiplyScalar(s);
  root.position.set(-center.x*s,-bbox.min.y*s,-center.z*s);scene.add(root);root.updateMatrixWorld(true);
  const bones=[];root.traverse(o=>{if(o.isBone)bones.push(o)});
  for(const [id,side,part] of [['le','l','elbow'],['re','r','elbow'],['lk','l','knee'],['rk','r','knee']]){
   const bone=findBone(bones,side,part);
   if(bone){boneByID[id]=bone;baseQuat[id]=bone.quaternion.clone()}
  }
  const report=inputIDs.map(id=>id+': '+(boneByID[id]?.name||'MISSING')).join(' · ');
  $('bones').textContent='Original bone mapping: '+report+' · '+bones.length+' bones found. Select X/Y/Z joint axes to inspect actual deformation.';
  if(Object.keys(boneByID).length!==4){status.textContent='Some joints not found';status.style.background='#642e26'}
  else status.textContent='170-joint Zin rig loaded · ready';
  skelHelper=new THREE.SkeletonHelper(root);skelHelper.visible=false;skelHelper.material.color.set(0x45e6fb);scene.add(skelHelper);
  pose();
 },err=>{throw err});
}catch(e){$('fail').style.display='block';$('fail').textContent='Viewer could not load: '+e.message;status.textContent='Load error';console.error(e)}
</script></body></html>'''
html = html.replace("__GLB_BASE64__", base64.b64encode(data).decode("ascii"))
OUT.write_text(html, encoding="utf-8")
report = {"model":str(SOURCE),"model_bytes":len(data),"model_sha256":EXPECTED,
 "source_unchanged":True,"derived_viewer":str(OUT),
 "viewer_bytes":OUT.stat().st_size,"viewer_sha256":hashlib.sha256(OUT.read_bytes()).hexdigest(),
 "skin_count":len(gltf["skins"]),"node_count":len(names),
 "native_joint_candidates":bone_names,"user_qa":"PENDING - Android Chrome visual bend axis and skin deformation"}
QA.write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
