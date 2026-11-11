import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
const el=id=>document.getElementById(id);
const canvas=el("canvas3d");
const status=s=>{el("loadStatus").textContent=s};
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:"high-performance"});
renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.6));
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.15;
renderer.setClearColor(0x112234,1);
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x112234);
const camera=new THREE.PerspectiveCamera(40,1,.01,1000);
const controls=new OrbitControls(camera,canvas);
controls.enableDamping=true;controls.dampingFactor=.09;controls.enablePan=true;
scene.add(new THREE.HemisphereLight(0xffffff,0x586780,2));
const sun=new THREE.DirectionalLight(0xffffff,2.45);sun.position.set(3,5,6);scene.add(sun);
const fill=new THREE.DirectionalLight(0xaecaff,1.05);fill.position.set(-4,3,-4);scene.add(fill);
const clock=new THREE.Clock();
const root=new THREE.Group();scene.add(root);
let model,mixer,clips=[],activeAction,clothes=[],hair=[],bBox=null;
function resize(){
const r=canvas.getBoundingClientRect();renderer.setSize(Math.max(1,Math.round(r.width)),Math.max(1,Math.round(r.height)),false);
camera.aspect=r.width/r.height||1;camera.updateProjectionMatrix();
}
addEventListener("resize",resize,{passive:true});
function view(kind){
if(!bBox)return;
const c=bBox.getCenter(new THREE.Vector3()),s=bBox.getSize(new THREE.Vector3()),h=Math.max(.2,s.y),d=h*1.5;
controls.target.copy(c);
if(kind==="front")camera.position.set(c.x,c.y,c.z+d);
else if(kind==="side")camera.position.set(c.x+d,c.y,c.z);
else if(kind==="back")camera.position.set(c.x,c.y,c.z-d);
else if(kind==="face"){controls.target.set(c.x,c.y+h*.38,c.z);camera.position.set(c.x,c.y+h*.38,c.z+d*.48);}
else camera.position.set(c.x+d*.35,c.y+h*.08,c.z+d*.88);
camera.near=.005;camera.far=1000;camera.updateProjectionMatrix();controls.update();
}
for(const kind of ["front","side","back","face","full"])el("v"+kind).onclick=()=>view(kind);
function isWearable(s){if(/^(?:KG[0-9]+_Top|Pants[0-9]+|Sneakers?)/i.test(s))return true;return /(?:^|[_.\s-])(shirt|tshirt|t-shirt|coat|jacket|pants|trousers|jeans|shorts|skirt|dress|blouse|sweater|bra|bikini|underwear|panties|briefs|sock|shoe|boot|glove|outfit|sandals?|topcloth|garment|cloth|clothes)(?:$|[_.\s-])/i.test(s)}
function isHair(s){return /(?:^|[_.\s-])(hair|wig|ponytail|bangs)(?:$|[_.\s-])/i.test(s)}
function setClothes(show){
for(const o of clothes)o.visible=show;
el("clothes").textContent=show?"Hide removable clothing":"Show removable clothing";
el("clothes").dataset.shown=show?"yes":"no";
}
el("clothes").onclick=()=>setClothes(el("clothes").dataset.shown!=="yes");
el("hair").onclick=()=>{
let show=el("hair").dataset.shown!=="yes";
for(const o of hair)o.visible=show;
el("hair").dataset.shown=show?"yes":"no";
el("hair").textContent=show?"Hide hair":"Show hair";
};
function animate(clip){
if(!mixer)return;
if(activeAction){activeAction.stop();activeAction=null;}
mixer.stopAllAction();
if(!clip){el("animState").textContent="Stopped / bind pose";return}
if(clip.duration<=0.05){el("animState").textContent="Original single-frame static pose: "+clip.name+" (not a walk animation)";return;}

activeAction=mixer.clipAction(clip);activeAction.reset().play();
el("animState").textContent="Playing included animation: "+clip.name;
}
el("animSelect").onchange=()=>{
const v=Number(el("animSelect").value);
animate(Number.isInteger(v)&&v>=0&&clips[v]?clips[v]:null);
};
el("speed").oninput=()=>{el("speedout").textContent=el("speed").value+"×";if(mixer)mixer.timeScale=Number(el("speed").value)};
el("reset").onclick=()=>{view("full");el("animSelect").value="none";animate(null)};
function faceControls(model){
const names=new Map();
model.traverse(o=>{
if(!o.isMesh||!o.morphTargetDictionary||!o.morphTargetInfluences)return;
for(const [name,i] of Object.entries(o.morphTargetDictionary)){
if(!names.has(name))names.set(name,[]);
names.get(name).push([o,i]);
}
});
const shapes=[...names.entries()].filter(([n])=>!/(breast|chest|body|hip|jiggle|clothing)/i.test(n)).slice(0,40);
el("faceCount").textContent=shapes.length;
if(!shapes.length){el("faceControls").textContent="No facial expression shape keys found in this file.";return}
for(const [name,targets] of shapes){
const wrap=document.createElement("label");wrap.className="facial";
const t=document.createElement("span");t.textContent=name;
const slider=document.createElement("input");slider.type="range";slider.min="0";slider.max="100";slider.value="0";
const out=document.createElement("output");out.textContent="0%";
slider.oninput=()=>{
out.textContent=slider.value+"%";const val=Number(slider.value)/100;
for(const [mesh,index] of targets)mesh.morphTargetInfluences[index]=val;
};
wrap.append(t,slider,out);el("faceControls").append(wrap);
}
}

