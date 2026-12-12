import { cecilMotion, makePack, carryPack, makeRoute, landRoute, packEnd, walkDistance, smooth, CAMP_URL } from './dad-return.mjs?rev=reading1';
import {bites,createFishingCycle} from './overnight-fishing-cycle.mjs';
export {bites,interval} from './overnight-fishing-cycle.mjs';
export function fishingSite(L,physics){
 for(const i of [56,55,57,54,58]){
  const [sx,sz]=L.shore[i],r=Math.hypot(sx,sz),nx=sx/r,nz=sz/r;
  const x=sx+1.52*nx,z=sz+1.52*nz,y=physics.ground(x,z);
  const depth=physics.ground(x-3.55*nx,z-3.55*nz);
  if(y>.06&&y<.25&&depth<-.26&&!physics.rocks.some(o=>Math.hypot(x-o.x,z-o.z)<o.r+2))return {x,y,z,nx,nz,depth};
 }
 throw new Error('Fishing bank placement unavailable');
}
const ease=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};
export async function addDadFishing({T,scene,L,physics,loader,camera,getVisitorPosition,rng=Math.random,onStatus=()=>{},onFollow=()=>{},onCamp=()=>{}}){
 const site=fishingSite(L,physics);
 const group=new T.Group();group.name='Dad’s fishing spot';group.position.set(site.x,site.y,site.z);
 group.rotation.y=Math.atan2(-site.nx,-site.nz);
 const g=await loader.loadAsync(new URL('./cecil-lakeshore-relaxed.glb',import.meta.url).href);
 const find=(name)=>g.scene.getObjectByName(name);
 const chair=find('FoldingChair'),spareChair=find('RodChair'),gear=find('FishingEquipment');
 const tip=find('RodTip'),crank=find('ReelCrank'),float=find('FishingFloat'),net=find('LandingNet'),bass=find('Bass'),oldLine=find('FishingLine'),bait=find('Bait');
 const head=find('DAZ_G9_head'),neck1=find('DAZ_G9_neck1'),neck2=find('DAZ_G9_neck2');
 const smiles=[];
 g.scene.traverse(o=>{const index=o.morphTargetDictionary?.Smile;if(Number.isInteger(index))smiles.push([o,index]);});
 if(!neck1||!neck2||!smiles.length)throw new Error('Dad’s glance and smile controls didn’t load.');
 const wait=g.animations.find(a=>a.name==='Watch the float'),bite=g.animations.find(a=>a.name==='Read the bite');
 if(![chair,spareChair,gear,tip,crank,float,net,bass,oldLine,bait,head,wait,bite].every(Boolean))throw new Error('Dad is missing a chair, fishing gear, or a motion clip');
 group.add(g.scene);scene.add(group);
 const mat=(c,roughness=.65)=>new T.MeshStandardMaterial({color:c,roughness});
 const dark=mat(0x1b1a1d,.93),band=mat(0x272331,.83),steel=mat(0x737f80,.37),green=mat(0x2e4b42),black=mat(0x32383a),handle=mat(0x866749,.92),red=mat(0x9c3524),box=mat(0x5a5141,.89);
 const m=(geom,material,x,y,z,parent=group)=>{const q=new T.Mesh(geom,material);q.position.set(x,y,z);parent.add(q);return q};
 function plate(w,h,d,material,x,y,z){return m(new T.BoxGeometry(w,h,d),material,x,y,z)}
 function pipe(a,b,r1,r2,material,parent=group){
  a=new T.Vector3(...a);b=new T.Vector3(...b);const d=b.clone().sub(a),p=a.clone().lerp(b,.5);
  const q=m(new T.CylinderGeometry(r2,r1,d.length(),7),material,p.x,p.y,p.z,parent);
  q.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return q;
 }
 // Black felt cowboy hat, attached to the photographed model's existing head joint.
 const hat=new T.Group();hat.name="Fitted black cowboy hat";hat.position.set(.002,.086,.014);hat.rotation.x=.07;head.add(hat);
 const hatBase=new T.CylinderGeometry(.086,.105,.111,22,3);
 const hb=hatBase.attributes.position;
 for(let i=0;i<hb.count;i++){
  const top=ease(.013,.056,hb.getY(i)),x=hb.getX(i),z=hb.getZ(i);
  hb.setXYZ(i,x,hb.getY(i)-.019*top*Math.exp(-Math.pow(x/.035,2)),z*1.1);
 }
 hatBase.computeVertexNormals();
 m(hatBase,dark,0,.063,-.008,hat);
 const belt=m(new T.CylinderGeometry(.103,.106,.016,24),band,0,.015,-.008,hat);belt.scale.z=1.10;
 const hpos=[],hi=[];
 for(let k=0;k<=40;k++){
  const a=k/40*Math.PI*2,cos=Math.cos(a),sin=Math.sin(a);
  for(const side of [0,1])hpos.push((side?.151:.100)*cos,side?-.012+.050*Math.pow(Math.abs(cos),2.6)-.015*Math.max(0,sin):.005,(side?.196:.112)*sin-.006);
  if(k){const p=(k-1)*2;hi.push(p,p+1,p+2,p+1,p+3,p+2)}
 }
 const brim=new T.BufferGeometry();brim.setAttribute('position',new T.Float32BufferAttribute(hpos,3));brim.setIndex(hi);brim.computeVertexNormals();
 const felt=dark.clone();felt.side=T.DoubleSide;m(brim,felt,0,0,0,hat);
 const bank=new T.Group(), spareRods=new T.Group(), boxProps=new T.Group(), thermos=new T.Group();group.add(bank);bank.add(spareRods,boxProps,thermos);
 m(new T.CylinderGeometry(.046,.045,.233,14),green,.50,.122,.035,thermos);
 m(new T.CylinderGeometry(.049,.049,.032,14),steel,.50,.251,.035,thermos);
 m(new T.BoxGeometry(.285,.118,.204),box,.56,.066,.36,boxProps);
 m(new T.BoxGeometry(.298,.025,.216),black,.56,.133,.36,boxProps);
 m(new T.BoxGeometry(.026,.016,.022),steel,.56,.119,.469,boxProps);
 m(new T.CylinderGeometry(.033,.033,.064,12),steel,.65,.177,.34,boxProps);
 for(let k=0;k<2;k++){
  const x=-.78-.10*k,z=.18+.075*k;
  pipe([x,0,z],[x+.04,.26,z+.15],.012,.012,handle,spareRods);
  pipe([x+.04,.25,z+.148],[x+.11,.82,z+.50],.0065,.004,black,spareRods);
  pipe([x+.11,.82,z+.50],[x+.17,1.24,z+.80],.004,.0015,black,spareRods);
  const reel=m(new T.CylinderGeometry(.025,.025,.03,10),steel,x+.048,.239,z+.128,spareRods);reel.rotation.z=Math.PI/2;
 }
 // The original chair, spare chair, rod and net remain on the rig. Only the line
 // is redrawn here, so it stays taut to the waterline on this sloping bank.
 oldLine.visible=false;bait.visible=false;
 const floatp=new T.Vector3(),tipP=new T.Vector3(),lineP=new Float32Array(9);
 const lineGeo=new T.BufferGeometry();lineGeo.setAttribute('position',new T.BufferAttribute(lineP,3));
 const line=new T.Line(lineGeo,new T.LineBasicMaterial({color:0xc7d0c2,transparent:true,opacity:.72}));line.frustumCulled=false;scene.add(line);
 const ringMat=new T.MeshBasicMaterial({color:0xb3dac9,side:T.DoubleSide,transparent:true,opacity:0,depthWrite:false});
 const ripple=new T.Mesh(new T.RingGeometry(.89,1,30),ringMat);ripple.rotation.x=-Math.PI/2;ripple.visible=false;scene.add(ripple);
 const bm=new T.AnimationMixer(g.scene);const wa=bm.clipAction(wait);const ba=bm.clipAction(bite);
 ba.loop=T.LoopOnce;ba.clampWhenFinished=true;
 wa.play();bm.update(0);
 let elapsed=0,phase='waiting', cranking=false;
 const cycle=createFishingCycle({rng});
 const state=Object.assign(cycle.state,{loaded:true,seat:chair.name,gear:['primary rod','two spare rods','landing net','second folding chair','thermos','tackle box'],site});
 const finishFloatY=.017-site.y-.06, finishFloatZ=.64, floatBase=new T.Vector3();
 const crankBase=new T.Quaternion(),crankStep=new T.Quaternion(),crankAxis=new T.Vector3(0,0,1);
 const keepBase=new T.Vector3(-.05,.017-site.y,3.54),lineEnd=new T.Vector3(),fishEnd=new T.Vector3();
 const waterline=.015-site.y;
 // Keep the landing splash on the water side of the actual playable bank.
 let landingZ=3.54;
 for(let z=2.05;z<=3.54;z+=.05){
   const ground=physics.ground(site.x-site.nx*z,site.z-site.nz*z);
   if(ground<-.10){landingZ=z;break;}
 }
 const up=new T.Vector3(0,1,0),localAxis=new T.Vector3(),rightAxis=new T.Vector3(),gaze=new T.Vector3(),hp=new T.Vector3(),camP=new T.Vector3();
 const tempQ=new T.Quaternion(),stepQ=new T.Quaternion(),yawQ=new T.Quaternion();
 const joints=[neck1,neck2,head], turnShare=[.25,.25,.50],rest=joints.map(()=>new T.Quaternion());
 let offsets=false,lookStart=-100,nextLook=1.25,lookNumber=0,lookOn=false,lookAmount=0,smileAmount=0,lastYaw=0,lastPitch=0,visitorSide=0,lastEnd=-100,wasClose=false;
 function turnOnWorldAxis(bone,axis,angle){
  bone.getWorldQuaternion(tempQ).invert();
  localAxis.copy(axis).applyQuaternion(tempQ);
  bone.quaternion.multiply(stepQ.setFromAxisAngle(localAxis,angle));
  bone.updateWorldMatrix(false,true);
 }
 function restoreGlance(){
  if(offsets){joints.forEach((b,i)=>b.quaternion.copy(rest[i]));offsets=false;}
  for(const [o,i] of smiles)o.morphTargetInfluences[i]=0;
 }
 function animateGlance(dt){
  if(!camera&&!getVisitorPosition)return;
  const t=elapsed-lookStart;
  head.getWorldPosition(hp);const visitor=getVisitorPosition?.();if(visitor)camP.copy(visitor);else if(camera)camera.getWorldPosition(camP);else return;
  const distance=camP.distanceTo(hp);
  group.worldToLocal(camP);group.worldToLocal(hp);
  gaze.subVectors(camP,hp);
  const yaw=Math.atan2(gaze.x,gaze.z),pitch=Math.atan2(gaze.y,Math.hypot(gaze.x,gaze.z));
  const close=distance<12;
  const canSee=close&&state.mode==='waiting';
  // Keep the nearest shoulder in mind when a visitor is almost dead behind.
  // The dead zone prevents a left/right flip as they pass the chair's centreline.
  let side=visitorSide||Math.sign(yaw)||1;
  if(Math.abs(gaze.x)>.20&&Math.abs(yaw)>.12)side=Math.sign(gaze.x);
  if((!wasClose&&close)||(!lookOn&&visitorSide&&side!==visitorSide&&elapsed-lastEnd>1.8)){
   nextLook=Math.min(nextLook,elapsed+.65);
  }
  visitorSide=side;wasClose=close;
  const aimedYaw=Math.abs(yaw)>Math.PI*.82?side*1.55:Math.max(-1.55,Math.min(1.55,yaw));

  if(lookOn&&(!canSee||t>=2.65)){
   lookOn=false;lastEnd=elapsed;nextLook=elapsed+(lookNumber===1?5.1+2.4*rng():11+8*rng());
  }
  if(!lookOn&&canSee&&elapsed>=nextLook){
   lookOn=true;lookStart=elapsed;lookNumber++;lastYaw=aimedYaw;lastPitch=pitch;
  }
  const a=elapsed-lookStart;
  const want=lookOn?ease(0,.72,a)*(1-ease(1.52,2.65,a)):0;
  const grin=lookOn?(lookNumber===1?.31:.25)*ease(.42,.98,a)*(1-ease(1.43,2.16,a)):0;
  const decay=1-Math.exp(-10*Math.max(0,dt));
  lookAmount+=(want-lookAmount)*decay;
  smileAmount+=(grin-smileAmount)*decay;
  if(canSee&&lookOn){
   lastYaw+=(aimedYaw-lastYaw)*decay;lastPitch+=(pitch-lastPitch)*decay;
  }
  const y=Math.max(-1.55,Math.min(1.55,lastYaw))*lookAmount;
  const p=Math.max(-.17,Math.min(.27,lastPitch))*lookAmount;
  if(lookAmount>.001){
   joints.forEach((b,i)=>rest[i].copy(b.quaternion));offsets=true;
   joints.forEach((b,i)=>turnOnWorldAxis(b,up,y*turnShare[i]));
   rightAxis.set(1,0,0).applyQuaternion(yawQ.setFromAxisAngle(up,group.rotation.y+y));
   turnOnWorldAxis(head,rightAxis,-p);
   for(const [o,i] of smiles)o.morphTargetInfluences[i]=smileAmount;
  }
  state.glance={count:lookNumber,amount:lookAmount,smile:smileAmount,yaw:y,cameraYaw:yaw};
 }
 let returnRequested=false, returnMotion=null;
 function trigger(outcome){return !returnRequested&&!returnMotion&&cycle.trigger(outcome);}
 function requestReturn(){
  if(returnRequested||returnMotion)return false;
  returnRequested=true;
  if(state.mode!=='waiting')onStatus('Dad finishes up with his line first…');
  return true;
 }
 function returnTick(dt){
  if(!returnMotion){
   crankBase.copy(crank.quaternion);
   const rig=cecilMotion(T,g.scene,group,physics.ground), route=makeRoute(T,landRoute(site)), pack=makePack(T,scene);
   returnMotion={rig,route,pack,seated:rig.capture(),yaw:group.rotation.y,time:0,stage:'',leaving:false,rod:find('FishingRod')};
  }
  const a=returnMotion,{rig,route,pack,seated,yaw}=a,t=a.time+=dt;
  if(a.leaving)return;
  const mark=(next,label)=>{if(a.stage!==next){a.stage=next;state.returnStage=next;onStatus(label);}};
  if(t<2.25){
   mark('reel','Dad reels in his line.');
   const g=smooth(0,2.25,t);
   crank.quaternion.copy(crankBase).multiply(crankStep.setFromAxisAngle(crankAxis,-g*Math.PI*8));
   group.updateMatrixWorld(true);
   tip.localToWorld(tipP.set(0,.35,0));float.getWorldPosition(floatp);lineEnd.copy(floatp).lerp(tipP,g);
   lineP.set([tipP.x,tipP.y,tipP.z,(tipP.x+lineEnd.x)/2,(tipP.y+lineEnd.y)/2-.06*(1-g),(tipP.z+lineEnd.z)/2,lineEnd.x,lineEnd.y,lineEnd.z]);
   lineGeo.attributes.position.needsUpdate=true;
   float.visible=g<.90;line.visible=g<.99;ripple.visible=false; bass.visible=false;
  }else if(t<packEnd){
   line.visible=float.visible=false;
   const stand=smooth(2.25,4.24,t);
   const heading=route.yaw(0),delta=Math.atan2(Math.sin(heading-yaw),Math.cos(heading-yaw));
   const rotate=smooth(10.65,packEnd,t);
   rig.base(site.x,site.z,yaw+delta*rotate,seated,site.y,stand,rig.rest);
   if(stand>.01){rig.shift(-.035*stand,.08*Math.sin(stand*Math.PI));rig.placeFeet(.17*(1-rotate)+.02*rotate);}
   const window=(a,b,c,d)=>smooth(a,b,t)*(1-smooth(c,d,t));
   const bend=window(4.15,4.98,5.45,6.02)*.49+window(6.08,6.70,7.16,7.65)*.51+window(7.73,8.35,8.83,9.26)*.50+window(9.28,9.94,10.45,11.35)*.56;
   if(bend){rig.shift(-.19*bend,.12*bend);rig.turn('spine2',rig.side(),bend);rig.placeFeet(.15);}
   const left=rig.local(.29,.85,.125),right=rig.local(-.30,.76,.047);
   const grasp=(v,x,y,z,w)=>v.lerp(rig.local(x,y,z),w);
   if(t<4.24)mark('stand','Dad gets up from his chair.');
   else if(t<6.06){
    mark('rods','Dad gathers his three rods.');
    const w=window(4.15,5.02,5.49,6.0);
    grasp(left,-.40,.46,.40,w);
   }else if(t<7.68){
    mark('net','Dad picks up his landing net.');
    grasp(right,.63,.20,-.27,window(6.06,6.71,7.14,7.63));
   }else if(t<9.30){
    mark('chairs','Dad folds the two chairs.');
    const w=window(7.69,8.30,8.85,9.25);
    grasp(left,.08,.48,.05,w);grasp(right,-.41,.44,.38,w);
   }else{
    mark('tackle','Dad picks up his tackle box and thermos.');
    grasp(right,.51,.31,.24,window(9.30,9.92,10.44,11.33));
   }
   if(t>=3.80)rig.hands(left,right);
   a.rod.visible=spareRods.visible=t<5.25;
   net.visible=t<6.94;
   chair.visible=spareChair.visible=t<8.57;
   for(const n of ['RodRest','NetRest']){const o=find(n);if(o)o.visible=t<8.57;}
   thermos.visible=boxProps.visible=t<10.25;
   pack.shoulders.visible=t>=5.25;pack.pieces.net.visible=t>=6.94;pack.pieces.chairs.visible=t>=8.57;
   pack.tackle.visible=t>=10.25;
   carryPack(rig,pack);
  }else{
   mark('walk','Dad is taking the trail back to camp.');
   const {d,span}=walkDistance(t-packEnd,route.length);
   rig.walk(route,d);carryPack(rig,pack);
   if(t-packEnd>=span&&!a.leaving){a.leaving=true;mark('crossing','Following Dad through the woods…');onCamp(CAMP_URL);}
  }
  onFollow(group,t,a.stage);
 }
 function update(dt){
  restoreGlance();
  const step=Number.isFinite(dt)?Math.max(0,Math.min(.1,dt)):0;
  if(returnMotion||(returnRequested&&state.mode==='waiting')){
   returnTick(step);return;
  }
  cycle.update(step);elapsed=state.now;
  const t=state.t,next=state.mode;
  // Restore per-frame prop offsets before evaluating the rig; no accumulation.
  float.position.copy(floatBase);
  if(cranking){crank.quaternion.copy(crankBase);cranking=false;}
  if(next!==phase){
   if(next==='bite'){
    ba.reset().setEffectiveWeight(1).play();
    wa.crossFadeTo(ba,.22,false);
    onStatus('The bobber dipped. Dad is setting the hook.');
   }else if(next==='reel'){
    onStatus('A fish is on. Dad is reeling it in.');
   }else if(next==='land'){
    onStatus('Dad caught a bass.');
   }else if(next==='release'){
    onStatus('Dad lets the bass go.');
   }else if(next==='reset'){
    wa.reset().setEffectiveWeight(1).play();
    ba.paused=true; // sustain the last rod pose until the wait clip blends in
    ba.crossFadeTo(wa,.38,false);
    onStatus(state.landed?'Dad sets his line again.':'The fish got away. Dad settles back in.');
   }else if(next==='waiting'){
    ba.stop();
    onStatus('Dad is watching the bobber.');
   }
   phase=next;
  }
  bm.update(step);floatBase.copy(float.position);
  // After the existing two-second clip, use its sustained rod-lift pose.
  // The seated rig is unchanged; reel and fish are procedural.
  const reeling=next==='reel', landed=next==='land', releasing=next==='release', resetting=next==='reset';
  const reelProgress=reeling?ease(0,bites.reel,t):landed||releasing?1:0;
  const reset=resetting?ease(0,bites.reset,t):0;
  const rodReset=resetting?(state.landed?1-reset:0):reelProgress;
  float.position.y+=finishFloatY;
  float.position.z+=finishFloatZ;
  if(reeling||landed||releasing||resetting){
   // Independent shoreline positions avoid blending a floating bobber through sand.
   float.position.y=waterline+.012*Math.sin(elapsed*4);
   float.position.z=keepBase.z+(landingZ-keepBase.z)*rodReset;
   if(resetting&&state.landed)float.position.y+=.34*Math.sin(Math.PI*reset);
  }
  if(reeling){
   crankBase.copy(crank.quaternion);cranking=true;
   // Four complete turns, easing in/out so there is no snap at either end.
   crank.quaternion.multiply(crankStep.setFromAxisAngle(crankAxis,-Math.PI*8*reelProgress));
  }
  animateGlance(step);
  net.position.set(.68,.065,-.48);net.quaternion.setFromEuler(new T.Euler(Math.PI*.5,Math.PI*.5,0,"YXZ"));
  bass.visible=reeling||landed||releasing;
  if(bass.visible){
   const thrash=(releasing?1-ease(0,bites.release,t):1)*Math.sin(elapsed*16);
   const rise=reeling?ease(.72,1,reelProgress):landed?1:1-ease(0,.5,t);
   const swimAway=releasing?ease(0,bites.release,t):0;
   bass.position.set(float.position.x+.075*thrash+.42*swimAway,
     waterline-.16+.33*rise-.27*swimAway+.035*thrash,
     float.position.z+.13+.60*swimAway);
   bass.scale.setScalar(.85*(1-ease(.84,1,swimAway)));
   bass.rotation.set(.11*thrash,.19*thrash+Math.PI*swimAway,.19*thrash);
  }
  group.updateMatrixWorld(true);
  tip.localToWorld(tipP.set(0,.48,0));float.getWorldPosition(floatp);
  lineEnd.copy(floatp);lineEnd.y+=.014;
  if(reeling||landed){bass.getWorldPosition(fishEnd);lineEnd.lerp(fishEnd,ease(.58,1,reelProgress));}
  if(releasing){bass.getWorldPosition(fishEnd);lineEnd.lerp(fishEnd,1-ease(0,.36,t));}
  const sag=(reeling||landed)?.025:.11;
  lineP[0]=tipP.x;lineP[1]=tipP.y;lineP[2]=tipP.z;
  lineP[3]=(tipP.x+lineEnd.x)*.5;lineP[4]=(tipP.y+lineEnd.y)*.5-sag;lineP[5]=(tipP.z+lineEnd.z)*.5;
  lineP[6]=lineEnd.x;lineP[7]=lineEnd.y;lineP[8]=lineEnd.z;
  lineGeo.attributes.position.needsUpdate=true;
  const splash=next==='bite'?t-.28:landed?t:releasing?t-.16:-1;
  ripple.visible=splash>=0&&splash<1.1;
  if(ripple.visible){
   const r=.055+.37*ease(0,1.1,splash);ripple.scale.set(r,r,r);ripple.position.set(floatp.x,.021,floatp.z);
   ringMat.opacity=.54*ease(0,.12,splash)*(1-ease(.22,1.1,splash));
  }
 }
 bm.update(0);floatBase.copy(float.position);
 update(0);onStatus('Dad is watching the bobber.');
 return {site,update,state,trigger,requestReturn};
}
