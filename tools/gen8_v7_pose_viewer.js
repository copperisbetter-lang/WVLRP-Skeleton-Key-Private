import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

(async function () {
  const canvas=document.getElementById('stage');
  const msg=document.getElementById('status');
  const progress=document.getElementById('loading');
  let renderer, scene, camera, controls, figure, box, center, height, dist=2.7, spinning=false;
  let frontSign=1;
  function setText(t) { msg.textContent=t; }
  const btns=['full','face','front','side','back','spin','reset'];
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
    if(!gltf.animations?.length)throw Error('V7 real DAZ pose-gallery keyframes missing from GLB');
    const poseLabels=[
      'Original V6 Rest Pose',
      'Base Pose Kneeling A','Base Pose Kneeling B','Base Pose Kneeling C',
      'Base Pose Laying A','Base Pose Laying B','Base Pose Laying C',
      'Base Pose Leaning A',
      'Base Pose Sitting A','Base Pose Sitting B','Base Pose Sitting C',
      'Base Pose Standing A','Base Pose Standing B','Base Pose Standing C',
      'Base Pose Walking A','Base Pose Walking B'
    ];
    // This animation timeline stores 16 static DSON poses, not a fabricated walk cycle.
    const mixer=new THREE.AnimationMixer(figure);
    const clip=gltf.animations[0];
    const action=mixer.clipAction(clip);
    action.setLoop(THREE.LoopOnce,1);
    action.clampWhenFinished=true;
    action.play();
    const poseRow=document.createElement('div');
    poseRow.style.cssText='display:flex;align-items:center;gap:8px;padding:8px 12px;background:#142b40';
    const label=document.createElement('label');
    label.htmlFor='pose';label.textContent='Real DAZ pose:';
    label.style.cssText='font-size:13px;white-space:nowrap;font-weight:600';
    const pick=document.createElement('select');
    pick.id='pose';
    pick.style.cssText='min-width:0;flex:1;height:42px;background:#29435f;color:#fff;font-size:14px;border:1px solid #718aa7;border-radius:7px;padding:4px';
    poseLabels.forEach((name,i)=>{const opt=document.createElement('option');opt.value=String(i);opt.textContent=name.replace('Base Pose ','');pick.appendChild(opt);});
    poseRow.append(label,pick);
    document.querySelector('header').after(poseRow);
    function setPose(index){
      const i=Number(index);
      if(!Number.isInteger(i)||i<0||i>=poseLabels.length)return;
      const t=Math.min(clip.duration,(1+i*20)/30+0.002);
      mixer.setTime(t);
      mixer.update(0);
      figure.updateMatrixWorld(true);
      box=new THREE.Box3().setFromObject(figure);
      center=box.getCenter(new THREE.Vector3());
      const sz=box.getSize(new THREE.Vector3());
      height=sz.y;
      dist=Math.max(sz.y*2.0,sz.x*1.9,2.6);
      aim(0,'full');
      pick.value=String(i);
      setText('V7: '+poseLabels[i]+' — original DAZ single-frame preset, not a moving animation.');
    }
    pick.onchange=()=>setPose(pick.value);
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
        // DAZ reclining/sitting poses shift the whole-body bounding box away from the face.
        // Focus on the actual animated native HEAD BONE instead of the box centroid.
        const headBone=figure.getObjectByName('head');
        if(headBone){
          headBone.updateWorldMatrix(true,false);
          target=headBone.getWorldPosition(new THREE.Vector3());
          target.y+=0.07;
        }else{
          target=new THREE.Vector3(center.x,box.min.y+height*0.89,center.z);
        }
        radius=Math.max(height*0.52,0.72);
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
    setPose(0);
    progress.hidden=true;
    setText('Genesis 8 V7 loaded: choose a real DAZ static pose • rotate with finger • pinch to zoom.');
    function draw() {requestAnimationFrame(draw);controls.update();renderer.render(scene,camera);}
    draw();
  } catch(err){
    progress.hidden=true;
    setText('Viewer error: '+(err&&err.message?err.message:String(err)));
    document.getElementById('help').hidden=false;
  }
})();