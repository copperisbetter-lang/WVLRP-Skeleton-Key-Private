// Exact archive bytes; only the separate motion-test mode adds runtime display changes.
export const CABIN_SPAWN=Object.freeze({x:0,z:5.35,yaw:0,pitch:-.018});
export const EXACT_CABIN_SPAWN=Object.freeze({x:0,z:.25,yaw:0,pitch:0});
const MODEL_SHA='c4a61375d8f2c6edbd9bcc339d092ed89beba01a1826496bfd10abf6c9cc867b';
const MODEL_BYTES=26559296;
export async function loadYanR87({T,GLTFLoader,scene,baseURL,exact=false,motionPack=null,seamBlend=false}) {
 const hint=document.querySelector('#hint');
 const fetchChunk=async name=>{const r=await fetch(new URL(name,baseURL));if(!r.ok)throw Error('Yan R87 asset failed to load ('+r.status+')'); return new Uint8Array(await r.arrayBuffer());};
 const files=await Promise.all([fetchChunk('r87-a.bin'),fetchChunk('r87-b.bin')]);
 const bytes=new Uint8Array(files.reduce((n,k)=>n+k.length,0));let offset=0;for(const chunk of files){bytes.set(chunk,offset);offset+=chunk.length}
 if(bytes.length!==MODEL_BYTES)throw Error('Yan R87 download has the wrong size');
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');
 if(digest!==MODEL_SHA)throw Error('Yan R87 exact-file check failed');
 const loader=new GLTFLoader();
 let source=bytes,finalDigest=digest;
 if(seamBlend){
  const [header,tail]=await Promise.all([fetchChunk('r88-header.bin'),fetchChunk('r88-tail.bin')]);
  const originalBinary=bytes.subarray(28+new DataView(bytes.buffer).getUint32(12,true));
  source=new Uint8Array(header.length+originalBinary.length+tail.length);
  source.set(header);source.set(originalBinary,header.length);source.set(tail,header.length+originalBinary.length);
  finalDigest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',source))).map(x=>x.toString(16).padStart(2,'0')).join('');
  if(finalDigest!=='263075ec8500ba84b125e0315dbfb66bad65e40bd2863347bbf4e2e71698aebc')throw Error('Yan seam blend failed its file check');
 }
 const model=await loader.parseAsync(source.buffer,baseURL.href);
 const root=new T.Group();root.name='Doug’s personal player · Yan R87 mannequin';
 const poseRoot=new T.Group();poseRoot.add(model.scene);root.add(poseRoot);root.updateMatrixWorld(true);scene.add(root);
 const byName=new Map();model.scene.traverse(o=>{if(o.isBone)byName.set(o.name,o);});
 const eyes=['DAZ_G9_l_eye','DAZ_G9_r_eye'].map(n=>byName.get(n)).filter(Boolean);
 const head=byName.get('DAZ_G9_head');
 const actual=eyes.length?eyes.reduce((sum,n)=>sum+n.getWorldPosition(new T.Vector3()).y,0)/eyes.length:head?.getWorldPosition(new T.Vector3()).y+.028;
 const eyeHeight=actual>=1.45 && actual<=1.84?actual:1.662;
 if(exact){
  root.name=seamBlend?'Yan R88 · thigh seam blend':'Yan R87 · original file';
  hint.textContent=seamBlend?'Yan R88 · Texture blend':'Yan R87 · Original GLB';
  window.cabinPlayer={revision:seamBlend?'R88':'R87',fileSha256:finalDigest,avatarLoaded:true,display:seamBlend?'localized texture blend':'original GLB',animations:model.animations.length,spawn:EXACT_CABIN_SPAWN};
  const state={root,exact:true,eyeHeight};
  if(motionPack){
   const {attachCompatibleMotionPack}=await import('../motion-editor/local-motions.js');
   const compiled=attachCompatibleMotionPack(T,model,motionPack);
   if(compiled.added!==motionPack.length)throw Error('The cabin motions do not match Yan R87');
   poseRoot.add(compiled.root);
   state.mixer=new T.AnimationMixer(compiled.root);
   state.clips=new Map(compiled.clips.map(c=>[c.name,state.mixer.clipAction(c)]));
   window.cabinPlayer.runtimeMotions=compiled.clips.map(c=>c.name);
  }
  return state;
 }
 const headParts=[];
 const clay=new T.MeshStandardMaterial({color:0xb3a092,roughness:.89,metalness:0,side:T.FrontSide});
 const ease=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
 model.scene.traverse(o=>{
  if(!o.isMesh)return;
  const n=(o.name+' '+([].concat(o.material).map(m=>m?.name).join(' '))).toLowerCase();
  if(/hair|scalp|eye|brow|lash|mouth/.test(n)||n.includes('head genuine')){
    o.visible=false;headParts.push(o);return;
  }
  o.material=clay;
  if(!n.includes('body genuine'))return;
  // Featureless display shell; fit broad smooth planes without retaining fine surface detail.
  const g=o.geometry.clone(),p=g.attributes.position;
  for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
   const chest=ease((y-1.20)/.064)*ease((1.431-y)/.049)*ease((.165-Math.abs(x))/.051)*ease((z-.020)/.054);
   const trunk=ease((y-.80)/.051)*ease((1.033-y)/.07)*ease((.159-Math.abs(x))/.076);
   const chestPlane=.079+.023*ease((y-1.337)/.082)-.050*Math.min(1,Math.abs(x)/.17)**2;
   const frontPlane=.079-.057*(x/.17)**2+.020*ease((y-.88)/.10);
   const backPlane=-.104+.037*(x/.17)**2;
   const mixTrunk=trunk*ease((Math.abs(z)-.018)/.043);
   p.setZ(i,z+(Math.min(z,chestPlane)-z)*chest+((z>=0?frontPlane:backPlane)-z)*mixTrunk);
  }
  p.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();o.geometry=g;
 });
 const limb=(side,name,axis)=>{
  const b=byName.get('DAZ_G9_'+side+'_'+name);if(!b)return null;
  const local=axis.clone().applyQuaternion(b.getWorldQuaternion(new T.Quaternion()).invert());
  return {bone:b,rest:b.quaternion.clone(),axis:local,delta:new T.Quaternion()};
 };
 const flex=new T.Vector3(1,0,0),swing=new T.Vector3(0,0,1);
 const gait=['l','r'].map(side=>({hip:limb(side,'thigh',flex),knee:limb(side,'shin',flex),arm:limb(side,'upperarm',swing),elbow:limb(side,'forearm',swing),hand:limb(side,'hand',flex),foot:limb(side,'foot',flex)}));
 const state={T,root,poseRoot,hip:byName.get('DAZ_G9_hip'),eyeHeight,gait,headParts,phase:0,amount:0,seat:0,elapsed:0,pitchPose:0,pelvisDrop:0}; hint.textContent='Yan R87 · Mannequin test';
 window.cabinPlayer={revision:'R87',fileSha256:digest,avatarLoaded:true,display:'featureless mannequin',eyeHeight,spawn:CABIN_SPAWN};
 return state;
}
const MOTION_NAMES=Object.freeze({stand:'Stand',walk:'Walk',run:'Run',wave:'Wave',sit:'Sit',crawl:'Crawl','hands-knees':'Hands & Knees','elbows-knees':'Elbows & Knees','look-back':'Look Back','lie-down':'Lie Down'});
export const ACTIONS=Object.freeze(['auto','stand','walk','run','wave','sit','crawl','hands-knees','elbows-knees','lie-down']);
// Probe the existing cabin checks to avoid placing the camera through a wall.
export function chasePosition({x,z,ground,yaw,pitch,blocked}) {
 const sx=Math.sin(yaw),sz=Math.cos(yaw);
 const wanted=2.75, step=.12;
 let distance=wanted;
 for(let d=step;d<=wanted;d+=step){if(blocked(x+sx*d,z+sz*d)){distance=Math.max(.16,d-.24);break;}}
 const lift=Math.max(-.22,Math.min(.72,pitch*.88));
 return {x:x+sx*distance,y:ground+1.68+lift,z:z+sz*distance,distance};
}
export const POSE_META=Object.freeze({sit:{speed:0,target:.88},crawl:{ground:true,speed:.72,target:.46,eye:.64},'hands-knees':{ground:true,speed:0,target:.46,eye:.66},'elbows-knees':{ground:true,speed:0,target:.35,eye:.51},'look-back':{ground:true,speed:0,target:.35,eye:.51},'lie-down':{ground:true,speed:0,target:.25,eye:.30}});