/* Actual independently removable FBX outfit meshes, no geometry edits. */
function buildOriginalKoreanOutfitControls(){
const categories=[
 ['top','Top / shirt',/^KG[0-9]+_Top/i],
 ['pants','Pants',/^Pants[0-9]+/i],
 ['shoes','Sneakers',/^Sneakers?/i]
];
const area=el("koreanGarments");
if(!area)return;
const allNodes=[];
model.traverse(o=>{if(o.isMesh||o.isGroup)allNodes.push(o)});
for(const [id,label,re] of categories){
 const nodes=allNodes.filter(o=>re.test(o.name));
 const b=document.createElement("button");
 b.type="button";b.className="garment";
 b.dataset.garment=id;b.dataset.shown="yes";
 b.textContent=nodes.length?"Hide "+label:"No separate "+label;
 b.disabled=!nodes.length;
 b.onclick=()=>{
   const show=b.dataset.shown!=="yes";
   for(const o of nodes)o.visible=show;
   b.dataset.shown=show?"yes":"no";
   b.textContent=(show?"Hide ":"Show ")+label;
   // Keep hide-all and individual toggles honest about all visible clothing.
   const outfit=clothes.length>0&&clothes.every(o=>o.visible);
   el("clothes").dataset.shown=outfit?"yes":"no";
   el("clothes").textContent=outfit?"Hide removable clothing":"Show removable clothing";
 };
 area.append(b);
}
document.body.dataset.koreanGarmentControls="ready";
}

/* SIX GENUINE TEXTURE CHOICES — verified source GLB material dependencies.
 * Three.js loads alternative skin materials only when one is selected; this
 * avoids preloading all 24 large photographic maps on Android.
 */
