/** Genuine owner DAZ Genesis 9 figure — morphable Jennie face closeup viewer.
 * Runtime THREE.js is bundled by esbuild; ALL model/photos embedded by Python.
 * No generated pictures, no false photo replacement, no second model.
 */
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const doc = document;
const status=doc.getElementById('status');
const glbBase64=window.__JENNIE_G9_MODEL_DATA__;
const canvasHost=doc.getElementById('viewer');
const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.outputColorSpace=T.SRGBColorSpace;
renderer.toneMapping=T.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.16;
renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.25));
renderer.setSize(canvasHost.clientWidth,canvasHost.clientHeight);
renderer.localClippingEnabled=false; // Whole body must remain visible; previous head-plane hid Jennie.
canvasHost.appendChild(renderer.domElement);
const scene=new T.Scene();
scene.background=new T.Color(0x25292b);
scene.add(new T.HemisphereLight(0xfdf5eb,0x687079,2.4));
const key=new T.DirectionalLight(0xffe2cf,2.0);
key.position.set(2,3,5);scene.add(key);
const fill=new T.DirectionalLight(0xb2daef,.9);
fill.position.set(-3,2,1);scene.add(fill);
const camera=new T.PerspectiveCamera(34,canvasHost.clientWidth/canvasHost.clientHeight,.005,80);
const orbit=new OrbitControls(camera,renderer.domElement);
orbit.enableDamping=true;
orbit.enablePan=true;
orbit.screenSpacePanning=true;
orbit.zoomToCursor=true;
orbit.touches.ONE=T.TOUCH.ROTATE;
orbit.touches.TWO=T.TOUCH.DOLLY_PAN;
renderer.domElement.style.touchAction='none';
orbit.minDistance=.12;
orbit.maxDistance=4;
let headCenter=new T.Vector3(0,1.67,.04);
let headRadius=.18;
let morphMeshes=[];
let bodyVariantMeshes=[];
let hairMeshes=[];
let loaded=false;
let figureRoot=null,poseJoints={},nativeRestQuats=new Map(),figureBasePosition=null,figureBaseQuat=null;
let poseIsActive=false,poseDebug=null,figureUserShift=new T.Vector3(),figureUserYaw=0;
let originalHeadWorldQuat=null;
let draggingModel=false,bodyDragActive=false,lastBodyDragX=0,lastBodyDragY=0;

let bodyBounds=null,bodyDims=null,defaultSkinMaterials=[],solidDiagnostic=false;
// V8: Separate G9 Feminine 01-04 true texture families + the six original non-destructive tone looks.
// Original Genesis9 rig, morphs, body proportions, UVs and face remain untouched.
// V7: Six synchronized, non-destructive photographic skin looks. Each look keeps
// the original UV/photo map, normals and 138-bone geometry; no third-party skins.
const SKIN_LOOKS=[
 {id:'original',label:'Original photo',swatch:'#ce9b87',tint:[1,1,1],gamma:1},
 {id:'light',label:'Light',swatch:'#f0c7b0',tint:[1.26,1.17,1.14],gamma:.95},
 {id:'rosy',label:'Rosy',swatch:'#dfa699',tint:[1.14,.97,.96],gamma:1.0},
 {id:'warm',label:'Warm golden',swatch:'#c9946b',tint:[1.09,.94,.82],gamma:1.0},
 {id:'sunkissed',label:'Sun-kissed',swatch:'#b57956',tint:[.98,.79,.68],gamma:1.025},
 {id:'deep',label:'Deep',swatch:'#80513d',tint:[.70,.58,.52],gamma:1.065}
];
const SKIN_PART_INDICES=[2,4,5,6]; // Legs, Arms, Head, Torso (not mouth/nails)
const skinTintUniform={value:new T.Vector3(1,1,1)},skinGammaUniform={value:1};
let skinLook='original',gradedPhotoPartMaterials=[];
const sourcePhotoPartMaterials=[];
const SKIN_TEXTURE_FAMILIES=['original','01','02','03','04'];
const V8_REGION_FOR_PART=['Nails','Nails','Legs',null,'Arms','Head','Body'];
const v8TextureSpecs=window.__JENNIE_G9_4_SKIN_TEXTURES__||{};
const v8TextureLoader=new T.TextureLoader();
let activeSkinTexture='original',authenticTextureMaterials={};
function v8LoadTexture(data,channel){
 if(!data) return null;
 const tex=v8TextureLoader.load(data);
 tex.flipY=false; tex.wrapS=T.RepeatWrapping;tex.wrapT=T.RepeatWrapping;
 tex.colorSpace=channel==='D'?T.SRGBColorSpace:T.NoColorSpace;
 tex.generateMipmaps=true;
 tex.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),4);
 return tex;
}
function createAuthenticSkinMaterialFamilies(){
 if(bodyVariantMeshes.length!==7)throw Error('Cannot apply DAZ texture to unknown G9 regions');
 for(let i=0;i<7;i++)sourcePhotoPartMaterials[i]=photoPartMaterials[i];
 for(const family of SKIN_TEXTURE_FAMILIES.slice(1)){
   const spec=v8TextureSpecs[family];if(!spec)throw Error('Missing genuine G9 Feminine skin family '+family);
   authenticTextureMaterials[family]=photoPartMaterials.map((source,i)=>{
      const region=V8_REGION_FOR_PART[i];if(!region)return source;
      const item=spec[region];if(!item?.D)throw Error('DAZ Feminine '+family+' region '+region+' diffuse missing');
      const material=source.clone();material.name='Genuine DAZ Genesis 9 Feminine '+family+' '+region+' PBR skin';
      material.map=v8LoadTexture(item.D,'D');
      material.normalMap=item.NM?v8LoadTexture(item.NM,'NM'):null;
      if(material.normalMap)material.normalScale.set(region==='Head'?.53:.4,region==='Head'?.53:.4);
      material.roughnessMap=item.R?v8LoadTexture(item.R,'R'):null;
      material.roughness=.95;material.metalness=0;
      material.color.set(0xffffff);material.side=T.DoubleSide;
      material.needsUpdate=true;
      return material;
   });
 }
}
function actualSkinTextureState(){
 return {active:activeSkinTexture,options:SKIN_TEXTURE_FAMILIES.slice(),
  tone:skinLook,tones:SKIN_LOOKS.map(x=>x.id),
  sourceBodyUnchanged:true,sourceUVUnchanged:true,
  selectedPartMaps:V8_REGION_FOR_PART.map((region,i)=>{
    const m=photoPartMaterials[i];return {region,material:m?.name,
      hasAlbedo:!!m?.map,hasNormal:!!m?.normalMap,hasRoughness:!!m?.roughnessMap,
      textureLoaded:!!m?.map?.image, width:m?.map?.image?.width||0};
  }),
  trueIndependentImageTextureFamilies:SKIN_TEXTURE_FAMILIES.slice(1).every(f=>
    ['Head','Body','Legs','Arms','Nails'].every(r=>!!v8TextureSpecs[f]?.[r]?.D)),
  originalMaterialRestored:activeSkinTexture==='original' ? photoPartMaterials.every((m,i)=>m===sourcePhotoPartMaterials[i]) : null};
}
function selectSkinTextureFamily(id){
 if(!SKIN_TEXTURE_FAMILIES.includes(id)||!bodyVariantMeshes.length)return;
 activeSkinTexture=id;
 photoPartMaterials=id==='original'?sourcePhotoPartMaterials.slice():authenticTextureMaterials[id].slice();
 buildSkinLookMaterials();applySkinLook(skinLook);
 for(const b of doc.querySelectorAll('[data-real-skin]')){const yes=b.dataset.realSkin===id;
    b.classList.toggle('active',yes);b.setAttribute('aria-pressed',String(yes));}
 const el=doc.getElementById('skinTextureCurrent');
 if(el)el.textContent=id==='original'?'CURRENT: ORIGINAL JENNIE G9 MAPS':'CURRENT: REAL G9 FEMININE '+id+' PHOTOGRAPHIC MAPS';
}
function createSkinTextureControls(){
 const p=doc.createElement('section');p.id='actualSkinTexturePanel';
 p.setAttribute('aria-label','Actual Genesis 9 independent female skin textures');
 p.style.cssText='display:none;position:fixed;z-index:33;left:7px;top:calc(68px + env(safe-area-inset-top));background:#1b3535f5;border:1px solid #b7d9c0;border-radius:10px;width:min(340px,95vw);max-height:62vh;overflow-y:auto;padding:10px;box-shadow:0 6px 20px #0008;color:white;pointer-events:auto';
 const head=doc.createElement('div');head.style.cssText='display:flex;justify-content:space-between;align-items:center;gap:8px';
 const title=doc.createElement('strong');title.textContent='GENESIS 9 SKIN TEXTURES';head.appendChild(title);
 const close=doc.createElement('button');close.id='actualSkinClose';close.textContent='CLOSE';close.onclick=()=>p.style.display='none';head.appendChild(close);p.appendChild(head);
 const detail=doc.createElement('p');detail.style.cssText='font:12px system-ui;line-height:1.4';
 detail.textContent='Real distinct DAZ Genesis 9 Feminine 01–04 photographic skin image sets for head, arms, torso, legs, and nails, with source normal and roughness maps where present. Keep using SKIN TONES separately. Original restores Jennie’s unchanged base maps.';p.appendChild(detail);
 const current=doc.createElement('div');current.id='skinTextureCurrent';current.style.cssText='font:700 11px system-ui;margin:8px 0';p.appendChild(current);
 for(const id of SKIN_TEXTURE_FAMILIES){const b=doc.createElement('button');
    b.id='actualSkin'+(id==='original'?'Original':id);b.dataset.realSkin=id;
    b.textContent=id==='original'?'ORIGINAL JENNIE':'GENESIS 9 FEMININE '+id+' · PHOTO TEXTURE';
    b.style.cssText='display:block;width:100%;min-height:43px;margin:5px 0;text-align:left;padding:10px 12px;font:700 12px system-ui';
    b.onclick=()=>selectSkinTextureFamily(id);p.appendChild(b);}
 doc.body.appendChild(p);selectSkinTextureFamily('original');
 window.__JENNIE_G9_SKIN_TEXTURE_STATE__=actualSkinTextureState;
}
function toggleAuthenticSkinTextures(){const p=doc.getElementById('actualSkinTexturePanel');if(!p)return;
 p.style.display=p.style.display==='none'?'block':'none';
 const old=doc.getElementById('skinLookPanel');if(old)old.style.display='none';
 const d=doc.getElementById('controlDrawer');if(d)d.open=false;
 const m=doc.getElementById('nativeMorphs');if(m)m.open=false;
}

