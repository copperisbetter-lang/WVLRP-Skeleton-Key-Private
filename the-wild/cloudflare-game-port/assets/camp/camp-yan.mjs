import {GLTFLoader} from './vendor/addons/loaders/GLTFLoader.js';
const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
export const testMode=search=>new URLSearchParams(search).get('player')==='yan';
export function lakeExitForYan(original){
 const next=new URL(original);next.searchParams.set('player','yan');return next.href;
}
export function actualFacing(dx,dz,fallback){
 return Math.hypot(dx,dz)>.00008?Math.atan2(dx,dz):fallback;
}
export function avatarClipKind(name){
 const s=String(name??'').trim().toLowerCase();
 if(/(^|\b)(idle|stand|standing)(\b|$)/.test(s))return 'idle';
 if(/(^|\b)(walk|walking)(\b|$)/.test(s))return 'walk';
 if(/(^|\b)(run|running|jog)(\b|$)/.test(s))return 'run';
 return null;
}
// Pure chase path used by the scene and tests. Check the entire line behind
// Yan, not just the final point, so the view doesn't jump through the tent.
export function chooseCampChase({x,z,yaw,pitch,ground,walkable}){
 const y=ground(x,z),sx=Math.sin(yaw),cz=Math.cos(yaw);
 const a=3.35,b=.48;
 const dx=sx*a+cz*b,dz=cz*a-sx*b,edge=Math.hypot(dx,dz);
 let t=1;
 for(let d=.28;d<=edge+.16001;d+=.16){
  const k=Math.min(1,d/edge);
  if(!walkable(x+dx*k,z+dz*k)){
   t=Math.max(0,k-.23/edge);break;
  }
  if(k===1)break;
 }
 const ox=x+dx*t,oz=z+dz*t, distance=edge*t;
 const q=clamp(pitch,-.90,.72);
 const eye=Math.max(y+2.15-q*1.05,ground(ox,oz)+.80);
 return {x:ox,y:eye,z:oz,tx:x-sx*1.62,ty:y+1.30+q*.69,tz:z-cz*1.62,show:distance>=1.03};
}
function makeClips(T,model,clips){
 const mixer=new T.AnimationMixer(model),actions={};
 for(const c of clips){
  const key=avatarClipKind(c.name);
  if(!key||c.duration<=0||actions[key]||!c.tracks.length)continue;
  // A character walking in the camp is driven by the existing collision
  // controller. An imported root track must not drag her off that path.
  const safe=c.clone();
  safe.tracks=safe.tracks.map(track=>{
   if(!/^(root|armature|pose_root|hips|daz_g9_hip)\.position$/i.test(track.name)||key==='idle')return track;
   const v=track.values,vx=v[0],vz=v[2];
   const stride=v.length/track.times.length;
   if(stride!==3)return track;
   for(let i=0;i<v.length;i+=3){v[i]=vx;v[i+2]=vz;}
   return track;
  });
  actions[key]=mixer.clipAction(safe);
 }
 return {actions,mixer};
}
export function mountCampYan({T,scene,button,ground,walkable,onView,loader=new GLTFLoader()}){
 const state={load:'loading',view:'third',pose:'idle',clips:[]};
 const root=new T.Group();root.name='Yan · private campsite test player';root.visible=false;
 scene.add(root);
 const eye=new T.Vector3(),look=new T.Vector3(),targetEye=new T.Vector3(),targetLook=new T.Vector3();
 let dampReady=false,direction=null,rig=null,playing=null,third=true,request=0;
 const listener={position:{x:0,z:0},matrixWorld:null};
 function reset(){dampReady=false;direction=null;}
 function setStatus(){
  button.hidden=false;button.disabled=state.load!=='ready';button.dataset.yanState=state.load;button.dataset.yanPose=state.pose;
  button.textContent=state.load==='loading'?'Loading Yan…':state.load==='error'?'Yan unavailable':third?'View: third person':'View: first person';
  button.setAttribute('aria-pressed',String(state.load==='ready'&&third));
  if(state.load==='error')button.title='Yan could not load. You can still walk the camp in first person.';
 }
 const loadId=++request;
 async function load(){
  try{
   const gltf=await loader.loadAsync(new URL('./yan-private.glb?v=camp-yan1',import.meta.url).href);
   if(loadId!==request)return;
   const model=gltf.scene;
   const forward=gltf.parser?.json?.asset?.extras?.cameraForward??model.userData?.cameraForward??'+Z';
   const offsets={'-Z':Math.PI,'+X':-Math.PI/2,'-X':Math.PI/2};
   model.rotation.y+=offsets[forward]??0;
   model.updateMatrixWorld(true);
   const box=new T.Box3().setFromObject(model,true);
   const h=box.max.y-box.min.y,mid=box.getCenter(new T.Vector3());
   if(!Number.isFinite(h)||h<.45||h>3.2)throw new Error('Unexpected character scale');
   const ratio=1.684/h;model.scale.multiplyScalar(ratio);
   model.position.x-=mid.x*ratio;model.position.y-=box.min.y*ratio;model.position.z-=mid.z*ratio;
   model.traverse(o=>{if(o.isMesh){o.castShadow=false;o.receiveShadow=false;}});
   rig=makeClips(T,model,gltf.animations);
   if(!rig.actions.walk)throw new Error('Yan test outfit does not contain a compatible walk clip');
   root.add(model);state.clips=Object.keys(rig.actions);
   state.load='ready';setStatus();
  }catch(e){
   if(loadId!==request)return;
   state.load='error';setStatus();console.warn('Yan campsite test avatar unavailable:',e);
  }
 }
 button.addEventListener('click',()=>{
  if(state.load!=='ready')return;
  third=!third;state.view=third?'third':'first';
  reset();onView?.(state.view);setStatus();
 });
 setStatus();void load();
 function step({x,z,yaw,pitch,dx,dz,dt,camera,followingDad=false}){
  if(!rig||state.load!=='ready'){
   root.visible=false;dampReady=false;return null;
  }
  const speed=dt>1e-4?Math.hypot(dx,dz)/dt:0;
  const desired=actualFacing(dx,dz,direction??yaw+Math.PI);
  if(direction==null)direction=desired;
  direction+=Math.atan2(Math.sin(desired-direction),Math.cos(desired-direction))*(1-Math.exp(-13*dt));
  root.rotation.y=direction;
  root.position.set(x,ground(x,z)+.012,z);
  let next=speed>2.0&&rig.actions.run?'run':speed>.075?'walk':'idle';
  if(next!==playing){
   rig.actions[playing]?.fadeOut(.14);
   rig.actions[next]?.reset().fadeIn(.14).play();
   if(!rig.actions[next])rig.mixer.stopAllAction();
   playing=next;state.pose=next;button.dataset.yanPose=next;
  }
  const action=rig.actions[next];
  if(next==='walk')action.timeScale=clamp(speed/1.56,.58,1.38);
  else if(next==='run')action.timeScale=clamp(speed/2.53,.70,1.32);
  rig.mixer.update(dt);
  if(followingDad||!third){root.visible=false;dampReady=false;return null;}
  const p=chooseCampChase({x,z,yaw,pitch,ground,walkable});
  root.visible=p.show;
  if(!p.show){dampReady=false;return null;}
  targetEye.set(p.x,p.y,p.z);targetLook.set(p.tx,p.ty,p.tz);
  if(!dampReady){eye.copy(targetEye);look.copy(targetLook);dampReady=true;}
  else{
   const t=1-Math.exp(-12*dt);
   eye.lerp(targetEye,t);look.lerp(targetLook,t);
   // No smoothing through a tent or a trunk if the available view retracts.
   if(!walkable(eye.x,eye.z))eye.copy(targetEye);
  }
  camera.position.copy(eye);camera.lookAt(look);camera.updateMatrixWorld();
  listener.position.x=x;listener.position.z=z;listener.matrixWorld=camera.matrixWorld;
  return listener;
 }
 return {step,state,reset};
}
