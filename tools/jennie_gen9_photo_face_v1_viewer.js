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
renderer.localClippingEnabled=true;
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
orbit.enablePan=false;
orbit.minDistance=.12;
orbit.maxDistance=4;
let headCenter=new T.Vector3(0,1.67,.04);
let headRadius=.18;
let morphMeshes=[];
let bodyVariantMeshes=[];
let hairMeshes=[];
let loaded=false;
function setCamera(which='front'){
 let offset;
 if(which==='left')offset=new T.Vector3(headRadius*2.3,.00,headRadius*.23);
 else if(which==='three')offset=new T.Vector3(headRadius*1.1,.03,headRadius*2.4);
 else offset=new T.Vector3(.015,.03,headRadius*2.8);
 camera.position.copy(headCenter).add(offset);
 orbit.target.copy(headCenter);
 camera.lookAt(headCenter);orbit.update();
}
function setMorph(value){
 const weight=Math.max(0,Math.min(1,Number(value)/100));
 for(const entry of morphMeshes)entry.object.morphTargetInfluences[entry.index]=weight;
 doc.getElementById('mixText').textContent=Math.round(weight*100)+'%';
 doc.getElementById('mix').value=Math.round(weight*100);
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
    const bounds=new T.Box3().setFromObject(model);
    const size=new T.Vector3();bounds.getSize(size);
    // The figure remains 3D and rigged, but show head only to keep this
    // a focused face-morph QA viewer, not a full-body figure.
    const cutY=bounds.min.y+size.y*.823;
    const headClip=new T.Plane(new T.Vector3(0,1,0),-cutY);
    let meshCount=0;
    model.traverse(obj=>{
      if(!obj.isMesh&&!obj.isSkinnedMesh)return;
      meshCount++;
      obj.frustumCulled=false;
      const materials=Array.isArray(obj.material)?obj.material:[obj.material];
      const clipped=materials.map(mat=>{const c=mat.clone();c.clippingPlanes=[headClip];c.clipShadows=true;c.side=T.DoubleSide;return c;});
      obj.material=Array.isArray(obj.material)?clipped:clipped[0];
      if(/hair/i.test(obj.name))hairMeshes.push(obj);
      const idx=obj.morphTargetDictionary?.JENNIE_PHOTO_FACE_V1;
      if(Number.isInteger(idx)&&obj.morphTargetInfluences?.length>idx){
        morphMeshes.push({object:obj,index:idx});
        bodyVariantMeshes.push(obj);
      }
    });
    // The original G9 source ships as 7 overlapping photo-skin material
    // variants; never draw all 7 on top of each other (z-fighting).
    bodyVariantMeshes.forEach((m,i)=>{m.visible=(i===0);});
    if(!morphMeshes.length){
      status.textContent='Loaded G9 source, but Jennie morph target missing';
      window.__JennieG9QA={loaded:false,error:'missing morph target',meshCount};
      return;
    }
    headCenter.set((bounds.min.x+bounds.max.x)/2,
      bounds.min.y+size.y*.924,
      bounds.min.z+size.z*.65);
    headRadius=Math.max(size.y*.175,.08);
    setCamera('front');setMorph(100);
    status.textContent='REAL GENESIS 9 · '+morphMeshes.length+' head/body material variants · 138-bone rig';
    loaded=true;
    window.__JennieG9QA={loaded:true,meshCount,headMorphMeshes:morphMeshes.length,
      morphName:'JENNIE_PHOTO_FACE_V1',morphWeight:1,
      realGenesis9:true,sourceBones:138,photoSource:'owner uploaded original JPEG',visualApproved:false};
    console.log('JENNIE_G9_REAL_MODEL_LOADED',JSON.stringify(window.__JennieG9QA));
 },e=>{
    status.textContent='Could not load G9 GLB: '+String(e);
    window.__JennieG9QA={loaded:false,error:String(e)};
 });
}
try{load()}catch(e){status.textContent='Viewer error: '+String(e);window.__JennieG9QA={loaded:false,error:String(e)};}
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