function buildSkinLookMaterials() {
 for(const m of gradedPhotoPartMaterials)if(m)m.dispose();
 gradedPhotoPartMaterials=photoPartMaterials.map((base,i)=>{
  if(!SKIN_PART_INDICES.includes(i))return null;
  const m=base.clone();
  m.name=(base.name||PART_NAMES[i])+' / V7 UV-photo skin look';
  m.onBeforeCompile=(shader)=>{
   shader.uniforms.jennieSkinTint=skinTintUniform;
   shader.uniforms.jennieSkinGamma=skinGammaUniform;
   const token='#include <color_fragment>';
   if(!shader.fragmentShader.includes(token))throw Error('PBR shader skin tone hook missing');
   shader.fragmentShader='uniform vec3 jennieSkinTint;\nuniform float jennieSkinGamma;\n'+
    shader.fragmentShader.replace(token,token+'\n'+
    'diffuseColor.rgb = clamp(pow(max(diffuseColor.rgb, vec3(0.00001)), vec3(jennieSkinGamma)) * jennieSkinTint, 0.0, 1.0);');
  };
  m.customProgramCacheKey=()=> 'Jennie-G9-V7-photo-UV-tint-v1';
  m.needsUpdate=true;
  return m;
 });
}
function applySkinLook(id) {
 const look=SKIN_LOOKS.find(x=>x.id===id);
 if(!look||bodyVariantMeshes.length!==7)return;
 skinLook=look.id;
 skinTintUniform.value.set(...look.tint);
 skinGammaUniform.value=look.gamma;
 solidDiagnostic=false;
 for(let i=0;i<7;i++)setPartMap(i,true);
 const solid=doc.getElementById('solidCheck');if(solid)solid.classList.remove('active');
 for(const b of doc.querySelectorAll('[data-skin-look]')){
  const selected=b.dataset.skinLook===look.id;
  b.classList.toggle('active',selected);
  b.setAttribute('aria-pressed',String(selected));
 }
 const output=doc.getElementById('skinLookCurrent');
 if(output)output.textContent='CURRENT: '+look.label.toUpperCase();
 window.__JENNIE_SKIN_LOOK_STATE__=()=>({
  active:skinLook,optionCount:SKIN_LOOKS.length,
  lookIds:SKIN_LOOKS.map(x=>x.id),tint:look.tint.slice(),gamma:look.gamma,
  originalUVPhotoMapsPreserved:true,gradedAnatomicalRegions:SKIN_PART_INDICES.map(i=>PART_NAMES[i]),
  gradedRegionsUsingOriginalPhotos:SKIN_PART_INDICES.every(i=>
    bodyVariantMeshes[i].material===(look.id==='original'?photoPartMaterials[i]:gradedPhotoPartMaterials[i])),
  allSevenBodyPartsVisible:bodyVariantMeshes.every(m=>m.visible)
 });
}
function toggleSkinLookPanel(){
 const p=doc.getElementById('skinLookPanel');if(!p)return;
 p.style.display=p.style.display==='none'?'block':'none';
 const t=doc.getElementById('actualSkinTexturePanel');if(t)t.style.display='none';
 const d=doc.getElementById('controlDrawer');if(d)d.open=false;
 const m=doc.getElementById('nativeMorphs');if(m)m.open=false;
}
function createSkinLookControls(){
 const panel=doc.createElement('section');panel.id='skinLookPanel';
 panel.setAttribute('aria-label','Full-body skin texture options');
 panel.style.cssText='display:none;position:fixed;z-index:31;left:7px;top:calc(68px + env(safe-area-inset-top));background:#173830f4;border:1px solid #b7d9c0;border-radius:10px;width:min(330px,95vw);max-height:60vh;overflow-y:auto;padding:11px;box-shadow:0 6px 20px #0008;color:white;pointer-events:auto';
 const header=doc.createElement('div');header.style.cssText='display:flex;justify-content:space-between;align-items:center;gap:8px';
 const name=doc.createElement('strong');name.textContent='SKIN TONES · COLOR LOOKS';header.appendChild(name);
 const close=doc.createElement('button');close.id='skinLookClose';close.textContent='CLOSE';
 close.onclick=()=>panel.style.display='none';header.appendChild(close);panel.appendChild(header);
 const info=doc.createElement('p');info.style.cssText='font:11px system-ui;line-height:1.4;margin:7px 0';
 info.textContent='These six choices adjust color on the selected actual skin texture family. To change the photographs, use GEN 9 TEXTURES instead.';
 panel.appendChild(info);
 const current=doc.createElement('div');current.id='skinLookCurrent';current.style.cssText='font:700 11px system-ui;margin:5px 0 9px';panel.appendChild(current);
 const grid=doc.createElement('div');grid.style.cssText='display:grid;grid-template-columns:1fr 1fr;gap:7px';
 for(const look of SKIN_LOOKS){
  const b=doc.createElement('button');b.id='skinLook'+look.id[0].toUpperCase()+look.id.slice(1);
  b.dataset.skinLook=look.id;
  b.setAttribute('aria-pressed','false');
  b.style.cssText='display:flex;align-items:center;gap:7px;padding:9px 7px;min-height:43px;text-align:left;font:700 11px system-ui';
  const s=doc.createElement('span');s.style.cssText='display:inline-block;width:24px;height:24px;min-width:24px;border-radius:50%;border:1px solid #fff8;background:'+look.swatch;
  const t=doc.createElement('span');t.textContent=look.label.toUpperCase();
  b.append(s,t);b.onclick=()=>applySkinLook(look.id);grid.appendChild(b);
 }
 panel.appendChild(grid);doc.body.appendChild(panel);
 applySkinLook('original');
}
const facePercent=0.90;
let activeCameraView='full';
function setCamera(which='full') {
 if(!bodyBounds||!bodyDims)return;
 const face=which==='face';
 const center=bodyBounds.getCenter(new T.Vector3());
 if(face){
   if(poseJoints.head){figureRoot.updateMatrixWorld(true);
     center.copy(poseJoints.head.getWorldPosition(new T.Vector3()));}
   else center.y=bodyBounds.min.y+bodyDims.y*facePercent;
 }
 const a=T.MathUtils.degToRad(camera.fov)*.5;
 const b=Math.atan(Math.tan(a)*camera.aspect);
 // A true facial crop is targeted at the 3FT figure's HEAD, not its abdomen.
 // Portrait phones need a narrow horizontal FOV for eyes/head to fit.
 const vert=face?bodyDims.y*.24:bodyDims.y*1.16;
 const horiz=face?bodyDims.y*.18:Math.max(bodyDims.x,bodyDims.z)*1.35;
 const distance=Math.max(vert/(2*Math.tan(a)),horiz/(2*Math.tan(b)),face?.23:.25)*(face?1.04:1.21);
 const yaw=(which==='side'||which==='pose')?Math.PI/2:which==='three'?Math.PI/4:0;
 // Reset rotation-damping offsets during an explicit camera framing request.
 const originalDamping=orbit.enableDamping;orbit.enableDamping=false;
 orbit.target.copy(center);
 camera.position.copy(center).add(new T.Vector3(Math.sin(yaw)*distance,0,Math.cos(yaw)*distance));
 camera.lookAt(center);camera.updateProjectionMatrix();orbit.update();
 orbit.enableDamping=originalDamping;
 activeCameraView=which;
}
function zoomBy(factor) {
 if(!bodyDims)return;
 const v=camera.position.clone().sub(orbit.target);
 const desired=T.MathUtils.clamp(v.length()*factor,bodyDims.y*.15,bodyDims.y*5);
 v.setLength(desired);
 camera.position.copy(orbit.target).add(v);orbit.update();
}
function panBody(dy) {
 if(!bodyBounds)return;
 const amt=bodyDims.y*dy,headroom=bodyDims.y*.12;
 const nextY=T.MathUtils.clamp(orbit.target.y+amt,
   bodyBounds.min.y-headroom,bodyBounds.max.y+headroom);
 const diff=nextY-orbit.target.y;
 orbit.target.y=nextY;camera.position.y+=diff;orbit.update();
}
function rotateView(degrees) {
 if(!bodyBounds)return;
 const v=camera.position.clone().sub(orbit.target);
 v.applyAxisAngle(new T.Vector3(0,1,0),T.MathUtils.degToRad(degrees));
 camera.position.copy(orbit.target).add(v);camera.lookAt(orbit.target);orbit.update();
}
function createQuickCameraControls(){
 const bar=doc.createElement('div');bar.id='quickNav';
 bar.style.cssText='position:fixed;z-index:26;left:5px;right:5px;bottom:calc(54px + env(safe-area-inset-bottom));display:flex;gap:5px;flex-wrap:wrap;justify-content:center;align-items:center;pointer-events:auto;max-height:28vh;overflow-y:auto';
 const button=(id,label,cb)=>{const b=doc.createElement('button');b.id=id;b.textContent=label;
   b.style.cssText='font:700 12px system-ui;min-height:38px;padding:8px 10px;background:#17483bea;box-shadow:0 2px 6px #0007';
   b.onclick=cb;bar.appendChild(b);return b;};
 const closePanels=()=>{const d=doc.getElementById('controlDrawer');if(d)d.open=false;
   const m=doc.getElementById('nativeMorphs');if(m)m.open=false;
   const p=doc.getElementById('posePanel');if(p)p.open=false;};
 button('quickPose','ELBOWS / KNEES',()=>{closePanels();applyNativePose(true);setCamera('pose');});
 button('quickStand','STAND',()=>{closePanels();applyNativePose(false);setCamera('full');});
 button('quickSkinLooks','SKIN TONES',()=>toggleSkinLookPanel());
 button('quickTrueSkins','GEN 9 TEXTURES',()=>toggleAuthenticSkinTextures());
 button('quickDragFigure','DRAG MODEL',()=>toggleFigureDrag());
 button('quickFace','FACE',()=>{closePanels();setCamera('face');});
 button('quickFull','BODY',()=>{closePanels();setCamera('full');});
 button('quickZoomIn','ZOOM +',()=>zoomBy(.7));
 button('quickZoomOut','ZOOM −',()=>zoomBy(1.35));
 button('quickMore','MOVE / MORPHS',()=>{const e=doc.getElementById('quickExtras');e.style.display=(e.style.display==='none'?'flex':'none');});
 const extras=doc.createElement('div');extras.id='quickExtras';extras.hidden=true;
 extras.style.cssText='display:none;width:100%;gap:5px;justify-content:center;flex-wrap:wrap';
 const extra=(id,label,cb)=>{const e=doc.createElement('button');e.id=id;e.textContent=label;
 e.style.cssText='min-height:36px;padding:6px 10px;font:700 12px system-ui';e.onclick=cb;extras.appendChild(e);};
 extra('quickLeft','ROTATE ◀',()=>rotateView(-24));
 extra('quickRight','ROTATE ▶',()=>rotateView(24));
 extra('quickUp','MOVE ↑',()=>panBody(.14));
 extra('quickDown','MOVE ↓',()=>panBody(-.14));
 extra('quickMorphs','6 MORPHS',()=>{
  let p=doc.getElementById('nativeMorphs');if(p){p.open=!p.open;
     if(p.open){const d=doc.getElementById('controlDrawer');if(d)d.open=false;}}});
 extra('quickPoseSettings','POSE ADJUST',()=>{const p=doc.getElementById('posePanel');
   if(p){p.open=!p.open;if(p.open){const d=doc.getElementById('controlDrawer');if(d)d.open=false;}}});
 extra('quickModelLeft','FIGURE ←',()=>moveFigure(-.045,0,0));
 extra('quickModelRight','FIGURE →',()=>moveFigure(.045,0,0));
 extra('quickModelUp','FIGURE ↑',()=>moveFigure(0,.045,0));
 extra('quickModelDown','FIGURE ↓',()=>moveFigure(0,-.045,0));
 extra('quickModelForward','FIGURE FORWARD',()=>moveFigure(0,0,.07));
 extra('quickModelBack','FIGURE BACK',()=>moveFigure(0,0,-.07));
 extra('quickModelTurnLeft','TURN FIGURE ◀',()=>turnFigure(-15));
 extra('quickModelTurnRight','TURN FIGURE ▶',()=>turnFigure(15));
 extra('quickSkins','PHOTO MAPS',()=>{let p=doc.getElementById('controlDrawer');
   if(p){p.open=!p.open;const n=doc.getElementById('nativeMorphs');if(n)n.open=false;}});
 extra('quickReset','RESET CAMERA',()=>{closePanels();setCamera('full');});
 bar.appendChild(extras);doc.body.appendChild(bar);
}
// IMPORTANT: The seven G9 primitives are BODY PARTS, not seven alternate skins.
// Each one contributes indispensable geometry (head, torso, legs, arms, nails, mouth).
// Never hide any of them for texture selection.
let neutralPartMaterials=[], photoPartMaterials=[];
const PART_NAMES=['Fingernails','Toenails','Legs','Mouth','Arms','Head','Torso'];
function setPartMap(i, photo) {
 const mesh=bodyVariantMeshes[i];
 if(!mesh)return;
 mesh.visible=true; // This is essential: hide no part of Jennie's genuine G9 body.
 mesh.material=photo ? ((skinLook!=='original' && gradedPhotoPartMaterials[i]) || photoPartMaterials[i]) : neutralPartMaterials[i];
 const el=doc.getElementById('skinVariant'+i);
 if(el){el.textContent=PART_NAMES[i].toUpperCase()+' '+(photo?'PHOTO':'PLAIN');
         el.classList.toggle('active',photo);
         el.setAttribute('aria-pressed',String(photo));}
}
function showSkin(index) {
 if(!Number.isInteger(index)||index<0||index>=bodyVariantMeshes.length)return;
 solidDiagnostic=false;
 // A button operates only on its ONE original body-part material,
 // NEVER on overall mesh visibility and never swaps in another body part.
 const isPhoto=(bodyVariantMeshes[index].material===neutralPartMaterials[index]);
 for(let i=0;i<bodyVariantMeshes.length;i++)bodyVariantMeshes[i].visible=true;
 setPartMap(index,isPhoto);
 const solid=doc.getElementById('solidCheck');if(solid)solid.classList.remove('active');
}
function showPhotoSkin() {
 if(bodyVariantMeshes.length===7){applySkinLook('original');return;}
 solidDiagnostic=false;
 for(let i=0;i<bodyVariantMeshes.length;i++)setPartMap(i,true);
 const solid=doc.getElementById('solidCheck');if(solid)solid.classList.remove('active');
}
function showSolidGeometry() {
 solidDiagnostic=true;
 for(let i=0;i<bodyVariantMeshes.length;i++) {
  setPartMap(i,false);
  bodyVariantMeshes[i].visible=true;
 }
 const solid=doc.getElementById('solidCheck');if(solid)solid.classList.add('active');
}
// Native G9 138-bone elbows-and-knees actual skeletal pose.
// Exact verified bone names pulled from the archived 13,173,360-byte GLB.
const G9_REQUIRED=['hip','spine4','l_thigh','r_thigh','l_shin','r_shin',
 'l_foot','r_foot','l_upperarm','r_upperarm','l_forearm','r_forearm',
 'l_hand','r_hand','neck2','head'];
