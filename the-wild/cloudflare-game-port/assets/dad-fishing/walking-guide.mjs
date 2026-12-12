const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=(a,b,x)=>{const u=clamp((x-a)/(b-a));return u*u*(3-2*u);};
const wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
export function tourTravel(t,gestures,d,startSign,length,speed=.68){
 let stopped=0,active=null;
 for(const [a,b,target] of gestures){
  stopped+=clamp(t-a,0,b-a);
  if(t>=a&&t<b)active={target,weight:smooth(a,a+.46,t)*(1-smooth(b-.63,b,t))};
 }
 let raw=d+startSign*Math.max(0,t-stopped)*speed;
 const span=Math.max(.01,length);
 let sign=startSign;
 if(raw<0){raw=-raw;sign=1;}
 if(raw>span){raw=2*span-raw;sign=-1;}
 return {d:clamp(raw,0,length),sign,active,walking:!active};
}
export function followPoint(path,p,direction){
 const hold=p.active?.weight??0;
 const q=path.pointAtDistance(clamp(p.d-direction*(2.05-1.55*hold),0,path.distance));
 // Stay on the dry, landward side. At stops, step abreast for a view of her face.
 const r=Math.max(.01,Math.hypot(q.x,q.z)),side=1.28+1.05*hold;
 return {x:q.x+q.x/r*side,z:q.z+q.z/r*side,y:q.y};
}
export function makeWalkingGuide({T,camera,canvas,physics,getCast,targets,findButton,onApproach}){
 const file=name=>new URL('./tour/'+name,import.meta.url);
 const audio=new Audio(file('walking-guide.mp3'));audio.preload='metadata';
 const status={phase:'idle',cue:null,starts:0,elapsed:0,gestures:0};
 const follow=document.createElement('button');follow.type='button';follow.className='walk-guide-tag';follow.textContent='Follow guide';follow.hidden=true;follow.setAttribute('aria-label','Follow the walking guide');
 const stop=document.createElement('button');stop.type='button';stop.className='walk-guide-stop';stop.textContent='Stop following';stop.hidden=true;
 const words=document.createElement('div');words.className='walk-guide-caption';words.hidden=true;
 document.body.append(follow,stop,words);
 const ray=new T.Raycaster(),pointer=new T.Vector2(),screen=new T.Vector3(),pworld=new T.Vector3();
 const focus=new T.Vector3(), armPos=new T.Vector3(),jointPos=new T.Vector3(),cur=new T.Vector3(),goal=new T.Vector3(),axis=new T.Vector3(0,1,0);
 const worldQ=new T.Quaternion(),parentQ=new T.Quaternion(),dq=new T.Quaternion(),blendQ=new T.Quaternion();
 const tmp=new T.Vector3(),originQ=new T.Quaternion();
 let details=null,pending=false,actor=null,baseD=0,baseSign=1,t=0,lastTime=0,run=0,firstPose=null,morphs=[],bones={},changed=[],gestureKey=null;
 const views={face:[0,1.35,0],tags:[0,1.68,0]};
 let pointerDown=null,lastLabel='',timeMarker=0;
 const loadNotes=fetch(file('notes.json')).then(r=>{if(!r.ok)throw Error('Guide notes unavailable');return r.json();}).then(x=>{details=x;return x;}).catch(()=>null);
 function phrase(text){
  if(text===lastLabel)return;
  lastLabel=text;words.textContent=text;words.hidden=!text;
 }
 function restore(){
  for(const [obj,q] of changed)obj.quaternion.copy(q);
  changed.length=0;
 }
 function unbind(){
  restore();
  for(const m of morphs)for(const k of m.ids)if(k!==undefined)m.o.morphTargetInfluences[k]=0;
  morphs=[];
 }
 function bind(a){
  actor=a;const n=x=>a.model.getObjectByName(x);
  bones={head:n('head'),right:[n('upperarm_r'),n('lowerarm_r'),n('hand_r'),n('index_01_r')],left:[n('upperarm_l'),n('lowerarm_l'),n('hand_l'),n('index_01_l')]};
  const names=['Tour jaw open','Tour lip press','Tour wide vowel','Tour rounded vowel','Tour lower lip tuck','Tour soft eye expression','Visitor smile'];
  a.model.traverse(o=>{const d=o.morphTargetDictionary;if(d&&o.morphTargetInfluences&&d[names[0]]!==undefined)morphs.push({o,ids:names.map(k=>d[k])});});
  if(bones.head){
   actor.model.updateWorldMatrix(true,true);
   bones.head.getWorldQuaternion(worldQ);
   actor.model.getWorldQuaternion(originQ);
   bones.forward=new T.Vector3(0,0,1).applyQuaternion(originQ).applyQuaternion(worldQ.invert());
  }
 }
 function getActor(){return getCast()?.getGuideActor()??null;}
 function highlighted(a){
  screen.set(0,1.67,0);a.anchor.localToWorld(screen);
  if(camera.position.distanceToSquared(screen)>18*18)return null;
  camera.updateMatrixWorld();
  // project() alone cannot tell whether a world point is behind the camera.
  tmp.copy(screen).applyMatrix4(camera.matrixWorldInverse);
  if(tmp.z>-.3)return null;
  screen.project(camera);
  if(screen.z>1||screen.z< -1||Math.abs(screen.x)>.91||Math.abs(screen.y)>.88)return null;
  return screen;
 }
 const isActive=()=>status.phase!=='idle';
 function locate(){
  const a=getActor(),c=getCast();
  if(!a||!c)return false;
  const gp=c.getGuidePose(),b=c.plan.pointAtDistance(clamp(gp.d-2.9,0,c.plan.distance));
  const q={x:b.x-Math.cos(gp.yaw)*2.0,z:b.z+Math.sin(gp.yaw)*2.0};
  if(!Number.isFinite(physics.ground(q.x,q.z))||physics.ground(q.x,q.z)<.22){q.x=b.x;q.z=b.z;}
  onApproach(q,a.anchor.position);return true;
 }
 function stopTour(){
  if(!isActive())return;
  run++;pending=false;audio.pause();if(audio.readyState>0)audio.currentTime=0;
  unbind();actor=null;firstPose=null;getCast()?.setGuidePose(null);
  status.phase='idle';status.cue=null;status.elapsed=0;stop.hidden=true;words.dataset.cue='none';phrase('');
 }
 async function start(){
  if(isActive()||pending)return;
  const c=getCast(),a=getActor();if(!c||!a)return;
  // play() is dispatched from the tap itself so phone autoplay policies allow it.
  let play;
  try{audio.currentTime=0;play=Promise.resolve(audio.play());play.catch(()=>{});}
  catch{play=Promise.reject(Error('Audio unavailable'));play.catch(()=>{});}
  const id=++run;pending=true;status.phase='starting';follow.hidden=true;stop.hidden=false;
  const p=c.getGuidePose();baseD=p.d;firstPose={...p};
  const b=c.plan.pointAtDistance(clamp(p.d+.75,0,c.plan.distance));
  baseSign=((b.x-p.x)*Math.sin(p.yaw)+(b.z-p.z)*Math.cos(p.yaw))>=0?1:-1;
  try{
   bind(a);c.setGuidePose({...p,sign:baseSign,walking:false});
   await Promise.all([play,loadNotes]);
   if(id!==run)return;
   if(!details)throw Error('Guide dialogue data was unavailable');
   pending=false;status.phase='following';status.starts++;t=0;lastTime=0;gestureKey=null;onApproach(null,a.anchor.position);
  }catch(e){
   if(id!==run)return;
   stopTour();phrase('Tap the walking guide again to start audio.');
  }
 }
 findButton.addEventListener('click',()=>{if(isActive())stopTour();locate();});
 follow.addEventListener('click',start);stop.addEventListener('click',stopTour);
 audio.addEventListener('ended',stopTour);
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&isActive())stopTour();});
 canvas.addEventListener('pointerdown',e=>{pointerDown=e.isPrimary?{x:e.clientX,y:e.clientY,id:e.pointerId}:null;});
 canvas.addEventListener('pointercancel',()=>{pointerDown=null;});
 canvas.addEventListener('pointerup',e=>{
  const p=pointerDown;pointerDown=null;
  if(!p||p.id!==e.pointerId||Math.hypot(p.x-e.clientX,p.y-e.clientY)>9||isActive())return;
  const a=getActor();if(!a||!highlighted(a))return;
  const box=canvas.getBoundingClientRect();pointer.set(2*(e.clientX-box.left)/box.width-1,1-2*(e.clientY-box.top)/box.height);
  ray.setFromCamera(pointer,camera);
  for(const h of [.65,.98,1.29]){
   pworld.set(0,h,.025);a.anchor.localToWorld(pworld);
   if(ray.ray.distanceSqToPoint(pworld)<.26*.26){start();break;}
  }
 });
 function interpolate(keys,time){
  if(time<=keys[0][0])return keys[0].slice(1);
  let lo=0,hi=keys.length-1;
  while(hi-lo>1){const k=(lo+hi)>>1;if(keys[k][0]<=time)lo=k;else hi=k;}
  const a=keys[lo],b=keys[hi],f=smooth(a[0],Math.max(a[0]+.001,b[0]),time);
  return a.slice(1).map((x,i)=>x*(1-f)+b[i+1]*f);
 }
 function worldDelta(bone,q,mix){
  if(!bone?.parent)return;
  changed.push([bone,bone.quaternion.clone()]);
  bone.parent.getWorldQuaternion(parentQ);parentQ.invert();
  blendQ.identity().slerp(q,mix);
  bone.quaternion.premultiply(parentQ.clone().multiply(blendQ).multiply(parentQ.invert()));
  bone.updateWorldMatrix(false,false);
 }
 function aimBone(bone,child,target,mix){
  if(!bone||!child||mix<.001)return;
  bone.getWorldPosition(armPos);child.getWorldPosition(jointPos);
  cur.copy(jointPos).sub(armPos).normalize();goal.copy(target).sub(armPos).normalize();
  if(cur.lengthSq()<.99||goal.lengthSq()<.99)return;
  dq.setFromUnitVectors(cur,goal);
  worldDelta(bone,dq,mix);
 }
 function face(t,aim,point){
  const v=interpolate(details.keys,t),warm=.36+.11*Math.sin(t*1.18)+.16*(point?.weight??0);
  for(const m of morphs){
   const set=(i,w)=>{if(m.ids[i]!==undefined)m.o.morphTargetInfluences[m.ids[i]]=clamp(w);};
   for(let i=0;i<5;i++)set(i,v[i]);
   const blink=Math.pow(Math.max(0,Math.sin(2.23*t+.8)),43);
   set(5,.16+.21*warm+.47*blink);
   set(6,warm*(1-.7*v[1])*(1-.75*v[3]));
  }
  if(bones.head&&bones.forward){
   bones.head.getWorldPosition(armPos);bones.head.getWorldQuaternion(worldQ);
   cur.copy(bones.forward).applyQuaternion(worldQ).normalize();
   goal.copy(aim).sub(armPos).normalize();
   if(cur.lengthSq()>.99&&goal.lengthSq()>.99){
    dq.setFromUnitVectors(cur,goal);
    const a=2*Math.acos(Math.min(1,Math.abs(dq.w)));
    worldDelta(bones.head,dq,Math.min(point?.weight??.29,1.05/Math.max(a,.01))*.86);
   }
  }
 }
 function after(dt,player){
  const a=getActor();
  findButton.disabled=!a;
  if(!isActive()){
   timeMarker+=dt;if(timeMarker>=.085&&a){
    timeMarker=0;const p=highlighted(a);follow.hidden=!p;
    if(p){follow.style.left=(50+p.x*50)+'%';follow.style.top=(50-p.y*50)+'%';}
   }
   return;
  }
  if(status.phase!=='following'||!actor||!details)return;
  const c=getCast(),position=c?.getGuidePose();
  const visitor=new T.Vector3(player?.x??camera.position.x,(player?.y??camera.position.y-1.62)+1.55,player?.z??camera.position.z);
  const active=firstPose?.active, loc=active&&targets[active.target];
  if(loc){
   focus.set(loc.x,loc.y,loc.z);
   const f=Math.sin(position.yaw)*(loc.z-position.z)-Math.cos(position.yaw)*(loc.x-position.x);
   const arm=f>=0?bones.right:bones.left;
   // Aim the upper arm, then solve the forearm against the same world landmark.
   actor.anchor.updateWorldMatrix(true,true);
   aimBone(arm?.[0],arm?.[1],focus,active.weight*.87);
   aimBone(arm?.[1],arm?.[2],focus,active.weight*.98);
   aimBone(arm?.[2],arm?.[3],focus,active.weight*.63);
   face(t,focus,active);
  }else face(t,visitor,null);
  const k=details.captions.findLastIndex(x=>x[0]<=t);
  phrase(k<0?'':details.captions[k][1]);
 }
 function before(dt){
  restore();
  if(status.phase!=='following'||!details)return null;
  const c=getCast();if(!c||!actor){stopTour();return null;}
  t=audio.currentTime;status.elapsed=t;
  if(t<lastTime-.5){stopTour();return null;}lastTime=t;
  const p=tourTravel(t,details.gestures,baseD,baseSign,c.plan.distance,c.plan.speed);
  const q=c.plan.pointAtDistance(p.d);
  const b=c.plan.pointAtDistance(clamp(p.d+p.sign*.52,0,c.plan.distance));
  const prev=c.plan.pointAtDistance(clamp(p.d-p.sign*.52,0,c.plan.distance));
  const yaw0=Math.atan2(b.x-prev.x,b.z-prev.z);
  const aim=p.active&&targets[p.active.target];
  let look=0;
  if(aim){
   const land=Math.atan2(q.x,q.z),landmark=Math.atan2(aim.x-q.x,aim.z-q.z);
   const towardCompanion=land+clamp(wrap(landmark-land),-1.35,1.35)*.39;
   look=wrap(towardCompanion-yaw0);
  }
  const yaw=yaw0+look*(p.active?.weight??0)*.84;
  firstPose={...q,yaw,walking:p.walking,sign:p.sign,active:p.active};
  c.setGuidePose(firstPose);
  status.cue=p.active?.target??null;
  words.dataset.cue=status.cue??'none';
  if(status.cue&&status.cue!==gestureKey){status.gestures++;gestureKey=status.cue;words.dataset.gestures=String(status.gestures);}
  return {target:followPoint(c.plan,firstPose,p.sign),guide:firstPose};
 }
 return {before,after,stop:stopTour,locate,isActive,status};
}
