// Young Explorer's non-destructive, procedural play layer. It runs after the
// sand-play mixer and restores that mixer pose before the next tick.
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const ease=x=>{const v=clamp(x);return v*v*(3-2*v);};
const mix=(a,b,q)=>a+(b-a)*q;
const PI=Math.PI;
const crawlDuration=4.7, rollDuration=1.65;
export function makeBlondeActivities({T,model,anchor,physics,scene}){
 const get=s=>model.getObjectByName(s), trunk=['pelvis','spine_01','spine_02','spine_03','neck_01','head'];
 const limb=['upperarm','lowerarm','hand','thigh','calf','foot','ball'];
 const names=[...trunk,...['l','r'].flatMap(s=>['clavicle',...limb].map(x=>x+'_'+s))];
 const by=Object.fromEntries(names.map(x=>[x,get(x)]));
 if(names.some(x=>!by[x]))throw new Error('Young Explorer play rig is missing '+names.filter(x=>!by[x]).join(', '));
 const joints=names.map(x=>by[x]), q=(...x)=>new T.Quaternion(...x), v=(...x)=>new T.Vector3(...x);
 const ax=v(1,0,0),up=v(0,1,0),home=anchor.position.clone(),homeQ=anchor.quaternion.clone();
 const rest=new Map(joints.map(b=>[b,b.quaternion.clone()]));
 const record=joints.map(b=>({b,p:v(),q:q()}));
 const originQ=q(), invQ=q(), wQ=q(), dQ=q(), tilt=q(), relativePelvis=q(), tempQ=q();
 const a=v(),b=v(),c=v(),ray=v(),bend=v(),target=v(),helper=v(),v1=v(),v2=v(),wanted=v(),desired=v(),tmp=v();
 const legReach=Object.fromEntries(['l','r'].map(side=>{const t=by['thigh_'+side].getWorldPosition(v()),k=by['calf_'+side].getWorldPosition(v()),f=by['foot_'+side].getWorldPosition(v());return [side,t.distanceTo(k)+k.distanceTo(f)];}));
 const forward=v(0,0,1).applyQuaternion(homeQ);
 // A short, clear lane away from the sandcastle and other children.
 const dx=-1.20,dz=.27, lane=Math.hypot(dx,dz), exitYaw=Math.atan2(dx,dz);
 const homeYaw=Math.atan2(forward.x,forward.z);
 const yawDelta=Math.atan2(Math.sin(exitYaw-homeYaw),Math.cos(exitYaw-homeYaw));
 let overridden=false,mark=null,lastPhase='';
 const state={phase:'idle',mark:false,travel:0,turn:0};
 anchor.updateWorldMatrix(true,true);anchor.getWorldQuaternion(originQ);
 relativePelvis.copy(originQ).invert().multiply(by.pelvis.getWorldQuaternion(q()));
 function restore(){
  if(!overridden)return;
  anchor.position.copy(home);anchor.quaternion.copy(homeQ);
  for(const p of record){p.b.position.copy(p.p);p.b.quaternion.copy(p.q);}
  overridden=false;anchor.updateWorldMatrix(true,true);
 }
 function reset(){
  restore();lastPhase='';state.phase='idle';state.travel=0;state.turn=0;state.mark=false;
  if(mark){scene.remove(mark);mark.geometry.dispose();mark.material.dispose();mark=null;}
 }
 function local(x,y,z,out){return anchor.localToWorld(out.set(x,y,z));}
 function place(progress,turn){
  const x=home.x+dx*progress,z=home.z+dz*progress;
  const y=physics.ground(x,z);
  anchor.position.set(x,Number.isFinite(y)?y+.007:home.y,z);
  const l=.14,f1=physics.ground(x+l,z),f2=physics.ground(x-l,z),f3=physics.ground(x,z+l),f4=physics.ground(x,z-l);
  helper.set(-(f1-f2)/(l*2),1,-(f3-f4)/(l*2)).normalize();
  if(!Number.isFinite(helper.x))helper.copy(up);
  anchor.quaternion.setFromUnitVectors(up,helper).multiply(tempQ.setFromAxisAngle(up,homeYaw+yawDelta*turn));
  anchor.updateWorldMatrix(true,true);anchor.getWorldQuaternion(originQ);
 }
 function worldRotation(node,orientation){
  node.parent.getWorldQuaternion(invQ).invert();node.quaternion.copy(invQ).multiply(orientation);node.updateWorldMatrix(false,false);
 }
 function pointBone(node,to,current,goal){
  node.getWorldPosition(v1);to.getWorldPosition(v2);v2.sub(v1).normalize();wanted.copy(goal).sub(v1).normalize();
  if(v2.lengthSq()<.1||wanted.lengthSq()<.1)return;
  node.getWorldQuaternion(wQ);wQ.premultiply(dQ.setFromUnitVectors(v2,wanted));worldRotation(node,wQ);
 }
 // Analytic two-segment IK: a stable pole controls which way the knee/elbow
 // bends, and targets are kept inside the physical length of the two bones.
 function ik(one,two,end,tx,ty,tz,px,py,pz){
  one.getWorldPosition(a);two.getWorldPosition(b);end.getWorldPosition(c);
  const len1=a.distanceTo(b),len2=b.distanceTo(c);
  local(tx,ty,tz,target);
  ray.copy(target).sub(a);
  const dist=clamp(ray.length(),Math.abs(len1-len2)+.003,len1+len2-.004);
  ray.normalize();
  bend.set(px,py,pz).applyQuaternion(originQ);bend.addScaledVector(ray,-bend.dot(ray));
  if(bend.lengthSq()<1e-5){bend.copy(up);bend.addScaledVector(ray,-bend.dot(ray));}
  bend.normalize();
  const mid=(len1*len1-len2*len2+dist*dist)/(2*dist);
  desired.copy(a).addScaledVector(ray,mid).addScaledVector(bend,Math.sqrt(Math.max(0,len1*len1-mid*mid)));
  target.copy(a).addScaledVector(ray,dist);
  pointBone(one,two,null,desired);
  pointBone(two,end,null,target);
 }
 function bodyAt(x,y,z,pitch,holdHead){
  for(const j of joints)j.quaternion.copy(rest.get(j));
  anchor.updateWorldMatrix(true,true);
  local(x,y,z,helper);by.pelvis.parent.worldToLocal(helper);by.pelvis.position.copy(helper);
  const bodyQ=wQ.copy(originQ).multiply(tilt.setFromAxisAngle(ax,pitch)).multiply(relativePelvis);
  worldRotation(by.pelvis,bodyQ);
  if(holdHead!==null){
   wQ.copy(originQ).multiply(tilt.setFromAxisAngle(ax,holdHead));
   worldRotation(by.head,wQ);
  }
 }
 function gait(t,offset){
  const u=((t/1.04+offset)%1+1)%1;
  if(u<.59)return [.132-.266*u/.59,0];
  const f=(u-.59)/.41;
  return [-.134+.266*ease(f),Math.sin(PI*f)];
 }
 function crawl(t){
  const moving=ease((t-.70)/.48)*(1-ease((t-4.32)/.36));
  const p=ease((t-.59)/(crawlDuration-.59));
  place(p,ease(t/.79));
  const motionT=Math.max(0,t-.75),cycle=motionT*PI*2/1.04;
  bodyAt(Math.sin(cycle)*.012*moving,.292+Math.cos(cycle*2)*.006*moving,0,1.28,.245);
  for(const [side,s,offset] of [['l',1,0],['r',-1,.5]]){
   const [f,lift]=gait(motionT,offset),[k,kl]=gait(motionT,offset+.5);
   const hp=by['hand_'+side],knee=by['calf_'+side],foot=by['foot_'+side],toe=by['ball_'+side];
   ik(by['upperarm_'+side],by['lowerarm_'+side],hp,s*.139,.048+.103*lift*moving,.310+f*moving,s*.35,.16,-1);
   // Bend the lower leg toward its moving ankle while the knee alternates support.
   const kneeZ=.073+k*.72*moving,kneeY=.052+kl*.035*moving;
   local(s*.084,kneeY,kneeZ,desired);
   pointBone(by['thigh_'+side],knee,null,desired);
   knee.getWorldPosition(tmp);anchor.worldToLocal(tmp);
   local(s*.098,.036+kl*.076*moving,tmp.z-.248,desired);
   pointBone(knee,foot,null,desired);
   foot.getWorldPosition(tmp);anchor.worldToLocal(tmp);local(s*.104,tmp.y-.018,tmp.z-.083,desired);pointBone(foot,toe,null,desired);
   // A soft palm orientation rather than swinging the fingers by the forearm.
   wQ.copy(originQ).multiply(tilt.setFromAxisAngle(ax,-1.31));wQ.multiply(tempQ.setFromAxisAngle(up,s*.16));
   worldRotation(hp,wQ);
  }
  state.travel=p*lane;state.turn=yawDelta*ease(t/.79);
  return ease(t/.88);
 }
 function createMark(){
  const geom=new T.BufferGeometry(), coords=[],faces=[];
  function drawFan(cx,cz,r0,r1,a0,a1,n,sign){
   const base=coords.length/3;
   for(let i=0;i<=n;i++){
    const ang=mix(a0,a1,i/n);
    for(const r of [r0,r1]){
     const t=local(cx+sign*Math.sin(ang)*r,0,cz+Math.cos(ang)*r,tmp);
     coords.push(t.x,physics.ground(t.x,t.z)+.009,t.z);
    }
    if(i>0){const k=base+2*(i-1);faces.push(k,k+1,k+2,k+1,k+3,k+2);}
   }
  }
  for(const s of [-1,1]){
   drawFan(s*.083,-.25,.11,.356,.27,2.65,22,s);
   drawFan(s*.058,.101,.22,.542,.018,.56,12,s);
  }
  drawFan(0,-.138,0,.117,0,2*PI,24,1);
  drawFan(0,-.320,0,.071,0,2*PI,22,1);
  geom.setAttribute('position',new T.Float32BufferAttribute(coords,3));geom.setIndex(faces);geom.computeVertexNormals();
  mark=new T.Mesh(geom,new T.MeshStandardMaterial({color:0x946d47,roughness:1,side:T.DoubleSide,transparent:true,opacity:0,depthWrite:false}));
  mark.name='Sand angel impression';mark.renderOrder=2;scene.add(mark);
 }
 function angel(t){
  place(1,1);
  const upT=ease(t/.67),down=ease((t-.57)/(rollDuration-.57)),flat=ease((t-1.15)/.50);
  // Come back onto her knees briefly, then sit and lower her shoulders.
  const pitch=mix(mix(1.28,.13,upT),-1.55,down);
  const y=mix(mix(.292,.345,upT),.104,down),z=mix(0,.111,ease(t/.85));
  bodyAt(0,y,z,pitch,mix(.245,-1.49,down));
  const draw=Math.max(0,t-rollDuration),stroke=Math.min(draw,1.72*3);
  const amplitude=.5-.5*Math.cos(stroke*(2*PI/1.72)),theta=mix(.22,2.56,amplitude);
  const startSweep=ease(draw/.20);
  for(const [side,s] of [['l',1],['r',-1]]){
   const arm=by['upperarm_'+side],wr=by['hand_'+side];
   arm.getWorldPosition(tmp);anchor.worldToLocal(tmp);
   const cx=tmp.x,cz=tmp.z,r=.287;
   const tx=mix(s*.132,cx+s*Math.sin(theta)*r,flat);
   const tz=mix(mix(.311,.16,upT),cz+Math.cos(theta)*r,flat);
   const ty=mix(mix(.048,.210,upT),.047+.014*Math.abs(Math.sin(theta)),flat);
   ik(arm,by['lowerarm_'+side],wr,tx,ty,tz,s*.45,.55,-.22);
   const thigh=by['thigh_'+side];
   thigh.getWorldPosition(tmp);anchor.worldToLocal(tmp);
   const ankleY=mix(.035,.052,flat);
   const stepAngle=.032+.49*amplitude*startSweep;
   const reach=Math.sqrt(Math.max(.001,(legReach[side]*.994)**2-(tmp.y-ankleY)**2));
   const ankleX=mix(s*.103,tmp.x+s*Math.sin(stepAngle)*reach,flat);
   const ankleZ=mix(mix(-.174,-.12,upT),tmp.z+Math.cos(stepAngle)*reach,down);
   ik(by['thigh_'+side],by['calf_'+side],by['foot_'+side],ankleX,ankleY,ankleZ,s*.19,1,.06);
   const foot=by['foot_'+side],toe=by['ball_'+side];foot.getWorldPosition(tmp);anchor.worldToLocal(tmp);
   local(tmp.x+s*.018*flat,tmp.y-.015+.035*flat,tmp.z+mix(-.083,.079,down),desired);pointBone(foot,toe,null,desired);
  }
  if(draw>.1&&!mark)createMark();
  if(mark){mark.material.opacity=.33*ease(draw/.82);state.mark=draw>.1;}
  state.travel=lane;state.turn=yawDelta;
  return 1;
 }
 function update(dt,t,phase){
  if(phase!=='crawl'&&phase!=='angel'){if(lastPhase)restore();lastPhase='';state.phase='idle';return false;}
  if(overridden)restore();
  for(const p of record){p.p.copy(p.b.position);p.q.copy(p.b.quaternion);}
  overridden=true;
  const blend=phase==='crawl'?crawl(Math.max(0,t)):angel(Math.max(0,t));
  if(blend<.999){for(const p of record){p.b.position.lerp(p.p,1-blend);p.b.quaternion.slerp(p.q,1-blend);}}
  lastPhase=phase;state.phase=phase;anchor.updateWorldMatrix(true,true);return true;
 }
 return {restore,reset,update,state,crawlDuration,rollDuration};
}