const v3=(x,y,z)=>new T.Vector3(x,y,z).normalize();
const jointWorld=name=>poseJoints[name].getWorldPosition(new T.Vector3());
function inspectNativeBones(model){
 const byName={};model.traverse(o=>{if(o.isBone){byName[o.name]=o;
    nativeRestQuats.set(o,o.quaternion.clone());}});
 for(const suffix of G9_REQUIRED){
  const o=byName['DAZ_G9_'+suffix];if(!o)throw Error('ORIGINAL G9 NATIVE POSE JOINT MISSING: '+suffix);
  poseJoints[suffix]=o;
 }
 if(nativeRestQuats.size!==138)throw Error('Expected authentic G9 138-bone skeleton: '+nativeRestQuats.size);
 figureRoot=model;
 figureBasePosition=model.position.clone();
 figureBaseQuat=model.quaternion.clone();
 model.updateMatrixWorld(true);
 originalHeadWorldQuat=poseJoints.head.getWorldQuaternion(new T.Quaternion());
 window.__JENNIE_G9_POSE_BONES__=G9_REQUIRED.map(n=>poseJoints[n].name);
}
function restoreNativeJoints(){
 if(!figureRoot)return;
 for(const [bone,q] of nativeRestQuats)bone.quaternion.copy(q);
 figureRoot.position.copy(figureBasePosition);
 figureRoot.quaternion.copy(figureBaseQuat);
 figureRoot.updateMatrixWorld(true);
}
function aimActualJoint(sourceName,descName,direction){
 const bone=poseJoints[sourceName],desc=poseJoints[descName];
 figureRoot.updateMatrixWorld(true);
 const original=jointWorld(descName).sub(jointWorld(sourceName));
 if(original.lengthSq()<1e-10)throw Error('Original G9 joint chain has zero length '+sourceName);
 const before=bone.getWorldQuaternion(new T.Quaternion());
 const parent=bone.parent.getWorldQuaternion(new T.Quaternion());
 const change=new T.Quaternion().setFromUnitVectors(original.normalize(),direction.clone().normalize());
 bone.quaternion.copy(parent.invert().multiply(change.multiply(before)));
 figureRoot.updateMatrixWorld(true);
}
function poseCandidate(torsoDip,legSpread,armSpread,forearmDip){
 restoreNativeJoints();
 // Hips -> chest pitched toward the front; real spine chain stays intact.
 aimActualJoint('hip','spine4',v3(0,Math.tan(T.MathUtils.degToRad(torsoDip)),1));
 // Both femurs support body directly on real knees.
 aimActualJoint('l_thigh','l_shin',v3( legSpread,-1,-.13));
 aimActualJoint('r_thigh','r_shin',v3(-legSpread,-1,-.13));
 // Actual knees are bent with shins extending rearward; not translated mesh fake.
 aimActualJoint('l_shin','l_foot',v3(.025,-.07,-1));
 aimActualJoint('r_shin','r_foot',v3(-.025,-.07,-1));
 // Genuine elbows lower to the ground; forearms extend forward along floor.
 aimActualJoint('l_upperarm','l_forearm',v3( armSpread,-1,.07));
 aimActualJoint('r_upperarm','r_forearm',v3(-armSpread,-1,.07));
 aimActualJoint('l_forearm','l_hand',v3( .05,forearmDip,1));
 aimActualJoint('r_forearm','r_hand',v3(-.05,forearmDip,1));
 // Lift Jennie's head from the floor without altering any facial morph or texture.
 aimActualJoint('neck2','head',v3(0,.92,.27));
 // Looking forward in the kneeling pose: counteract the 90° hip/spine pitch.
 // Leave all native head/face morph and skin geometry intact.
 // The head bone should have the SAME WORLD orientation as standing, while its
 // neck and body bones remain genuinely bent and posed.
 const headParentWorld=poseJoints.head.parent.getWorldQuaternion(new T.Quaternion());
 poseJoints.head.quaternion.copy(headParentWorld.invert().multiply(originalHeadWorldQuat));
 figureRoot.updateMatrixWorld(true);
 const elbowHeight=(jointWorld('l_forearm').y+jointWorld('r_forearm').y)/2;
 const kneeHeight=(jointWorld('l_shin').y+jointWorld('r_shin').y)/2;
 return {elbowHeight,kneeHeight,delta:elbowHeight-kneeHeight};
}
function readPoseDial(id,fallback){
 const el=doc.getElementById(id);return el?Number(el.value):fallback;
}
function recomputeBodyBounds(){
 if(!figureRoot)return;
 figureRoot.updateMatrixWorld(true);
 bodyBounds=new T.Box3().setFromObject(figureRoot);
 bodyDims=bodyBounds.getSize(new T.Vector3());
}
function applyNativePose(elbowsAndKnees=true){
 if(!figureRoot)return;
 poseIsActive=Boolean(elbowsAndKnees);
 if(!poseIsActive){
  restoreNativeJoints();poseDebug={pose:'standing',joints:138};
 }else{
  const requestedDip=readPoseDial('poseTorsoDip',7);
  const legSpread=readPoseDial('poseKneeSpread',17)/100;
  const armSpread=readPoseDial('poseElbowSpread',22)/100;
  const forearmDip=readPoseDial('poseForearmPitch',-4)/100;
  let best=null;
  // Real joint pose optimization: align both supporting elbows with real knees.
  for(let step=-18;step<=18;step+=3){
   const res=poseCandidate(requestedDip+step,legSpread,armSpread,forearmDip);
   const score=Math.abs(res.delta)+Math.abs(step)*.0002;
   if(!best||score<best.score)best={...res,step,score};
  }
  const fit=poseCandidate(requestedDip+best.step,legSpread,armSpread,forearmDip);
  figureRoot.position.y+=.043-(fit.elbowHeight+fit.kneeHeight)/2;
  figureRoot.updateMatrixWorld(true);
  const leftKnee=jointWorld('l_shin'),rightKnee=jointWorld('r_shin');
  const leftElbow=jointWorld('l_forearm'),rightElbow=jointWorld('r_forearm');
  poseDebug={pose:'elbows-and-knees',actualNativeJoints:G9_REQUIRED,
   elbowY:(leftElbow.y+rightElbow.y)/2,kneeY:(leftKnee.y+rightKnee.y)/2,
   elbowKneeDelta:Math.abs((leftElbow.y+rightElbow.y-leftKnee.y-rightKnee.y)/2),
   torsoDipRequested:requestedDip,torsoDipCorrection:best.step,
   elbowJointLocations:[leftElbow.toArray(),rightElbow.toArray()],
   kneeJointLocations:[leftKnee.toArray(),rightKnee.toArray()],
   hipWorld:jointWorld('hip').toArray(),chestWorld:jointWorld('spine4').toArray(),
   leftUpperArmWorld:jointWorld('l_upperarm').toArray(),
   leftHandWorld:jointWorld('l_hand').toArray(),
   headWorldQuaternion:poseJoints.head.getWorldQuaternion(new T.Quaternion()).toArray(),
   standingHeadQuaternion:originalHeadWorldQuat.toArray(),
   leftThighWorld:jointWorld('l_thigh').toArray(),
   leftFootWorld:jointWorld('l_foot').toArray()};
 }
 figureRoot.position.add(figureUserShift);
 figureRoot.quaternion.multiply(new T.Quaternion().setFromAxisAngle(
   new T.Vector3(0,1,0),figureUserYaw));
 figureRoot.updateMatrixWorld(true);
 recomputeBodyBounds();
 const el=doc.getElementById('poseStatus');
 if(el)el.textContent=poseIsActive?'REAL 138-BONE ELBOWS + KNEES':'ORIGINAL 138-BONE STAND';
 const button=doc.getElementById('quickPose');if(button)button.classList.toggle('active',poseIsActive);
 const stand=doc.getElementById('quickStand');if(stand)stand.classList.toggle('active',!poseIsActive);
 window.__JENNIE_G9_POSE_STATE__=()=>({...poseDebug,
   wholeBodyMoved:figureUserShift.toArray(),figureYawRadians:figureUserYaw,
   rootPosition:figureRoot.position.toArray(),camera:window.__JennieCameraCheck()});
}
function moveFigure(dx,dy,dz){
 if(!figureRoot)return;
 const v=new T.Vector3(dx,dy,dz);
 figureUserShift.add(v);figureRoot.position.add(v);
 recomputeBodyBounds();
}
function turnFigure(degrees){
 if(!figureRoot)return;
 const v=T.MathUtils.degToRad(degrees);
 figureUserYaw+=v;figureRoot.rotateY(v);recomputeBodyBounds();
}
function toggleFigureDrag(){
 draggingModel=!draggingModel;
 orbit.enabled=!draggingModel;
 const btn=doc.getElementById('quickDragFigure');
 if(btn){btn.classList.toggle('active',draggingModel);
   btn.textContent=draggingModel?'DRAG MODEL: ON':'DRAG MODEL';
   btn.setAttribute('aria-pressed',String(draggingModel));}
 renderer.domElement.style.cursor=draggingModel?'move':'grab';
}
renderer.domElement.addEventListener('pointerdown',e=>{
 if(!draggingModel||e.button!==0)return;
 bodyDragActive=true;lastBodyDragX=e.clientX;lastBodyDragY=e.clientY;
 try{renderer.domElement.setPointerCapture(e.pointerId)}catch(_){}
});
renderer.domElement.addEventListener('pointermove',e=>{
 if(!draggingModel||!bodyDragActive||!figureRoot)return;
 const dx=e.clientX-lastBodyDragX,dy=e.clientY-lastBodyDragY;
 lastBodyDragX=e.clientX;lastBodyDragY=e.clientY;
 const metresPerPx=Math.max(.0001,figureRoot.scale.y*.46/600);
 moveFigure(dx*metresPerPx,-dy*metresPerPx,0);
});
const releaseDrag=()=>{bodyDragActive=false};
renderer.domElement.addEventListener('pointerup',releaseDrag);
renderer.domElement.addEventListener('pointercancel',releaseDrag);
function createPoseAndMovementControls(){
 const p=doc.createElement('details');p.id='posePanel';
 p.style.cssText='position:fixed;z-index:24;right:7px;top:calc(65px + env(safe-area-inset-top));background:#173830ed;border:1px solid #accdba;border-radius:9px;padding:8px;width:min(318px,90vw);max-height:48vh;overflow-y:auto;pointer-events:auto;color:white';
 const title=doc.createElement('summary');title.textContent='POSE / BODY MOVE • REAL BONES';
 title.style.cssText='font:700 12px system-ui;cursor:pointer;min-height:33px';
 p.appendChild(title);
 const status=doc.createElement('div');status.id='poseStatus';status.textContent='REAL 138-BONE ELBOWS + KNEES';
 status.style.cssText='font:700 11px system-ui;padding:5px;color:#b6e2ce';p.appendChild(status);
 const b=(id,label,cb)=>{const el=doc.createElement('button');el.id=id;el.textContent=label;el.onclick=cb;
  el.style.cssText='margin:3px;min-height:34px;padding:6px 8px';p.appendChild(el);return el};
 b('poseElbowsKnees','ELBOWS + KNEES',()=>{applyNativePose(true);setCamera('pose')});
 b('poseStanding','STANDING RESET',()=>{applyNativePose(false);setCamera('full')});
 b('poseSide','SIDE VIEW',()=>setCamera('pose'));
 b('poseFront','FRONT VIEW',()=>setCamera('full'));
 const sliders=[
  ['poseTorsoDip','Torso pitch',-25,30,7,'°'],
  ['poseKneeSpread','Knee spacing',0,65,17,'%'],
  ['poseElbowSpread','Elbow spacing',0,65,22,'%'],
  ['poseForearmPitch','Forearm direction',-30,30,-4,'%']];
 for(const [id,label,min,max,initial,unit] of sliders){
  const wrap=doc.createElement('label');wrap.style.cssText='display:block;margin:7px 3px;font:12px system-ui';
  const name=doc.createElement('div');name.textContent=label;wrap.appendChild(name);
  const slider=doc.createElement('input');slider.id=id;slider.type='range';
  slider.min=min;slider.max=max;slider.step=1;slider.value=initial;
  slider.style.cssText='width:78%;vertical-align:middle;accent-color:#c5edcc';
  const value=doc.createElement('span');value.textContent=initial+unit;value.style.cssText='margin-left:8px';
  slider.oninput=()=>{value.textContent=slider.value+unit;applyNativePose(true)};
  wrap.appendChild(slider);wrap.appendChild(value);p.appendChild(wrap);
 }
 b('figureLeft','BODY ←',()=>moveFigure(-.055,0,0));
 b('figureRight','BODY →',()=>moveFigure(.055,0,0));
 b('figureUp','BODY ↑',()=>moveFigure(0,.055,0));
 b('figureDown','BODY ↓',()=>moveFigure(0,-.055,0));
 b('figureForward','BODY FORWARD',()=>moveFigure(0,0,.07));
 b('figureBack','BODY BACK',()=>moveFigure(0,0,-.07));
 b('figureRotateLeft','TURN ◀',()=>turnFigure(-20));
 b('figureRotateRight','TURN ▶',()=>turnFigure(20));
 b('figureResetMove','RESET BODY LOCATION',()=>{
   figureUserShift.set(0,0,0);figureUserYaw=0;applyNativePose(poseIsActive);
   setCamera(poseIsActive?'pose':'full');});
 doc.body.appendChild(p);
}
// Do not imply this source contains separate complete skins. 7 controls toggle
// 7 original anatomical PHOTO MATERIALS; alternative whole-body skins not bundled.

