#!/usr/bin/env python3
"""Create private, separate self-contained Zin elbows-and-knees pose viewer from authenticated rig.
Do not alter archived source, V1/V2 test viewers, or other characters.
"""
from pathlib import Path
import json, base64, hashlib, struct

ROOT=Path("Character-Vault/Zin")
model=ROOT/"Zin_G8F_Rigged_Model.glb"
data=model.read_bytes()
EXPECTED="6f7f43b937bff8eb6a3824cffd850319a4288411ba1e1beffe7d9eaf657115be"
assert hashlib.sha256(data).hexdigest()==EXPECTED and len(data)==7428060
assert data[:4]==b"glTF" and struct.unpack_from("<I",data,8)[0]==len(data)
sz,typ=struct.unpack_from("<I4s",data,12)
glb=json.loads(data[20:20+sz])
bones={n.get("name","") for n in glb["nodes"]}
required=["hip","chest","lThigh","rThigh","lShin","rShin","lFoot","rFoot","lShldr","rShldr",
          "lForeArm","rForeArm","lWrist","rWrist","neck","head"]
missing=[n for n in required if n not in bones]
assert not missing,missing

html=r'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<title>Zin · Elbows and Knees · Ground Pose V3</title>
<style>
*{box-sizing:border-box}html,body{margin:0;height:100%;width:100%;background:#132024;color:#edf4f3;font:14px system-ui,Arial,sans-serif;overflow:hidden}
#stage{position:fixed;inset:0;touch-action:none}
#top{position:absolute;top:0;left:0;right:0;display:flex;align-items:flex-start;justify-content:space-between;pointer-events:none;padding:12px 14px;background:linear-gradient(#09171ccd,transparent)}
#top strong{font-size:18px}#top small{display:block;color:#c3d3d5;font-size:11px;max-width:220px}
#status{padding:7px 9px;border-radius:18px;border:1px solid #49758799;background:#0b2c36bf;text-align:center;font-size:11px;max-width:46%}
#panel{position:absolute;bottom:max(10px,env(safe-area-inset-bottom));left:10px;right:10px;background:#0d1a1fdc;border:1px solid #45616b;border-radius:14px;padding:10px;box-shadow:0 5px 20px #0009;max-height:45vh;overflow:auto}
.row{display:flex;gap:7px;margin:0}
button{flex:1;border:1px solid #5d8a92;background:#1b414c;color:#f2faff;border-radius:9px;padding:11px 7px;min-height:42px;font-size:13px}
button:active{background:#377482}
button.active{background:#367c88;border-color:#9de5e8}
#fine{display:none;border-top:1px solid #486067;margin-top:10px;padding-top:9px}
#fine.open{display:block}
.control{display:grid;grid-template-columns:118px 1fr 42px;gap:7px;align-items:center;margin:9px 0}
.control label{font-size:12px}output{text-align:right;color:#b4e3e4}
input[type=range]{width:100%;accent-color:#77dbe0;min-height:25px}
#msg{padding:7px 2px 2px;font-size:11px;color:#b8ccd0}
#debug{font-size:10px;white-space:pre-wrap;color:#8fb4b8;margin-top:5px}
#fail{display:none;position:absolute;left:4%;top:35%;width:92%;border-radius:10px;padding:15px;background:#5e2525}
@media(min-width:800px){#panel{left:auto;width:420px;right:20px;bottom:20px}}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.1/examples/jsm/"}}</script>
</head>
<body>
<div id="stage"></div>
<div id="top"><div><strong>ZIN · G8F</strong><small>Elbows and knees · actual preserved Genesis 8 model · V3</small></div><div id="status">Loading saved Zin…</div></div>
<div id="fail"></div>
<div id="panel">
<div class="row"><button id="pose" class="active">Elbows &amp; knees</button><button id="stand">Standing</button><button id="fineButton">Adjust ▴</button></div>
<div class="row" style="margin-top:7px"><button id="side">Side view</button><button id="front">Front</button><button id="rear">Rear</button><button id="toggleRig">Skeleton</button></div>
<div id="fine">
<div class="control"><label for="torso">Torso dip</label><input id="torso" type="range" min="-45" max="15" step="1" value="-18"><output id="torsoValue">−18°</output></div>
<div class="control"><label for="spread">Knee spacing</label><input id="spread" type="range" min="0" max="30" step="1" value="10"><output id="spreadValue">10°</output></div>
<div class="control"><label for="elbow">Elbow spacing</label><input id="elbow" type="range" min="0" max="35" step="1" value="10"><output id="elbowValue">10°</output></div>
<div class="control"><label for="forearm">Forearm pitch</label><input id="forearm" type="range" min="-25" max="25" step="1" value="0"><output id="forearmValue">0°</output></div>
<div id="debug"></div>
</div>
<div id="msg">Zin loads already in the elbows-and-knees position. Drag to rotate; pinch to zoom.</div>
</div>
<script id="glbData" type="text/plain">__GLB_BASE64__</script>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const $=id=>document.getElementById(id);
const status=$('status');
const scene=new THREE.Scene();
scene.background=new THREE.Color('#1c2c31');
const cam=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,0.01,80);
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.65));
renderer.setSize(innerWidth,innerHeight);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.3;
$('stage').appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xf0f5ff,0x303d43,2.2));
const key=new THREE.DirectionalLight(0xffffff,2.0);key.position.set(3,5,5);scene.add(key);
const rim=new THREE.DirectionalLight(0xc2e6ed,1.2);rim.position.set(-3,2,-3);scene.add(rim);
const floor=new THREE.Mesh(new THREE.CircleGeometry(3,72),new THREE.MeshStandardMaterial({color:0x2d444a,roughness:1,metalness:0}));
floor.rotation.x=-Math.PI/2;floor.position.y=-.018;scene.add(floor);
const grid=new THREE.GridHelper(3.8,16,0x567279,0x2e5057);grid.position.y=-.013;scene.add(grid);
const ctl=new OrbitControls(cam,renderer.domElement);
ctl.enableDamping=true;ctl.enablePan=false;ctl.minDistance=1.2;ctl.maxDistance=7;
let root=null,bone={},defaults={},restRoot=null,skeleton=null,poseMode=true,showRig=false;
const world=(o)=>o.getWorldPosition(new THREE.Vector3());
const toDir=(x,y,z)=>new THREE.Vector3(x,y,z).normalize();
function frame(which){
 const d=2.9,t=new THREE.Vector3(0,.48,.08);
 ctl.target.copy(t);
 const pts={side:[d,1.25,.15],front:[0,1.25,d],rear:[0,1.25,-d]};
 const p=pts[which]||pts.side;cam.position.set(...p);ctl.update();
}
frame('side');
$('side').onclick=()=>frame('side');
$('front').onclick=()=>frame('front');
$('rear').onclick=()=>frame('rear');
$('toggleRig').onclick=()=>{showRig=!showRig;if(skeleton)skeleton.visible=showRig;$('toggleRig').classList.toggle('active',showRig)};
$('fineButton').onclick=()=>{const open=$('fine').classList.toggle('open');$('fineButton').textContent=open?'Adjust ▾':'Adjust ▴'};
$('pose').onclick=()=>{poseMode=true;doPose()};
$('stand').onclick=()=>{poseMode=false;doPose()};
for(const k of ['torso','spread','elbow','forearm'])$(k).addEventListener('input',()=>{poseMode=true;doPose()});
function resetSkeleton(){
 for(const [name,q] of Object.entries(defaults))bone[name].quaternion.copy(q);
 root.position.copy(restRoot);root.updateMatrixWorld(true);
}
function aim(b,descendant,target){
 // Exact original multi-bone chain; pivot b, aim at descendant with a world-space delta.
 if(!b||!descendant)return;
 root.updateMatrixWorld(true);
 const old=world(descendant).sub(world(b));
 if(old.lengthSq()<1e-9)return;
 const oldW=b.getWorldQuaternion(new THREE.Quaternion());
 const parentW=b.parent.getWorldQuaternion(new THREE.Quaternion());
 const delta=new THREE.Quaternion().setFromUnitVectors(old.normalize(),target.clone().normalize());
 const newW=delta.multiply(oldW);
 b.quaternion.copy(parentW.invert().multiply(newW));
 root.updateMatrixWorld(true);
}
function buildCandidate(dip,spread,armSpread,forearmPitch){
 resetSkeleton();
 // 1) Hips pitch forward until upper body extends roughly horizontally,
 // with shoulders slightly below pelvis. Real pelvis/leg and spine remain original.
 aim(bone.hip,bone.chest,toDir(0,dip,1));
 // 2) Both femurs point toward their supporting knees directly underneath hips.
 aim(bone.lThigh,bone.lShin,toDir(+spread,-1,-.11));
 aim(bone.rThigh,bone.rShin,toDir(-spread,-1,-.11));
 // 3) Flex actual independent native knees so each shin extends behind the knee.
 aim(bone.lShin,bone.lFoot,toDir(+spread*.06,-.04,-1));
 aim(bone.rShin,bone.rFoot,toDir(-spread*.06,-.04,-1));
 // 4) Upper arms point down to their grounded elbows.
 aim(bone.lShldr,bone.lForeArm,toDir(+armSpread,-1,.02));
 aim(bone.rShldr,bone.rForeArm,toDir(-armSpread,-1,.02));
 // 5) Actual native elbows flex; forearms extend in front toward wrists.
 aim(bone.lForeArm,bone.lWrist,toDir(0,forearmPitch,1));
 aim(bone.rForeArm,bone.rWrist,toDir(0,forearmPitch,1));
 // 6) Optional neck lift, keep Zin's face out of floor while torso is lowered.
 aim(bone.neck,bone.head,toDir(0,.18,1));
 const elbowY=(world(bone.lForeArm).y+world(bone.rForeArm).y)/2;
 const kneeY=(world(bone.lShin).y+world(bone.rShin).y)/2;
 return {elbowY,kneeY,delta:elbowY-kneeY};
}
function doPose(){
 if(!root)return;
 for(const k of ['torso','spread','elbow','forearm'])$(k+'Value').textContent=$ (k).value+'°';
 if(!poseMode){
  resetSkeleton();status.textContent='Original standing pose';$('pose').classList.remove('active');$('stand').classList.add('active');
  ctl.target.set(0,.95,0);cam.position.set(3,1.4,2);ctl.update();$('debug').textContent='Standing calibration: originals unchanged';return;
 }
 $('pose').classList.add('active');$('stand').classList.remove('active');
 const dip=Number($('torso').value),spr=Number($('spread').value)/100,arms=Number($('elbow').value)/100,pitch=Math.tan(THREE.MathUtils.degToRad(Number($('forearm').value)));
 // Ground-contact balance: minimize ungrounded elbows by fine searching torso dip.
 // The slider sets user's desired dip; optimize a narrow additional +/- 12 degrees.
 let best=null;
 for(let a=-12;a<=12;a+=3){
  const candidate=buildCandidate(Math.tan(THREE.MathUtils.degToRad(dip+a)),spr,arms,pitch);
  const cost=Math.abs(candidate.delta)+Math.abs(a)*.0015;
  if(!best||cost<best.cost)best={...candidate,a,cost};
 }
 const final=buildCandidate(Math.tan(THREE.MathUtils.degToRad(dip+best.a)),spr,arms,pitch);
 // Ground Y coordinate is 0: joints a little above floor to account for mesh radius.
 root.position.y+=.095-(final.elbowY+final.kneeY)/2;
 root.updateMatrixWorld(true);
 const newElbow=(world(bone.lForeArm).y+world(bone.rForeArm).y)/2;
 const newKnee=(world(bone.lShin).y+world(bone.rShin).y)/2;
 status.textContent='Zin · elbows & knees';
 $('debug').textContent='Elbow pivot height '+newElbow.toFixed(2)+'m · Knee pivot '+newKnee.toFixed(2)+'m · torso correction '+best.a+'°';
 ctl.target.set(0,.5,.10);ctl.update();
}
$('msg').textContent='Real Zin on her elbows and knees. Drag to rotate; pinch to zoom. Tap Adjust to fine-tune the pose.';
addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});
function animate(){requestAnimationFrame(animate);ctl.update();renderer.render(scene,cam)}requestAnimationFrame(animate);
try{
 const bytes=Uint8Array.from(atob($('glbData').textContent.trim()),x=>x.charCodeAt(0));
 $('glbData').textContent='';
 new GLTFLoader().parse(bytes.buffer,'',gltf=>{
  root=gltf.scene;
  const box=new THREE.Box3().setFromObject(root);
  const size=box.getSize(new THREE.Vector3()),center=box.getCenter(new THREE.Vector3());
  if(size.y<=0)throw Error('Unusable original Zin mesh');
  const s=1.78/size.y;root.scale.multiplyScalar(s);
  root.position.set(-center.x*s,-box.min.y*s,-center.z*s);
  scene.add(root);
  root.traverse(o=>{if(o.isBone)bone[o.name]=o});
  const required=['hip','chest','lThigh','rThigh','lShin','rShin','lFoot','rFoot','lShldr','rShldr','lForeArm','rForeArm','lWrist','rWrist','neck','head'];
  const missing=required.filter(n=>!bone[n]);
  if(missing.length)throw Error('Missing original rig joints: '+missing.join(','));
  for(const [name,b] of Object.entries(bone))defaults[name]=b.quaternion.clone();
  restRoot=root.position.clone();
  skeleton=new THREE.SkeletonHelper(root);skeleton.visible=showRig;skeleton.material.color.set(0x84e0ed);scene.add(skeleton);
  doPose();
 },error=>{$('fail').style.display='block';$('fail').textContent='Load failed: '+error.message;status.textContent='Loading failed'});
}catch(e){$('fail').style.display='block';$('fail').textContent='Viewer error: '+e.message;status.textContent='Viewer error';console.error(e)}
</script></body></html>
'''
# Simple whitespace typo guard on input-value read: permit minifier-safe parenthetical function use.
html=html.replace("$ (k).value", "$(k).value")
assert "__GLB_BASE64__" in html
assert html.count('id="glbData"')==1
assert "for(const k of ['torso','spread','elbow','forearm'])" in html
html=html.replace("__GLB_BASE64__",base64.b64encode(data).decode("ascii"))
file=ROOT/"Zin_Elbows_And_Knees_Grounded_Pose_V3.html"
file.write_text(html,encoding="utf-8")
proof={
 "character":"Zin","version":"V3","purpose":"Actual original Genesis8 Zin on both elbows and knees, no walking",
 "original_zip_sha256":"3cb141287c304c3d3c291f4f1605b8367bb2a86a3e27c4335a859fd0f0571101",
 "original_model_sha256":EXPECTED,"original_model_bytes":len(data),
 "model_unchanged":True,"pose_non_destructive":True,
 "real_original_rig_joints":required,"glb_skin_count":len(glb["skins"]),
 "viewer_file":str(file),"viewer_bytes":file.stat().st_size,
 "viewer_sha256":hashlib.sha256(file.read_bytes()).hexdigest(),
 "floor_target":"elbow/knee native pivots 0.095 metres above ground with center-of-contact correction",
 "controls":["instant elbows/knees pose","standing reset","front side rear views","skeletal overlay","torso dip","knee spacing","elbow spacing","forearm pitch"],
 "browser_visual_qa":"NOT YET VERIFIED ON OWNER SAMSUNG"
}
(ROOT/"ZIN_GROUNDED_POSE_V3_QA.json").write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