function rotate(pair,angle){if(pair)pair.bone.quaternion.copy(pair.rest).multiply(pair.delta.setFromAxisAngle(pair.axis,angle))}
function worldPosition(T,b){return b.getWorldPosition(new T.Vector3())}
function aimAt(T,b,end,target){
 const from=worldPosition(T,b),cur=worldPosition(T,end).sub(from),goal=target.clone().sub(from);
 if(cur.lengthSq()<1e-8||goal.lengthSq()<1e-8)return;
 const swing=new T.Quaternion().setFromUnitVectors(cur.normalize(),goal.normalize());
 const wanted=swing.multiply(b.getWorldQuaternion(new T.Quaternion()));
 const parent=b.parent.getWorldQuaternion(new T.Quaternion()).invert();
 b.quaternion.copy(parent.multiply(wanted));b.updateWorldMatrix(false,true);
}
function putHands(p,g,side,action,ground,phase){
 const {T,root}=p, upper=g.arm?.bone, elbow=g.elbow?.bone, hand=g.hand?.bone;
 if(!(upper&&elbow&&hand))return;
 const shoulder=worldPosition(T,upper);
 const elbowOld=worldPosition(T,elbow),handOld=worldPosition(T,hand);
 const L=elbowOld.distanceTo(shoulder),M=handOld.distanceTo(elbowOld);
 if(!(L>.1&&M>.1))return;
 const off=action==='crawl'?.105*Math.sin(phase):0;
 const local=(x,z,h)=>{const v=root.localToWorld(new T.Vector3(x,0,z));v.y=ground+h;return v;};
 if(action==='elbows-knees'){
   const elbowTarget=local(side*.191,.39,.078),wrist=local(side*.181,.66,.039);
   aimAt(T,upper,elbow,elbowTarget);aimAt(T,elbow,hand,wrist);
 }else{
   const target=local(side*.195,.44+off,.065+(action==='crawl'?.075*Math.max(0,Math.sin(phase-1.2)):0));
   const u=target.clone().sub(shoulder);
   const length=Math.max(Math.abs(L-M)+.002,Math.min(L+M-.002,u.length()));
   u.normalize();
   const a=(L*L-M*M+length*length)/(2*length);
   const bend=local(side*.295,.13,.28).sub(shoulder);
   bend.addScaledVector(u,-bend.dot(u)).normalize();
   const goal=shoulder.clone().addScaledVector(u,a).addScaledVector(bend,Math.sqrt(Math.max(0,L*L-a*a)));
   aimAt(T,upper,elbow,goal);aimAt(T,elbow,hand,target);
 }
}
export function updateYanR87(p,{x,z,ground,yaw,fly,steerFacing=false,third=false,action='auto',moving,moveX=0,moveZ=0,dt}) {
 if(p.exact){
  // Only position the container in the world; never modify the imported scene.
  p.root.position.set(x,ground,z);
  p.root.visible=third&&!fly;
  if(p.mixer){
   if(steerFacing&&!fly)p.root.rotation.y=yaw+Math.PI;
   else if(moving&&!fly)p.root.rotation.y=Math.atan2(moveX,moveZ);
   const chosen=action==='auto'?(moving?'Walk':'Stand'):MOTION_NAMES[action]??'Stand';
   const clip=p.clips.get(chosen);
   if(clip&&clip!==p.active){
    if(p.active)p.active.stop();
    clip.reset().play();
    p.active=clip;
    window.cabinPlayer.action=chosen;
   }
   // Keep the crawl cycle ground-paced, and hold the pose at a wall.
   p.mixer.update(chosen==='Crawl'?(moving&&!fly?dt*.9:0):dt);
  }
  return;
 }
 if(!ACTIONS.includes(action))action='auto';
 const low=!!POSE_META[action]?.ground;
 const {T}=p;
 p.root.visible=!fly;
 for(const o of p.headParts)o.visible=(third||low)&&!fly;
 const seatGoal=Number(action==='sit');
 p.seat+=(seatGoal-p.seat)*Math.min(1,dt*7);
 p.root.position.set(x+Math.sin(yaw)*.09,ground-p.seat*.36,z+Math.cos(yaw)*.09);p.root.rotation.y=yaw+Math.PI;
 const walking=(action==='auto'&&moving)||action==='walk'||action==='run';
 p.amount+=(Number(walking&&!fly)-p.amount)*Math.min(1,dt*9);
 p.phase=(p.phase+dt*(action==='run'?13:action==='crawl'?(moving?5.7:4.3):8.5))%(Math.PI*2);
 p.elapsed=(p.elapsed+dt)%120;
 const stride=action==='run'?.39:.24;
 const turn=action==='lie-down'?-Math.PI*.5:action==='elbows-knees'?1.84:low?Math.PI*.5:0;
 p.pitchPose+=(turn-p.pitchPose)*Math.min(1,dt*8);
 const targetDrop=action==='lie-down'?.865:action==='elbows-knees'?.626:low?.576:0;
 p.pelvisDrop+=(targetDrop-p.pelvisDrop)*Math.min(1,dt*8);
 const pivot=new T.Vector3(0,1.033,.005);
 p.poseRoot.rotation.x=p.pitchPose;
 p.poseRoot.position.copy(pivot.clone().sub(pivot.clone().applyEuler(p.poseRoot.rotation)));
 p.poseRoot.position.y-=p.pelvisDrop;
 for(let i=0;i<p.gait.length;i++){
   const g=p.gait[i],osc=Math.sin(p.phase+i*Math.PI);
   const wave=action==='wave'&&i===0;
   if(low&&action!=='lie-down'){
      const shift=action==='crawl'?.23*osc:0;
      rotate(g.hip,-1.35-(action==='elbows-knees'?-.05:0)+shift);
      rotate(g.knee,1.43-shift+.17*Math.max(0,shift));rotate(g.foot,-.13);
      rotate(g.arm,0);rotate(g.elbow,0);rotate(g.hand,0);
   }else{
      rotate(g.hip,stride*osc*p.amount-p.seat*1.40);
      rotate(g.knee,-.36*Math.max(0,-osc)*p.amount+p.seat*1.39);rotate(g.foot,0);
      rotate(g.arm,wave?1.11:(i===0?-.33:.33)+.07*osc*p.amount+Math.sin(p.elapsed*1.4)*.012);
      rotate(g.elbow,wave?1.28+.30*Math.sin(p.elapsed*6.6):0);
      rotate(g.hand,wave?.22*Math.sin(p.elapsed*7.2):0);
   }
 }
 if(low&&action!=='lie-down'){
   p.root.updateMatrixWorld(true);
   for(let i=0;i<p.gait.length;i++)putHands(p,p.gait[i],i===0?1:-1,action,ground,p.phase+i*Math.PI);
 }
}