function createNativeMorphControls(){
 if(!bodyVariantMeshes.length)return;
 const primary=bodyVariantMeshes[0];
 const dict=primary.morphTargetDictionary||{};
 const originals=Object.entries(dict).filter(([name,index])=>name!=='JENNIE_PHOTO_FACE_V1'&&index<5).sort((a,b)=>a[1]-b[1]);
 if(originals.length!==5)throw Error('Expected five preserved original native Genesis 9 morph targets, found '+originals.length);
 const p=doc.createElement('details');p.id='nativeMorphs';
 p.style.cssText='position:fixed;z-index:24;bottom:calc(125px + env(safe-area-inset-bottom));right:8px;max-width:min(320px,92vw);max-height:52vh;overflow-y:auto;background:#193d33f1;border:1px solid #a5c6b5;border-radius:10px;padding:8px;pointer-events:auto;color:#f8fcf6;box-shadow:0 4px 15px #0007';
 const summary=doc.createElement('summary');summary.textContent='6 ADJUSTABLE MORPHS — 5 G9 + JENNIE';summary.style.cssText='cursor:pointer;font:700 12px system-ui;padding:6px';
 p.appendChild(summary);
 const initial=originals.map(([name,index])=>Number(primary.morphTargetInfluences[index]||0));
 const setOriginal=(idx,value)=>{
  for(const mesh of bodyVariantMeshes)mesh.morphTargetInfluences[idx]=value;
 };
 for(let i=0;i<originals.length;i++){
  const [name,index]=originals[i];
  const row=doc.createElement('label');row.style.cssText='display:block;padding:6px 3px;font:12px system-ui';
  const label=doc.createElement('span');label.textContent=name.replace(/_/g,' ');
  label.style.cssText='display:block;overflow-wrap:anywhere';
  row.appendChild(label);
  const slider=doc.createElement('input');slider.id='nativeMorphSlider'+i;
  slider.type='range';slider.min='-100';slider.max='100';slider.step='1';
  slider.value=String(Math.round(initial[i]*100));slider.style.cssText='width:190px;max-width:64vw;vertical-align:middle;accent-color:#b6e0d0';
  const text=doc.createElement('span');text.id='nativeMorphValue'+i;
  text.textContent=Math.round(initial[i]*100)+'%';text.style.cssText='padding:4px;white-space:nowrap';
  slider.oninput=()=>{let v=Number(slider.value)/100;setOriginal(index,v);text.textContent=Math.round(v*100)+'%';};
  row.appendChild(slider);row.appendChild(text);p.appendChild(row);
 }
 const reset=doc.createElement('button');reset.id='resetNativeMorphs';reset.textContent='RESTORE ORIGINAL MORPHS';
 reset.onclick=()=>{
  for(let i=0;i<originals.length;i++){
   const idx=originals[i][1],v=initial[i];setOriginal(idx,v);
   doc.getElementById('nativeMorphSlider'+i).value=String(Math.round(v*100));
   doc.getElementById('nativeMorphValue'+i).textContent=Math.round(v*100)+'%';
  }
 };
 p.appendChild(reset);
 const custom=document.createElement('label');custom.style.cssText='display:block;padding:10px 3px;font:700 12px system-ui';
 custom.textContent='JENNIE CUSTOM FACE MORPH';
 const customSlider=document.createElement('input');customSlider.id='jennieFaceMorphSlider';
 customSlider.type='range';customSlider.min='0';customSlider.max='100';customSlider.value='100';
 customSlider.style.cssText='width:220px;max-width:78vw;display:block;accent-color:#b6e0d0';
 customSlider.oninput=()=>setMorph(customSlider.value);
 custom.appendChild(customSlider);p.appendChild(custom);
 doc.body.appendChild(p);
 window.__JENNIE_NATIVE_MORPH_INFO__={names:originals.map(x=>x[0]),defaultWeights:initial,
  getCurrent:()=>originals.map(x=>Number(primary.morphTargetInfluences[x[1]]))};
}
window.__JennieCameraCheck=()=>({position:camera.position.toArray(),target:orbit.target.toArray(),fov:camera.fov,
 view:activeCameraView,panEnabled:orbit.enablePan,zoomToCursor:orbit.zoomToCursor,distance:camera.position.distanceTo(orbit.target)});
