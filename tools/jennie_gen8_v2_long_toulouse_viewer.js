import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

(async function () {
  const canvas=document.getElementById('stage');
  const msg=document.getElementById('status');
  const progress=document.getElementById('loading');
  let renderer, scene, camera, controls, figure, box, center, height, dist=2.7, spinning=false;
  let outfitVisible=false, garmentRoots=[], fitMorphs=[], softFaceMorphs=[], realHairMeshes=[];
  function setText(t) { msg.textContent=t; }
  const btns=['full','face','front','side','back','spin','reset','outfit'];
  const ui=(id)=>document.getElementById(id);
  function setActive(id,active){const b=ui(id);if(b)b.setAttribute('aria-pressed',String(Boolean(active)));}
  function setButtons(disabled){for(const id of btns){const el=ui(id);if(el)el.disabled=disabled;}}
  setButtons(true);
  try {
    const modelText=ui('glbData').textContent.replace(/\s/g,'');
    const raw=atob(modelText);
    let bytes=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
    ui('glbData').remove(); 
    if(!THREE.WebGLRenderer)throw Error('3D renderer unavailable');
    renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'high-performance'});
    renderer.outputColorSpace=THREE.SRGBColorSpace;
    renderer.toneMapping=THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure=1.15;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.65));
    scene=new THREE.Scene();
    scene.background=new THREE.Color(0x172231);
    scene.add(new THREE.HemisphereLight(0xffffff,0xb0b7c4,2.1));
    const light=new THREE.DirectionalLight(0xffffff,2.15);
    light.position.set(-1.8,3.5,4);
    scene.add(light);
    const sideLight=new THREE.DirectionalLight(0xe5f2ff,1.1);
    sideLight.position.set(3,2,-2.4);
    scene.add(sideLight);
    const fill=new THREE.DirectionalLight(0xffeeec,0.3);
    fill.position.set(-3,1,-3);
    scene.add(fill);
    camera=new THREE.PerspectiveCamera(36,1,0.01,150);
    controls=new OrbitControls(camera,canvas);
    controls.enableDamping=true;
    controls.dampingFactor=0.075;
    controls.minDistance=0.15;
    controls.maxDistance=8;
    controls.enablePan=true;
    controls.screenSpacePanning=true;
    controls.rotateSpeed=0.8;
    controls.zoomSpeed=0.8;
    // No external URL requests: this model and Three.js are fully embedded.
    const gltf=await new GLTFLoader().parseAsync(bytes.buffer,'');
    figure=gltf.scene;
    scene.add(figure);
    figure.traverse(o=>{
      if(o.isMesh) {
        o.frustumCulled=false;
        if(o.material){
          const mat=Array.isArray(o.material)?o.material:[o.material];
          mat.forEach(m=>{
            if('side' in m)m.side=THREE.DoubleSide;
            if('roughness' in m && m.roughness<0.06)m.roughness=0.08;
            m.needsUpdate=true;
          });
        }
      }
    });
    // The source GLB contains the REAL independent DAZ Basic Wear garments and
    // small individual freckle meshes. None is deleted or baked into the skin.
    // Adult anatomy inspection defaults BOTH to hidden; buttons toggle them.
    figure.traverse(o=>{
      const name=String(o.name||'');
      if(name.startsWith('JennieOutfit_Authentic_DAZ_BasicWear_'))
        garmentRoots.push(o);
      if(name.startsWith('JennieV2Hair_RealDAZ_Toulouse_LowerBack_35228'))
        realHairMeshes.push(o);
      if(name.startsWith('JennieFreckles_'))
        throw Error('V5 must not contain old artificial freckle geometry');
      if(o.isMesh && o.morphTargetDictionary && o.morphTargetInfluences){
        for(const [key,index] of Object.entries(o.morphTargetDictionary)){
          if(key.includes('JennieTankTopFit'))fitMorphs.push({mesh:o,index});
          if(key.includes('JennieAdult_SoftFaceBase'))softFaceMorphs.push({mesh:o,index});
        }
      }
    });
    if(garmentRoots.length<2)
      throw Error('Expected separate genuine DAZ TankTop and Shorts meshes were not found');
    if(realHairMeshes.length<1)
      throw Error('Authentic original DAZ Toulouse hair figure object not found');
    if(softFaceMorphs.length<1)
      throw Error('Authentic adjustable Jennie adult soft-face shape-key missing');
    function updateFace(next){
      const strength=Math.max(0,Math.min(1,Number(next)/100));
      for(const {mesh,index} of softFaceMorphs)
        mesh.morphTargetInfluences[index]=strength;
      ui('faceStrengthValue').textContent=Math.round(strength*100)+'%';
      document.body.dataset.softFace=Math.round(strength*100).toString();
      document.body.dataset.softFaceMorphMeshes=String(softFaceMorphs.length);
    }
    updateFace(100);
    ui('faceStrength').addEventListener('input',e=>updateFace(e.target.value));
    ui('faceStrength').disabled=false;
    document.body.dataset.originalHairMeshes=String(realHairMeshes.length);
    document.body.dataset.authenticToulouse='true';

    function updateLook(){
      for(const o of garmentRoots)o.visible=outfitVisible;
      // Restore the original G8 adult body profile when the outfit is hidden.
      for(const {mesh,index} of fitMorphs)mesh.morphTargetInfluences[index]=outfitVisible?1:0;
      ui('outfit').textContent=outfitVisible?'Outfit: On':'Outfit: Off';
      setActive('outfit',outfitVisible);
      document.body.dataset.outfit=outfitVisible?'on':'off';
      document.body.dataset.outfitMeshes=String(garmentRoots.length);
      document.body.dataset.fitMorphs=String(fitMorphs.length);
    }
    updateLook();
    ui('outfit').onclick=()=>{outfitVisible=!outfitVisible;updateLook();};
    box=new THREE.Box3().setFromObject(figure);
    if(box.isEmpty())throw Error('3D model has no visible geometry');
    center=box.getCenter(new THREE.Vector3());
    const size=box.getSize(new THREE.Vector3());
    height=size.y;
    dist=Math.max(size.y*1.52,size.x*1.8,2.3);
    function aim(angle=0,mode='full') {
      controls.autoRotate=false;spinning=false;setActive('spin',false);
      let target;
      let radius;
      if(mode==='face') {
        target=new THREE.Vector3(center.x,box.min.y+height*0.91,center.z);
        radius=Math.max(height*0.56,0.62);
      } else {
        target=center.clone();
        radius=dist;
      }
      controls.target.copy(target);
      camera.position.set(target.x+radius*Math.sin(angle),target.y+height*(mode==='face'?0.012:0.022),target.z+radius*Math.cos(angle));
      camera.near=0.009;camera.far=100;camera.updateProjectionMatrix();
      controls.update();
    }
    ui('full').onclick=()=>aim(0,'full');
    ui('front').onclick=()=>aim(0,'full');
    ui('face').onclick=()=>aim(0,'face');
    ui('side').onclick=()=>aim(Math.PI/2,'full');
    ui('back').onclick=()=>aim(Math.PI,'full');
    ui('reset').onclick=()=>aim(0,'full');
    ui('spin').onclick=()=>{
      spinning=!spinning;controls.autoRotate=spinning;controls.autoRotateSpeed=1.15;
      setActive('spin',spinning);
    };
    ui('fullscreen').onclick=()=>{
      const target=document.getElementById('viewerArea');
      if(document.fullscreenElement)document.exitFullscreen?.();
      else target.requestFullscreen?.().catch(()=>{});
    };
    ui('background').onclick=()=>{
      const dark=scene.background.getHex()===0x172231;
      scene.background.setHex(dark?0x808b98:0x172231);
    };
    function resize(){
      const w=Math.max(1,canvas.clientWidth),h=Math.max(1,canvas.clientHeight);
      renderer.setSize(w,h,false);
      camera.aspect=w/h;
      camera.updateProjectionMatrix();
    }
    window.addEventListener('resize',resize,{passive:true});
    aim(0,'full');resize();setButtons(false);
    progress.hidden=true;
    setText('Jennie Genesis 8 V2 long hair loaded. Genuine DAZ Toulouse Hair lengthened to lower back, no bangs, and softer adult face. Outfit off; drag to rotate.');
    function draw() {requestAnimationFrame(draw);controls.update();renderer.render(scene,camera);}
    draw();
  } catch(err){
    progress.hidden=true;
    setText('Viewer error: '+(err&&err.message?err.message:String(err)));
    document.getElementById('help').hidden=false;
  }
})();