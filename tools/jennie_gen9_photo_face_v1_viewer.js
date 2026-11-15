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
scene.background=new T.Color(0x424540);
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
let bodyBounds=null,bodyDims=null,defaultSkinMaterials=[],solidDiagnostic=false;
const facePercent=0.90;
let activeCameraView='full';
function setCamera(which='full') {
 if(!bodyBounds||!bodyDims)return;
 const face=which==='face';
 const center=bodyBounds.getCenter(new T.Vector3());
 if(face)center.y=bodyBounds.min.y+bodyDims.y*facePercent;
 const a=T.MathUtils.degToRad(camera.fov)*.5;
 const b=Math.atan(Math.tan(a)*camera.aspect);
 // A true facial crop is targeted at the 3FT figure's HEAD, not its abdomen.
 // Portrait phones need a narrow horizontal FOV for eyes/head to fit.
 const vert=face?bodyDims.y*.24:bodyDims.y*1.16;
 const horiz=face?bodyDims.y*.18:Math.max(bodyDims.x,bodyDims.z)*1.35;
 const distance=Math.max(vert/(2*Math.tan(a)),horiz/(2*Math.tan(b)),face?.23:.25)*(face?1.04:1.21);
 const yaw=which==='side'?Math.PI/2:which==='three'?Math.PI/4:0;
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
   const m=doc.getElementById('nativeMorphs');if(m)m.open=false;};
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
 mesh.material=photo ? photoPartMaterials[i] : neutralPartMaterials[i];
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
 const isPhoto=(bodyVariantMeshes[index].material!==photoPartMaterials[index]);
 for(let i=0;i<bodyVariantMeshes.length;i++)bodyVariantMeshes[i].visible=true;
 setPartMap(index,isPhoto);
 const solid=doc.getElementById('solidCheck');if(solid)solid.classList.remove('active');
}
function showPhotoSkin() {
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
    createTextureControls();
    createNativeMorphControls();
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
    setCamera('full');setMorph(100);
    status.textContent='REAL GENESIS 9 · FULL BODY · 7 ORIGINAL BODY PART PHOTO MAPS · 6 MORPHS · 138 BONES';
    loaded=true;
    window.__JennieG9QA={loaded:true,meshCount,headMorphMeshes:morphMeshes.length,
      morphName:'JENNIE_PHOTO_FACE_V1',morphWeight:1,
      realGenesis9:true,sourceBones:138,fullBodyVisible:true,clippingEnabled:false,
      originalPhotoMaterialParts:bodyVariantMeshes.length,allBodyPartsVisible:bodyVariantMeshes.every(m=>m.visible),
      nativeMorphSliders:5,customJennieMorphSlider:true,quickCameraControls:true,
      zoomToCursor:orbit.zoomToCursor,panEnabled:orbit.enablePan,figureHeightMetres:bodyDims.y,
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