function initSixSkinSwatches(gltf){
 const manifest=gltf.parser?.json?.asset?.extras?.gatorSixOriginalSkinOptions;
 const panel=el("sixSkinPanel"),container=el("skinSwatches");
 const label=el("skinName"),info=el("skinStatus"),shade=el("skinShade");
 const shadeValue=el("skinShadeValue");
 if(!manifest||!Array.isArray(manifest.profiles)||manifest.profiles.length!==6){
  panel.open=true;info.textContent="The source model does not contain six verified texture sets.";
  return;
 }
 const regions=manifest.regions;
 const targets=[];
 model.traverse(o=>{
  if(!o.isMesh)return;
  const array=Array.isArray(o.material)?o.material:[o.material];
  for(let i=0;i<array.length;i++){
   const material=array[i];
   if(material&&regions.includes(material.name))targets.push({object:o,slot:i,region:material.name,array:Array.isArray(o.material)});
  }
 });
 if(!targets.length){info.textContent="Skin materials not found in actual model";return;}
 let selected=-1,activeMaterials=[],busy=false;
 const buttons=[];
 function applyShade(){
  const percent=Number(shade.value);
  const factor=Math.pow(2,percent/100);
  shadeValue.textContent=(percent>0?"+":"")+percent+"%";
  for(const material of activeMaterials){
   material.color.setRGB(factor,factor,factor);
   material.needsUpdate=true;
  }
 }
 async function choose(index){
  if(busy||index<0||index>=manifest.profiles.length)return;
  busy=true;buttons.forEach(b=>b.disabled=true);
  const p=manifest.profiles[index];
  info.textContent="Loading "+p.label+" actual skin maps…";
  try{
   const materials=new Map();
   await Promise.all(regions.map(async region=>{
    const id=p.materialIndices[region];
    if(!Number.isInteger(id))throw Error("Missing 3D skin material for "+region);
    const m=await gltf.parser.getDependency('material',id);
    if(!m)throw Error("3D material could not load "+region);
    m.side=THREE.DoubleSide;
    materials.set(region,m);
   }));
   for(const target of targets){
    const newMat=materials.get(target.region);
    if(!newMat)continue;
    if(target.array)target.object.material[target.slot]=newMat;
    else target.object.material=newMat;
   }
   activeMaterials=[...materials.values()];
   selected=index;
   document.body.dataset.koreanSkinIndex=String(index);
   document.body.dataset.koreanSkinName=p.id;
   applyShade();
   buttons.forEach((button,i)=>{button.classList.toggle('selected',i===index);button.setAttribute('aria-pressed',i===index?'true':'false')});
   label.textContent=p.label;
   info.textContent=p.tone+" · Real photographic skin on Korean Female's 3D model.";
   status("Korean Female skin changed to "+p.label+". Rotate to inspect.");
  }catch(e){
   info.textContent="Skin change error: "+String(e.message||e);
   console.error(e);
  }finally{busy=false;buttons.forEach(b=>b.disabled=false)}
 }
 for(const [index,p] of manifest.profiles.entries()){
  const b=document.createElement("button");
  b.type="button";b.className="skin-swatch";
  b.setAttribute("aria-label",p.label);
  b.setAttribute("aria-pressed","false");
  const swatch=document.createElement("span");
  swatch.className="skin-dot";
  // Swatch only indicates the target complexion. The actual photo atlas in
  // the GLB is what changes the character, not this decorative color circle.
  swatch.style.backgroundColor=['#d8a78d','#f3d8c5','#e5aaa4','#c99370','#ad7447','#805542'][index];
  const text=document.createElement("span");text.textContent=p.label;
  b.append(swatch,text);
  b.onclick=()=>choose(index);
  container.append(b);buttons.push(b);
 }
 shade.oninput=applyShade;
 shade.disabled=false;
 document.body.dataset.koreanSixSkinControls="ready";
 choose(0);
}



/* Original CC rig joint pose inspection. These are interactive skinned-bone
 * rotations, NOT claimed as packaged walking or animation. Original source
 * original joint transforms can be fully restored with Neutral pose.
 */