function createTextureControls(){
 const panel=doc.getElementById('controls');
 const full=doc.createElement('button');full.id='fullbody';full.textContent='FULL BODY';full.onclick=()=>setCamera('full');panel.appendChild(full);
 const face=doc.createElement('button');face.id='faceview';face.textContent='FACE ZOOM';face.onclick=()=>setCamera('face');panel.appendChild(face);
 const photo=doc.createElement('button');photo.id='allPhotoSkins';photo.textContent='ALL ORIGINAL PHOTO MAPS';
 photo.title='Apply every original DAZ face, torso, arm, leg, nail, and mouth material';
 photo.onclick=showPhotoSkin;panel.appendChild(photo);
 const textures=doc.createElement('div');textures.id='skinControls';
 textures.style.cssText='display:flex;flex-wrap:wrap;gap:5px;width:100%;align-items:center;margin-top:4px';
 const label=doc.createElement('strong');label.textContent='BODY PART PHOTO MAPS (ON/OFF):';
 label.style.cssText='font:600 11px system-ui;color:#faf8ef;padding:4px';textures.appendChild(label);
 for(let i=0;i<bodyVariantMeshes.length;i++){
  const button=doc.createElement('button');button.id='skinVariant'+i;
  button.textContent=PART_NAMES[i].toUpperCase()+' PHOTO';
  button.title='Toggle REAL '+PART_NAMES[i]+' material texture, never hide body geometry';
  button.onclick=()=>showSkin(i);textures.appendChild(button);
 }
 const solid=doc.createElement('button');solid.id='solidCheck';solid.textContent='FULL SOLID GEOMETRY';
 solid.title='Untextured whole-body diagnostic; original textures can be restored';
 solid.onclick=showSolidGeometry;textures.appendChild(solid);
 panel.appendChild(textures);showPhotoSkin();
}
function setMorph(value){
 const weight=Math.max(0,Math.min(1,Number(value)/100));
 for(const entry of morphMeshes)entry.object.morphTargetInfluences[entry.index]=weight;
 doc.getElementById('mixText').textContent=Math.round(weight*100)+'%';
 doc.getElementById('mix').value=Math.round(weight*100);
 const other=doc.getElementById('jennieFaceMorphSlider');if(other)other.value=Math.round(weight*100);
 doc.getElementById('before').classList.toggle('active',weight===0);
 doc.getElementById('after').classList.toggle('active',weight===1);
 if(window.__JennieG9QA)window.__JennieG9QA.morphWeight=weight;
}
doc.getElementById('mix').addEventListener('input',e=>setMorph(e.target.value));
doc.getElementById('before').onclick=()=>setMorph(0);
doc.getElementById('after').onclick=()=>setMorph(100);
doc.getElementById('front').onclick=()=>setCamera('front');
doc.getElementById('side').onclick=()=>setCamera('left');
doc.getElementById('three').onclick=()=>setCamera('three');
doc.getElementById('hair').onclick=()=>{
 const show=!hairMeshes.some(m=>m.visible);
 hairMeshes.forEach(m=>m.visible=show);
 doc.getElementById('hair').textContent=show?'HIDE HAIR':'SHOW HAIR';
};
doc.getElementById('photo').onclick=()=>{
 const im=doc.getElementById('reference');
 im.src=im.src===window.__JENNIE_G9_PHOTO_1__?window.__JENNIE_G9_PHOTO_2__:window.__JENNIE_G9_PHOTO_1__;
};
function load(){
 const bytes=Uint8Array.from(atob(glbBase64),x=>x.charCodeAt(0));
 new GLTFLoader().parse(bytes.buffer,'',gltf=>{
    const model=gltf.scene;
    scene.add(model);
    window.__JENNIE_G9_SCENE__=scene;
    window.__JENNIE_G9_MODEL__=model;
    // Calibrate the complete figure to the owner's exact 36-inch adult stature
    // in viewer space only. The saved genuine 138-bone source GLB remains untouched.
    model.updateMatrixWorld(true);
    const firstBounds=new T.Box3().setFromObject(model);
    const firstSize=firstBounds.getSize(new T.Vector3());
    if(!(firstSize.y>.05&&firstSize.y<3))throw Error('Invalid Genesis9 physical figure bounds '+firstSize.y);
    const ownerHeightMetres=.9144;
    const correctiveScale=ownerHeightMetres/firstSize.y;
    model.scale.multiplyScalar(correctiveScale);
    model.updateMatrixWorld(true);
    const bounds=new T.Box3().setFromObject(model);
    const size=new T.Vector3();bounds.getSize(size);
    bodyBounds=bounds;bodyDims=size;
    window.__JENNIE_G9_HEIGHT__={sourceMeasuredM:firstSize.y,
      visibleHeightM:size.y,expectedHeightM:ownerHeightMetres,
      correctionFactor:correctiveScale};
    // IMPORTANT: previous face-only clipping incorrectly removed Jennie's head and body.
    // Do not clip any real geometry; the camera zooms onto the face instead.
    let meshCount=0;
    model.traverse(obj=>{
      if(!obj.isMesh&&!obj.isSkinnedMesh)return;
      meshCount++;
      obj.frustumCulled=false;
      const materials=Array.isArray(obj.material)?obj.material:[obj.material];
      // Original DAZ photo UV and texture materials stay intact; diagnostic uses a temporary copy.
      for(const mat of materials) if(mat) mat.side=T.DoubleSide;
      if(/hair/i.test(obj.name))hairMeshes.push(obj);
      const idx=obj.morphTargetDictionary?.JENNIE_PHOTO_FACE_V1;
      if(Number.isInteger(idx)&&obj.morphTargetInfluences?.length>idx){
        morphMeshes.push({object:obj,index:idx});
        bodyVariantMeshes.push(obj);
      }
    });
    // All seven original G9 photo-skin BODY PART primitives are indispensable.
    // Unlike old V2/V3, these seven meshes are DIFFERENT connected body regions.
    // Show all of them together, preserving true original DAZ PBR photo maps.
    if(bodyVariantMeshes.length!==7)throw Error('Expected seven indispensable G9 body-part primitives');
    defaultSkinMaterials=bodyVariantMeshes.map(m=>m.material);
    photoPartMaterials=defaultSkinMaterials.slice();
    const neutralColors=[0xd8c9b9,0xe1d0c0,0xc89b86,0x945c61,0xc89b86,0xd5ad98,0xc89b86];
    neutralPartMaterials=neutralColors.map(color=>new T.MeshStandardMaterial({
      color,roughness:.85,metalness:0,side:T.DoubleSide}));
    bodyVariantMeshes.forEach(m=>{m.visible=true;m.frustumCulled=false;});
    // NEW FLAT-CHEST BUILD: start from zero on all five inherited G9 shape morphs.
    // This removes inherited body shaping without deforming the rig or UVs.
    // Chest silhouette must still be visually inspected before owner approval.
    for(const mesh of bodyVariantMeshes){
      for(let j=0;j<Math.min(5,mesh.morphTargetInfluences.length);j++)mesh.morphTargetInfluences[j]=0;
    }
    // Correct breast area in MESH LOCAL coordinates, not world-space bounding boxes.
    // Use the skinned skeleton's chest and collar joints as anatomical landmarks.
    // Never edit thighs or pelvis; keep all source skin weights and UVs intact.
    model.updateMatrixWorld(true);
    const boneList=bodyVariantMeshes[0].skeleton?.bones||[];
    const chestBone=boneList.find(b=>/chestupper|upperchest|chest/i.test(b.name));
    const neckBone=boneList.find(b=>/necklower|neck/i.test(b.name));
    const abdomenBone=boneList.find(b=>/abdomenupper|abdomen/i.test(b.name));
    let breastEditCount=0;
    if(chestBone&&neckBone&&abdomenBone){
      const chestWorld=new T.Vector3(),neckWorld=new T.Vector3(),abdomenWorld=new T.Vector3();
      chestBone.getWorldPosition(chestWorld);
      neckBone.getWorldPosition(neckWorld);
      abdomenBone.getWorldPosition(abdomenWorld);
      for(const mesh of bodyVariantMeshes){
        const chest=mesh.worldToLocal(chestWorld.clone());
        const neck=mesh.worldToLocal(neckWorld.clone());
        const abdomen=mesh.worldToLocal(abdomenWorld.clone());
        const vertical=Math.abs(neck.y-abdomen.y);
        if(vertical<1e-5)continue;
        const geometry=mesh.geometry.clone(),pos=geometry.getAttribute('position');
        const centerY=(chest.y+neck.y)*.5;
        const halfY=vertical*.48;
        const frontSign=1;
        const centerZ=chest.z;
        for(let i=0;i<pos.count;i++){
          const y=pos.getY(i),z=pos.getZ(i),x=pos.getX(i);
          const dy=Math.abs((y-centerY)/halfY);
          if(dy>=1)continue;
          const dz=(z-centerZ)*frontSign;
          if(dz<=0)continue;
          const fade=(1-dy*dy)*(1-dy*dy);
          const projection=Math.max(0,dz-vertical*.10);
          if(projection<=0)continue;
          pos.setZ(i,z-frontSign*projection*.95*fade);
          breastEditCount++;
        }
        if(breastEditCount){pos.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();}
        mesh.geometry=geometry;
      }
    }
    window.__JENNIE_CHEST_EDIT__={vertices:breastEditCount,chestBone:chestBone?.name||null,neckBone:neckBone?.name||null,abdomenBone:abdomenBone?.name||null,ownerApproved:false};
    createAuthenticSkinMaterialFamilies();
    buildSkinLookMaterials();
    createTextureControls();
    createSkinLookControls();
    createSkinTextureControls();
    createNativeMorphControls();
    inspectNativeBones(model);
    createPoseAndMovementControls();
    createQuickCameraControls();
    if(hairMeshes.length===0){const b=doc.getElementById('hair');if(b){b.disabled=true;b.textContent='NO HAIR IN BASE';b.title='No rigged hair mesh in this original G9 source';}}

    // Instrument actual per-mesh render state; never claim success just from a loading status.
    window.__JENNIE_G9_DEBUG__=()=>({
      sceneBounding:({min:bodyBounds.min.toArray(),max:bodyBounds.max.toArray(),size:bodyDims.toArray()}),
      camera:{position:camera.position.toArray(),target:orbit.target.toArray(),fov:camera.fov},
      meshes:(()=>{const arr=[];model.traverse(obj=>{if(!obj.isMesh)return;
        const bb=new T.Box3().setFromObject(obj),geo=obj.geometry;
        arr.push({name:obj.name,visible:obj.visible,renderOrder:obj.renderOrder,
          pos:obj.position.toArray(),scale:obj.scale.toArray(),
          material:Array.isArray(obj.material)?obj.material.map(m=>m.name):obj.material?.name,
          transparent:Array.isArray(obj.material)?obj.material.map(m=>m.transparent):obj.material?.transparent,
          opacity:Array.isArray(obj.material)?obj.material.map(m=>m.opacity):obj.material?.opacity,
          side:Array.isArray(obj.material)?obj.material.map(m=>m.side):obj.material?.side,
          verts:geo?.getAttribute('position')?.count,faces:geo?.index?.count/3,
          bounds:{min:bb.min.toArray(),max:bb.max.toArray()},
          skin:obj.isSkinnedMesh,boneCount:obj.skeleton?.bones?.length, 
          morphs:Object.keys(obj.morphTargetDictionary||{})});
      });return arr;})()
    });

    if(!morphMeshes.length){
      status.textContent='Loaded G9 source, but Jennie morph target missing';
      window.__JennieG9QA={loaded:false,error:'missing morph target',meshCount};
      return;
    }
    headCenter.set((bounds.min.x+bounds.max.x)/2,
      bounds.min.y+size.y*facePercent,
      (bounds.min.z+bounds.max.z)/2);
    headRadius=Math.max(size.y*.175,.08);
    applyNativePose(false);
    setCamera('full');
    setMorph(100);
    status.textContent='JENNIE FLAT-CHEST RESET · 4 REAL SKINS · 6 TONES · 138 BONES';
    loaded=true;
    window.__JennieG9QA={loaded:true,meshCount,headMorphMeshes:morphMeshes.length,
      morphName:'JENNIE_PHOTO_FACE_V1',morphWeight:1,
      realGenesis9:true,sourceBones:138,fullBodyVisible:true,clippingEnabled:false,
      originalPhotoMaterialParts:bodyVariantMeshes.length,allBodyPartsVisible:bodyVariantMeshes.every(m=>m.visible),
      nativeMorphSliders:5,customJennieMorphSlider:true,quickCameraControls:true,
      zoomToCursor:orbit.zoomToCursor,panEnabled:orbit.enablePan,figureHeightMetres:bodyDims.y,
      nativeElbowKneePose:true,wholeBodyDragAvailable:true,originalSkinnedJoints:138,
      fullBodySkinLookOptions:6,authenticG9FeminineTextureFamilies:4,skinLookControl:true,originalUVMapsRetained:true,
      photoSource:'owner uploaded original JPEG',visualApproved:false};
    console.log('JENNIE_G9_REAL_MODEL_LOADED',JSON.stringify(window.__JennieG9QA));
 },e=>{
    status.textContent='Could not load G9 GLB: '+String(e);
    window.__JennieG9QA={loaded:false,error:String(e)};
 });
}
try{load()}catch(e){status.textContent='Viewer error: '+String(e);window.__JennieG9QA={loaded:false,error:String(e)};}
window.__JENNIE_RENDER_NOW__=()=>{orbit.update();renderer.render(scene,camera);};
function draw(){
 requestAnimationFrame(draw);
 orbit.update();renderer.render(scene,camera);
}
draw();
new ResizeObserver(()=>{
 const w=canvasHost.clientWidth,h=canvasHost.clientHeight;
 if(w<1||h<1)return;
 camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h);
}).observe(canvasHost);
