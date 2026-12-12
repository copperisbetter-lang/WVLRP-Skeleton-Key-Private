import {mountWardrobeUpload} from './wardrobe-upload.mjs?v=2';
import {createWardrobeSwapper} from './wardrobe-swap.mjs?v=1';
import {applyCharacterOutfit,mountCharacterEditor} from './character-editor.mjs?v=roles1';
import {mountOwnerConsole} from './owner-console.mjs?v=outfit-swap1';
const AVATARS={
 male:{file:'man.glb',height:1.79,origin:0,idle:'Idle',walk:'Walk',run:'Run'},
 yan:{file:'yan-private.glb',height:1.80,origin:0,idle:'Stand',walk:'Walk',run:'Run'},
 jess:{file:'jess.glb',height:1.70,origin:0,idle:'Stand / Idle',walk:'Beverly_Shoreline_Walk'},
 jan:{file:'woman.glb',height:1.70,origin:0,idle:'Stand / Idle',walk:'Beverly_Shoreline_Walk'},
 female:{file:'woman.glb',height:1.70,origin:0,idle:'Stand / Idle',walk:'Beverly_Shoreline_Walk'},
};
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
export function followCamera(player,yaw,pitch,terrain){
 const sx=Math.sin(yaw),cz=Math.cos(yaw),side=.60;
 const dist=3.25;
 const x=player.x-sx*dist+cz*side,z=player.z+cz*dist+sx*side;
 const wanted=player.y+2.14+clamp(-pitch,-.7,.95)*1.35;
 const y=Math.max(wanted,terrain(x,z)+.55);
 return {x,y,z,tx:player.x+sx*2,tz:player.z-cz*2,ty:player.y+1.30+clamp(pitch,-1,1)*2.0};
}
export function mountPlayerAvatar({T,scene,loader,controls,physics,enabled=true,ownerActions={},onOwnerSettings}){
 const status={state:'guest',visible:false,avatar:null,pose:'idle'};
 const arriving=new URLSearchParams(location.search).get('wardrobe');
 if(!enabled)return {step(){},status};
 const settings=document.createElement('div');settings.className='player-account';settings.hidden=true;
 const name=document.createElement('span');name.textContent='';
 const cameraButton=document.createElement('button');cameraButton.type='button';cameraButton.textContent='View: character';
 const exit=document.createElement('button');exit.type='button';exit.textContent='Sign out';
 const signIn=document.createElement('a');signIn.href='/signin';signIn.textContent='Sign in / Create account';
 settings.append(name,cameraButton,exit,signIn);controls.prepend(settings);
 const root=new T.Group();root.name='Signed-in player';root.visible=false;scene.add(root);
 let third=true, model,mixer,actions={},current=null,last=null,motionYaw=null,preview=null,wardrobeUI=null;
 cameraButton.onclick=()=>{third=!third;cameraButton.textContent=third?'View: character':'View: first person';cameraButton.setAttribute('aria-pressed',String(third));};
 cameraButton.setAttribute('aria-pressed','true');
 exit.onclick=async()=>{
  exit.disabled=true;
  try{const r=await fetch('/api/logout',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
   if(!r.ok)throw Error('Sign-out unavailable');location.assign('/signin');
  }catch{exit.disabled=false;exit.textContent='Retry sign out';}
 };
 const openGuest=()=>{
  status.state='guest';settings.hidden=false;cameraButton.hidden=true;exit.hidden=true;signIn.hidden=false;
  if(arriving==='upload'||arriving==='stored'){
   signIn.href='/signin?destination=lake&wardrobe='+arriving;
   signIn.textContent='Sign in to open your wardrobe';
   const container=controls.closest('details');if(container)container.open=true;
  }
 };
 async function load(){
  try{
   const response=await fetch('/api/session',{cache:'no-store'});
   if(!response.ok){openGuest();return;}
   const {profile}=await response.json();
   if(!profile||!Object.hasOwn(AVATARS,profile.avatar)){openGuest();return;}
   const spec=AVATARS[profile.avatar];
   status.role=profile.role??'player';
   if(profile.role==='master')mountOwnerConsole({controls,profile,actions:{...ownerActions,openWardrobe:()=>{
    if(!wardrobeUI?.root)return false;
    const consoleBox=controls.closest('details');if(consoleBox)consoleBox.open=true;
    wardrobeUI.open('stored');return true;
   }},onSettings:onOwnerSettings});
   status.state='loading';status.avatar=profile.avatar;
   settings.hidden=false;name.textContent=profile.username;cameraButton.disabled=true;signIn.hidden=true;
   const gltf=await loader.loadAsync(new URL('./player-avatars/'+spec.file+'?v=starter1',import.meta.url).href);
   model=gltf.scene;model.rotation.y=spec.origin;
   const box=new T.Box3().setFromObject(model,true), h=box.max.y-box.min.y;
   if(!Number.isFinite(h)||h<.2)throw new Error('Player model has invalid bounds');
   const factor=spec.height/h, center=box.getCenter(new T.Vector3());
   model.scale.multiplyScalar(factor);model.position.set(-center.x*factor,-box.min.y*factor,-center.z*factor);
   model.traverse(o=>{if(o.isMesh){o.castShadow=false;o.receiveShadow=false;}});
   root.add(model);
   mixer=new T.AnimationMixer(model);
   actions=Object.fromEntries(['idle','walk','run'].filter(k=>spec[k]).flatMap(k=>{
    const clip=gltf.animations.find(a=>a.name===spec[k]);
    return clip?[[k,mixer.clipAction(clip)]]:[];
   }));
   status.state='ready';status.clips=Object.keys(actions);cameraButton.disabled=false;
   if(profile.canEditCharacter){
    const swap=createWardrobeSwapper({T,root,model,loader,avatar:profile.avatar});
    wardrobeUI=mountWardrobeUpload({controls:settings,profile,onEquip:swap,mode:profile.role==='master'?'game':'editor'});
    if(arriving==='upload'||arriving==='stored')wardrobeUI?.open(arriving,{focus:false});
   }
   if(profile.canEditCharacter){
    const setOutfit=outfit=>{applyCharacterOutfit(model,outfit,{additionalGarments:profile.avatar==='yan'?{'yan slate linen tunic':'primary','yan dark indigo denim trousers':'secondary','yan trail flats waxed canvas':'footwear','yan trail flats rubber tread':'accent','yan trail flats collar trim':'accent'}:profile.avatar==='jess'?{'bev approved swimwear opaque navy liner':'primary','bev approved usa swimwear blue straps':'accent','bev approved swimwear opaque red trim':'accent'}:{}});status.outfit=outfit;};
    setOutfit(profile.outfit??'original');
    mountCharacterEditor({controls:settings,profile,clips:Object.keys(actions),
     onOpen:()=>{status.editing=true;},
     onPreview:({outfit,animation})=>{setOutfit(outfit);preview=animation;},
     onClose:()=>{preview=null;status.editing=false;},
     onSaved:data=>setOutfit(data.outfit),
    });
   }
  }catch{
   if(status.avatar){name.textContent+=' · character unavailable';cameraButton.disabled=true;status.state='asset-error';}
   else openGuest();
  }
 }
 void load();
 function step({player,yaw,pitch,walking,dt,camera,focus=false}){
  const editing=status.editing===true&&player.mode==='walk'&&!player.cave;
  const canShow=status.state==='ready'&&walking&&(editing||third&&!focus)&&player.mode==='walk'&&!player.cave;
  root.visible=canShow;status.visible=canShow;
  if(!canShow){last=null;motionYaw=null;return;}
  const dx=last?player.x-last.x:0,dz=last?player.z-last.z:0;
  const distance=Math.hypot(dx,dz);
  const speed=dt>.001&&distance<.65?distance/dt:0;
  const desired=!editing&&speed>.12?Math.atan2(dx,dz):Math.PI-yaw;
  if(motionYaw===null)motionYaw=desired;
  const a=desired-motionYaw;motionYaw+=Math.atan2(Math.sin(a),Math.cos(a))*(1-Math.exp(-12*dt));
  root.rotation.y=motionYaw;
  root.position.set(player.x,player.y+.015,player.z);
  last={x:player.x,z:player.z};
  const next=editing?(actions[preview]?preview:'idle'):speed>3.55&&actions.run?'run':speed>.12&&actions.walk?'walk':'idle';
  if(current!==next){
   if(current!==null)actions[current]?.fadeOut(.16);
   actions[next]?.reset().fadeIn(.16).play();
   current=next;status.pose=next;
  }
  if(actions.walk)actions.walk.timeScale=editing?1:clamp(speed/(['female','jan','jess'].includes(status.avatar)?2.15:2.3),.56,1.65);
  mixer?.update(dt);
  if(editing){
   const x=player.x+Math.sin(motionYaw)*2.65,z=player.z+Math.cos(motionYaw)*2.65;
   camera.position.set(x,Math.max(player.y+1.36,physics.ground(x,z)+.55),z);
   camera.lookAt(player.x,player.y+.94,player.z);return;
  }
  const pos=followCamera(player,yaw,pitch,physics.ground);
  camera.position.set(pos.x,pos.y,pos.z);camera.lookAt(pos.tx,pos.ty,pos.tz);
 }
 return {step,status};
}