function initKoreanJointBendInspection(){
 const boneNames=['CC_Base_L_Forearm','CC_Base_R_Forearm','CC_Base_L_Calf','CC_Base_R_Calf'];
 const endNames=['CC_Base_L_Hand','CC_Base_R_Hand','CC_Base_L_Foot','CC_Base_R_Foot'];
 const items=[];
 model.updateMatrixWorld(true);
 const bones=new Map();
 model.traverse(o=>{if(o.isBone)bones.set(o.name,o)});
 for(let i=0;i<4;i++){
  const bone=bones.get(boneNames[i]),tip=bones.get(endNames[i]);
  if(!bone||!tip)continue;
  const at=bone.getWorldPosition(new THREE.Vector3()),to=tip.getWorldPosition(new THREE.Vector3());
  const segment=to.sub(at).normalize();
  const desired=new THREE.Vector3(0,0,i<2?1:-1);
  const worldAxis=segment.clone().cross(desired);
  if(worldAxis.length()<.05)worldAxis.set(1,0,0);
  worldAxis.normalize();
  const worldQ=bone.getWorldQuaternion(new THREE.Quaternion());
  const localAxis=worldAxis.applyQuaternion(worldQ.invert()).normalize();
  items.push({bone,tip,origin:bone.quaternion.clone(),localAxis,type:i<2?'elbow':'knee',side:i%2?'right':'left'});
 }
 const details=el('koreanJointStatus');
 const elbow=el('elbowBend'),knee=el('kneeBend');
 const outEl=el('elbowValue'),outKn=el('kneeValue');
 if(items.length!==4){
  details.textContent='Joint test unavailable: only '+items.length+' of 4 original elbow/knee bones and wrist/foot endpoints resolved.';
  elbow.disabled=true;knee.disabled=true;
  return;
 }
 function pose(){
  const e=Number(elbow.value),k=Number(knee.value);
  for(const x of items){
   const deg=x.type==='elbow'?e:k;
   // Calculate rotation relative to ORIGINAL local bone quaternion.
   x.bone.quaternion.copy(x.origin).multiply(
    new THREE.Quaternion().setFromAxisAngle(x.localAxis,THREE.MathUtils.degToRad(deg)));
   x.bone.updateMatrix();
  }
  model.updateMatrixWorld(true);
  outEl.textContent=e+'°';outKn.textContent=k+'°';
  details.textContent='Original skinned skeleton: elbows '+e+'° · knees '+k+'°. Inspect for bending, pinching, and clipping. These are real joint rotations—not included locomotion clips.';
  document.body.dataset.koreanElbowAngle=String(e);
  document.body.dataset.koreanKneeAngle=String(k);
 }
 elbow.oninput=pose;knee.oninput=pose;
 function preset(e,k){elbow.value=String(e);knee.value=String(k);pose()}
 el('poseNeutral').onclick=()=>preset(0,0);
 el('poseElbow').onclick=()=>preset(80,0);
 el('poseKnee').onclick=()=>preset(0,75);
 el('poseBoth').onclick=()=>preset(80,75);
 for(const [id,name] of [['poseElbowView','CC_Base_L_Forearm'],['poseKneeView','CC_Base_L_Calf']]){
  el(id).onclick=()=>{
   model.updateMatrixWorld(true);
   const b=bones.get(name);
   const center=b.getWorldPosition(new THREE.Vector3());
   controls.target.copy(center);
   camera.position.copy(center).add(new THREE.Vector3(.13,.08,.53));
   camera.near=.005;camera.updateProjectionMatrix();controls.update();
  };
 }
 const oldReset=el('reset').onclick;
 el('reset').onclick=()=>{preset(0,0);oldReset?.()};
 window.__koreanRigDiag=()=>{
 const out={};model.updateMatrixWorld(true);
 for(const n of ['CC_Base_L_Upperarm','CC_Base_L_Forearm','CC_Base_L_Hand','CC_Base_R_Upperarm','CC_Base_R_Forearm','CC_Base_R_Hand','CC_Base_L_Thigh','CC_Base_L_Calf','CC_Base_L_Foot','CC_Base_R_Thigh','CC_Base_R_Calf','CC_Base_R_Foot']){
  const b=bones.get(n);if(!b)continue;
  out[n]={world:b.getWorldPosition(new THREE.Vector3()).toArray(),local:b.position.toArray(),localScale:b.scale.toArray(),
    parent:b.parent?.name,quat:b.quaternion.toArray(),worldScale:b.getWorldScale(new THREE.Vector3()).toArray()};
 }
 const box=new THREE.Box3().setFromObject(model);out.modelBox={min:box.min.toArray(),max:box.max.toArray(),size:box.getSize(new THREE.Vector3()).toArray()};
 return out;
};
window.__koreanPoseQA={
  pose:(e,k)=>preset(e,k),
  jointCount:items.length,
  handAndFootPositions:()=>Object.fromEntries(items.map(x=>[x.type+'_'+x.side,x.tip.getWorldPosition(new THREE.Vector3()).toArray()])),
  neutralBoneRotationsStored:true
 };
 document.body.dataset.koreanJointControls='ready';
 pose();
}

