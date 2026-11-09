import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

(async function () {
  const canvas=document.getElementById('stage');
  const msg=document.getElementById('status');
  const progress=document.getElementById('loading');
  let renderer, scene, camera, controls, figure, box, center, height, dist=2.7, spinning=false;
  let frontSign=1;
  let mixer,clip,walkAction,playing=false,headBone,hipBone,clock,trackedHip=new THREE.Vector3(),followCamera=true;
  let playbackSpeed=1;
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
    if (!gltf.animations?.length)throw Error('No real walking animation in V15 GLB');
    clip=gltf.animations[0];
    if(clip.tracks.length<30||clip.duration<1.5)throw Error('V15 GLB motion keyframes invalid');
    mixer=new THREE.AnimationMixer(figure);
    walkAction=mixer.clipAction(clip);
    walkAction.clampWhenFinished=true;
    walkAction.setLoop(THREE.LoopOnce,1);
    walkAction.play();
    playing=true;
    headBone=figure.getObjectByName('head');
    hipBone=figure.getObjectByName('hip');
    clock=new THREE.Clock();
    mixer.setTime(1/30);
    figure.updateMatrixWorld(true);
    if (hipBone)trackedHip.copy(hipBone.getWorldPosition(new THREE.Vector3()));
    const toolsbar=document.querySelector('.toolbar');
    const playback=document.createElement('div');
    playback.style.cssText='display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:8px;background:#152335;border-top:1px solid #36465a';
    const play=document.createElement('button');
    play.id='play';play.textContent='⏸ Pause';
    play.style.cssText='flex:1 1 100px';
    const replay=document.createElement('button');
    replay.id='replay';replay.textContent='↺ Replay';
    replay.style.cssText='flex:1 1 100px';
    const follow=document.createElement('button');
    follow.id='follow';follow.textContent='Follow: ON';
    follow.style.cssText='flex:1 1 100px';
    const speed=document.createElement('select');
    speed.id='speed';
    speed.style.cssText='flex:1 1 90px;height:41px;color:#fff;background:#29435f;border:1px solid #57708c;border-radius:8px;padding:5px';
    for (const x of [0.5,0.75,1,1.25,1.5]){
       const opt=document.createElement('option');opt.value=String(x);opt.textContent=x+'× speed';
       speed.appendChild(opt);
    }
    speed.value='1';
    playback.append(play,replay,follow,speed);
    toolsbar.before(playback);
    play.onclick=()=>{
      playing=!playing;
      walkAction.paused=!playing;
      if(playing && walkAction.time>=clip.duration-0.05){
         walkAction.reset().play();mixer.setTime(1/30);
         figure.updateMatrixWorld(true);
         if(hipBone)trackedHip.copy(hipBone.getWorldPosition(new THREE.Vector3()));
      }
      play.textContent=playing?'⏸ Pause':'▶ Play';
    };
    replay.onclick=()=>{
      walkAction.reset().play();mixer.setTime(1/30);playing=true;
      walkAction.paused=false;play.textContent='⏸ Pause';
      figure.updateMatrixWorld(true);
      if(hipBone)trackedHip.copy(hipBone.getWorldPosition(new THREE.Vector3()));
      aim(0,'full');
    };
    follow.onclick=()=>{
      followCamera=!followCamera;
      follow.textContent=followCamera?'Follow: ON':'Follow: OFF';
      follow.setAttribute('aria-pressed',String(followCamera));
      if(hipBone)trackedHip.copy(hipBone.getWorldPosition(new THREE.Vector3()));
    };
    speed.onchange=()=>{playbackSpeed=Number(speed.value)||1;};
    mixer.addEventListener('finished',()=>{
       playing=false;play.textContent='▶ Play';
       setText('Baby Ruth finished her walk — tap Replay to watch again.');
    });
    window.__V15WalkDiagnostic=()=>({
      animationChannels:clip.tracks.length,
      durationSeconds:clip.duration,
      timeSeconds:walkAction.time,
      hipWorld:hipBone?hipBone.getWorldPosition(new THREE.Vector3()).toArray():null,
      playing
    });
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
    // Fit the WHOLE figure at the Samsung's actual narrow canvas aspect ratio.
    // Old hard-coded distance cropped head and feet on Ruth's phone.
    const aspect=Math.max(0.35,canvas.clientWidth/Math.max(canvas.clientHeight,1));
    const fov=Math.tan(THREE.MathUtils.degToRad(camera.fov)/2);
    dist=Math.max(size.y/(2*fov)*1.30, size.x/(2*fov*aspect)*1.28,2.95);
    function aim(angle=0,mode='full') {
      controls.autoRotate=false;spinning=false;setActive('spin',false);
      let target;
      let radius;
      if(mode==='face') {
        target=headBone?headBone.getWorldPosition(new THREE.Vector3()):new THREE.Vector3(center.x,box.min.y+height*0.89,center.z);
        target.y+=0.07;
        radius=Math.max(height*0.52,0.68);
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
    setText('Baby Ruth V15 — world-space stance contact walking test. Autoplay running. Drag to rotate • pinch to zoom.');
    function draw(){
      requestAnimationFrame(draw);
      const dt=Math.min(clock.getDelta(),0.08);
      if(playing)mixer.update(dt*playbackSpeed);
      if(followCamera&&hipBone){
        figure.updateMatrixWorld(true);
        const now=hipBone.getWorldPosition(new THREE.Vector3());
        const delta=now.clone().sub(trackedHip);
        delta.y=0;
        camera.position.add(delta);
        controls.target.add(delta);
        trackedHip.copy(now);
      }
      controls.update();
      renderer.render(scene,camera);
    }
    draw();
  } catch(err){
    progress.hidden=true;
    setText('Viewer error: '+(err&&err.message?err.message:String(err)));
    document.getElementById('help').hidden=false;
  }
})();