function ready(gltf){
model=gltf.scene;window.__koreanOriginal3DModel=model;root.add(model);
let count=0,joints=0;
model.traverse(o=>{
if(o.isBone)joints++;
if(!o.isMesh)return;
count++;o.frustumCulled=false;
for(const m of (Array.isArray(o.material)?o.material:[o.material])){if(m)m.side=THREE.DoubleSide;}
const name=o.name||"";
if(isWearable(name))clothes.push(o);
if(isHair(name)&&!isWearable(name))hair.push(o);
});
// Multi-material Blender FBX exports put Sneakers and Nini_Hair
// on THREE.Group parents with Mesh005/Mesh007 children. Hide those actual
// parent nodes to control every skinned mesh, not just selected surfaces.
model.traverse(o=>{
 if(o.isGroup && /^Sneakers?_Shape(?:_[0-9]+)?$/i.test(o.name))clothes.push(o);
 if(o.isGroup && /^Nini_Hair(?:_[0-9]+)?$/i.test(o.name))hair.push(o);
});
bBox=new THREE.Box3().setFromObject(model);
const size=bBox.getSize(new THREE.Vector3());
if(!(size.y>0)){status("Model geometry appears empty");return}
view("full");
el("meshCount").textContent=count;
el("boneCount").textContent=joints;
el("clothingCount").textContent=clothes.length;
el("clothes").disabled=clothes.length===0;
el("clothes").dataset.shown="yes";
el("clothes").textContent=clothes.length?"Hide removable clothing":"No separate clothing in this source";
el("hair").disabled=hair.length===0;
el("hair").dataset.shown="yes";
el("hair").textContent=hair.length?"Hide hair":"No separate hair";
mixer=new THREE.AnimationMixer(model);clips=gltf.animations||[];
el("animCount").textContent=clips.length;
const select=el("animSelect");
select.innerHTML='<option value="none">Stop / bind pose</option>';
clips.forEach((clip,i)=>{const opt=document.createElement("option");opt.value=i;opt.textContent=clip.name||"Animation "+(i+1);select.append(opt)});
select.disabled=clips.length===0;
if(clips.length){
let best=clips.findIndex(c=>/(walk|idle|run)/i.test(c.name));if(best<0)best=0;
select.value=String(best);animate(clips[best]);
if(clips.every(c=>c.duration<=0.05)){
 el("animState").textContent="Source has "+clips.length+" original static one-frame pose clips. No included walking/running cycle.";
}
}else el("animState").textContent="No embedded animation clips; walking playback unavailable.";
faceControls(model);
buildOriginalKoreanOutfitControls();
initSixSkinSwatches(gltf);
initKoreanJointBendInspection();
el("modelSummary").textContent="Real source mesh parts: "+count+" · Bones: "+joints+" · Original clips: "+clips.length+" · Face shapes: "+el("faceCount").textContent+" · Clothing parts: "+clothes.length;
status("Real 3D loaded. Drag to rotate, pinch to zoom, or choose a camera view.");
document.body.dataset.realModelLoaded="yes";
}
function loadModel(){
try{
const b64=el("modelData").textContent.replace(/\s/g,"");
const bytes=new Uint8Array(Math.ceil(b64.length*3/4));
let offset=0;
for(let p=0;p<b64.length;p+=32768){
const segment=atob(b64.slice(p,p+32768));
for(let i=0;i<segment.length;i++)bytes[offset++]=segment.charCodeAt(i);
}
el("modelData").remove();
new GLTFLoader().parse(bytes.slice(0,offset).buffer,"",
g=>{try{ready(g)}catch(err){status("3D viewer error: "+err.message);console.error(err)}},
e=>{status("3D source error: "+String(e));console.error(e)});
}catch(err){status("Could not decode 3D: "+String(err));console.error(err)}
}
function tick(){requestAnimationFrame(tick);const delta=Math.min(.05,clock.getDelta());if(mixer)mixer.update(delta);controls.update();renderer.render(scene,camera)}
resize();tick();loadModel();
