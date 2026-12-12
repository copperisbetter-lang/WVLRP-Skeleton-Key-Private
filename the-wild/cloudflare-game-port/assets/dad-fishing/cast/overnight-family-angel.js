import { easedDistance, gaitProfile, stepAt, travelWeight } from './kid-gait.mjs';
// Follow-up blocking after the angel. All surface paths stay on dry sand,
// and none of this changes the character files, outfits or authored clips.
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
const angle=(a,b)=>Math.atan2(b.x-a.x,b.z-a.z);
const liftAngle=(a,b)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a));
export const familyAngelDuration=38.1;
const LEAVE=10.9, RUN_END=17.6, SWIM_START=20.35, SWIM_END=25.9, BEACH=28.6, CASTLE=36.55;

function motion({T,actor,physics,relaxedArms=false}){
 const {model,anchor}=actor, origPoint=anchor.position.clone(),origQ=anchor.quaternion.clone();
 const bones=[], by={};model.traverse(b=>{if(b.isBone){bones.push(b);by[b.name]=b;}});
 const record=()=>bones.map(b=>[b.position.clone(),b.quaternion.clone(),b.scale.clone()]);
 const put=pose=>pose.forEach(([p,q,s],i)=>{bones[i].position.copy(p);bones[i].quaternion.copy(q);bones[i].scale.copy(s);});
 const entered=record(),skeletons=new Set();model.traverse(o=>{if(o.isSkinnedMesh)skeletons.add(o.skeleton);});
 for(const sk of skeletons)sk.pose();
 const rest=record();anchor.updateMatrixWorld(true);
 const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),up=v(0,1,0);
 const gp=b=>b.getWorldPosition(v());
 const size=Math.max(.6,Math.min(1.4,gp(by.head).y-gp(by.foot_l).y));
 const heel={l:gp(by.foot_l).y-anchor.position.y,r:gp(by.foot_r).y-anchor.position.y};
 put(entered);anchor.updateMatrixWorld(true);
 const yaw0=Math.atan2(v(0,0,1).applyQuaternion(origQ).x,v(0,0,1).applyQuaternion(origQ).z);
 const worldQ=(b,q)=>{b.quaternion.copy(b.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(q));b.updateWorldMatrix(false,true);};
 const aim=(b,child,target)=>{const o=gp(b),d=gp(child).sub(o),t=target.clone().sub(o);if(d.lengthSq()*t.lengthSq()>1e-12)worldQ(b,new T.Quaternion().setFromUnitVectors(d.normalize(),t.normalize()).multiply(b.getWorldQuaternion(new T.Quaternion())));};
 function ik(a,b,c,target,pole){
  const o=gp(a),k=gp(b),end=gp(c), d=target.clone().sub(o),aa=o.distanceTo(k),bb=k.distanceTo(end);
  if(aa<.001||bb<.001||d.lengthSq()<1e-8)return;const len=clamp(d.length(),Math.abs(aa-bb)+.002,aa+bb-.002);
  d.normalize();const off=pole.clone().addScaledVector(d,-d.dot(pole));if(off.lengthSq()<1e-8)return;
  const p=(aa*aa-bb*bb+len*len)/(2*len),mid=o.clone().addScaledVector(d,p).addScaledVector(off.normalize(),Math.sqrt(Math.max(0,aa*aa-p*p)));
  aim(a,b,mid);aim(b,c,o.addScaledVector(d,len));
 }
 function base(pos,yaw){
  put(rest);anchor.position.set(pos.x,physics.ground(pos.x,pos.z)+.013,pos.z);
  anchor.quaternion.setFromAxisAngle(up,yaw);anchor.updateMatrixWorld(true);
 }
 const local=(x,y,z)=>anchor.localToWorld(v(x,y,z));
 function hip(y,z){
  const b=by.pelvis,p=gp(b);p.y+=y;p.addScaledVector(v(0,0,1).applyQuaternion(anchor.quaternion),z);b.position.copy(b.parent.worldToLocal(p));b.updateWorldMatrix(false,true);
 }
 function leg(s,goal,pole,pitch=0){
  const foot=by['foot_'+s],q=foot.getWorldQuaternion(new T.Quaternion());
  if(pitch){
   const ball=gp(by['ball_'+s]).sub(gp(foot));
   const rot=new T.Quaternion().setFromAxisAngle(v(pole.z,0,-pole.x),pitch);
   const rotated=ball.clone().applyQuaternion(rot);
   // Handoff to the toe when pushing off; no downward toe penetration.
   goal.y+=Math.max(0,ball.y-rotated.y);q.premultiply(rot);
  }
  ik(by['thigh_'+s],by['calf_'+s],foot,goal,pole);worldQ(foot,q);
 }
 function arm(s,goal,pole){ik(by['upperarm_'+s],by['lowerarm_'+s],by['hand_'+s],goal,pole);}
 // Set the two limb segments directly in the body’s front/back plane.
 // The generic hand-target solver bends toward an outward pole, which flares
 // this child's elbows whenever the target gets close to her torso.
 function travelArm(s,side,f,r,swing,mov,run){
  const upper=by['upperarm_'+s], elbow=by['lowerarm_'+s], hand=by['hand_'+s];
  const angle=-(run?.46:.27)*swing*mov-(run?.105:.028)*mov;
  const flex=.18+mov*(run?.98:.31)+swing*mov*(run?.11:.08);
  const fore=angle+flex;
  const u=v(0,-Math.cos(angle),0).addScaledVector(f,Math.sin(angle)).addScaledVector(r,side*.105);
  const a=v(0,-Math.cos(fore),0).addScaledVector(f,Math.sin(fore)).addScaledVector(r,side*(-.046+.018*swing*mov));
  aim(upper,elbow,gp(upper).add(u));
  aim(elbow,hand,gp(elbow).add(a));
 }
 function settle({pos,yaw,travel=0,span=0,speed=0,run=false,look,point=0,crouch=0,route=null}){
  base(pos,yaw);
  const f=v(Math.sin(yaw),0,Math.cos(yaw)),r=v(f.z,0,-f.x);
  const gait=route?gaitProfile(span,route.seconds,size,run?'run':'walk'):null;
  const cycle=gait?travel/gait.stride*Math.PI*2:0;
  const mov=gait?travelWeight(travel,span,gait.stride):0;
  // Walking rises over the support foot; running dips on contact and rebounds.
  const bob=run?-.033*Math.cos(cycle*2-Math.PI*.20):.018*Math.cos(cycle*2-Math.PI*1.25);
  hip(size*(-.022-(run?.043:.023)*mov-crouch*.34+bob*mov),crouch*.13*size);
  const pitch=(run?.12:.034)*mov+crouch*.53;
  const yawSway=Math.sin(cycle)*mov*(run?.095:.071);
  if(pitch||yawSway){
   const b=by.spine_01;
   const tilt=new T.Quaternion().setFromAxisAngle(r,pitch);
   worldQ(b,new T.Quaternion().setFromAxisAngle(up,yawSway).multiply(tilt).multiply(b.getWorldQuaternion(new T.Quaternion())));
  }
  const heading=route?.yaw??yaw, course=v(Math.sin(heading),0,Math.cos(heading)), side=v(course.z,0,-course.x);
  for(const [s,direction,off] of [['l',1,0],['r',-1,.5]]){
   const stride=gait?stepAt(travel,off,gait):null;
   const step=local(direction*.081*size,0,crouch*.077*size);
   if(stride){
    const pl=clamp(stride.distance,0,span);
    step.x+=(route.x+course.x*pl+side.x*direction*.081*size-step.x)*mov;
    step.z+=(route.z+course.z*pl+side.z*direction*.081*size-step.z)*mov;
   }
   step.y=physics.ground(step.x,step.z)+clamp(heel[s],.038,.12)+(stride?.lift??0)*mov;
   leg(s,step,f,(stride?.pitch??0)*mov);
   const swing=Math.cos((stride?.u??0)*Math.PI*2);
   if(relaxedArms&&(gait||(!crouch&&!(s==='r'&&point>0&&look)))){
    travelArm(s,direction,f,r,gait?swing:0,mov,run);
    continue;
   }
   // Opposite arm leads the stepping leg; elbows stay comfortably bent.
   const hand=local(direction*.184*size,size*(.467+(run?.165:.038)*mov+.035*swing*mov),
    size*(.032+(run?.075:0)*mov-swing*(run?.156:.105)*mov+crouch*.27));
   if(s==='r'&&point>0&&look){const mark=v(look.x,anchor.position.y+.38*size,look.z);const shoulder=gp(by.upperarm_r);mark.sub(shoulder).normalize().multiplyScalar(size*.44).add(shoulder);hand.lerp(mark,point);}
   arm(s,hand,r.clone().multiplyScalar(direction).addScaledVector(f,-.6));
  }
  if(look){
   const h=by.head, p=gp(h), toward=v(look.x-p.x,(look.y??p.y)-p.y,look.z-p.z);
   const dy=clamp(liftAngle(yaw,Math.atan2(toward.x,toward.z))-yaw,-.72,.72);
   const down=clamp(-Math.atan2(toward.y,Math.max(.12,Math.hypot(toward.x,toward.z))),-.26,.58);
   const q=h.getWorldQuaternion(new T.Quaternion());
   worldQ(h,new T.Quaternion().setFromAxisAngle(up,dy).multiply(new T.Quaternion().setFromAxisAngle(r,down)).multiply(q));
  }
 }
 function rise(t,turn,child=false){
  const sec=child?1.32:1.60, u=clamp(t/sec), yaw=yaw0+(liftAngle(yaw0,turn)-yaw0)*ease((u-.34)/.66);
  settle({pos:origPoint,yaw,crouch:.77*(1-ease((u-.46)/.54))});
  const q=ease(u/(child?.56:.62));const ap=anchor.position.clone(),aq=anchor.quaternion.clone(),future=record();
  anchor.position.copy(origPoint).lerp(ap,q);anchor.quaternion.copy(origQ).slerp(aq,q);
  entered.forEach(([a,b,c],i)=>{bones[i].position.copy(a).lerp(future[i][0],q);bones[i].quaternion.copy(b).slerp(future[i][1],q);bones[i].scale.copy(c).lerp(future[i][2],q);});
  anchor.updateMatrixWorld(true);
  const forward=v(Math.sin(yaw),0,Math.cos(yaw));
  for(const s of ['l','r']){
   const foot=by['foot_'+s],toe=by['ball_'+s],at=gp(foot),tip=gp(toe);
   const floor=physics.ground(at.x,at.z),toeFloor=physics.ground(tip.x,tip.z);
   const lift=Math.max(0,floor+.027-at.y,toeFloor+.010-tip.y);
   if(lift>.001){at.y+=lift*ease(u/.22);leg(s,at,forward);}
  }
 }
 function restoreInto(to,yaw,mix){
  settle({pos:to,yaw});
  if(mix<=0)return;
  const here=record();
  anchor.position.lerp(origPoint,mix);anchor.quaternion.slerp(origQ,mix);
  entered.forEach(([p,q,s],i)=>{bones[i].position.copy(here[i][0]).lerp(p,mix);bones[i].quaternion.copy(here[i][1]).slerp(q,mix);bones[i].scale.copy(here[i][2]).lerp(s,mix);});
  anchor.updateMatrixWorld(true);
 }
 function swim(pos,yaw,t,blend){
  // Keep the head above the water and use the same skeleton and outfit.
  const f=v(Math.sin(yaw),0,Math.cos(yaw)),r=v(f.z,0,-f.x);
  const pitch=.99*blend, q=new T.Quaternion().setFromAxisAngle(r,pitch);
  put(rest);anchor.position.copy(pos);anchor.quaternion.copy(q.multiply(new T.Quaternion().setFromAxisAngle(up,yaw)));anchor.updateMatrixWorld(true);
  const h=gp(by.head), wetY=.12+.023*Math.cos(t*5.3);
  const dryY=h.y;
  anchor.position.y+=((1-blend)*dryY+blend*wetY)-h.y;anchor.updateMatrixWorld(true);
  // A short, gentle breaststroke with an underwater kick.
  const phase=t*5.25, sweep=(1-Math.cos(phase))*.5;
  for(const [s,d] of [['l',1],['r',-1]]){
   const goal=local(d*size*(.085+.205*sweep),size*(.70-.24*sweep),size*(.16+.10*sweep));
   const neutral=local(d*size*.20,size*.48,size*.04);
   arm(s,neutral.lerp(goal,blend),r.clone().multiplyScalar(d).addScaledVector(f,-.29));
   const kick=local(d*size*(.092+.067*sweep*blend),size*.025*sweep*blend,size*(-.018-.115*sweep*blend));
   leg(s,kick,f);
  }
  const head=by.head, hq=head.getWorldQuaternion(new T.Quaternion());
  worldQ(head,new T.Quaternion().setFromAxisAngle(r,-.77*blend).multiply(hq));
 }
 function reset(){anchor.position.copy(origPoint);anchor.quaternion.copy(origQ);put(entered);anchor.updateMatrixWorld(true);}
 return {settle,rise,reset,restoreInto,swim,origin:origPoint};

}

export function makeFamilyAngel({T,child,parents,physics,scene}){
 const p=(x,z)=>new T.Vector3(x,physics.ground(x,z),z);
 const center=child.anchor.position.clone(), mark=p(center.x,center.z);
 const invite=p(-3.12,87.66), lead=p(-.95,86.47);
 const dry=p(-2.75,74.0), inlet=p(-2.75,70.45), out=p(-.84,70.42), sprintBack=p(-.82,85.80);
 const home=p(child.slot.x,child.slot.z);
 const ripple=new T.Mesh(new T.RingGeometry(.19,.22,24),new T.MeshBasicMaterial({color:0xa9d7db,transparent:true,opacity:.30,depthWrite:false,side:T.DoubleSide}));
 ripple.rotation.x=-Math.PI/2;ripple.visible=false;scene.add(ripple);
 const wetPath=u=>{const r=inlet.clone().lerp(out,u);r.z-=.57*Math.sin(u*Math.PI);r.y=physics.ground(r.x,r.z);return r;};
 const valid=Array.from({length:25},(_,i)=>wetPath(i/24)).every(q=>q.y<-.29&&q.y>-.78&&physics.rocks.every(o=>Math.hypot(q.x-o.x,q.z-o.z)>o.r+.35));
 if(!valid)throw Error('Shallow swim path did not pass lake terrain check');

 const childPose=motion({T,actor:child,physics,relaxedArms:true});
 const adults=parents.map(actor=>{
  const m=motion({T,actor,physics});
  const pos=actor.key.startsWith('woman')?p(-2.75,86.97):p(-1.53,88.23);
  return {actor,m,pos,look:p(mark.x,mark.z)};
 });
 const lengths=[center.distanceTo(invite),invite.distanceTo(lead)];
 const info={label:'Getting up',focus:center.toArray(),elapsed:0};
 const path=(a,b,u)=>a.clone().lerp(b,clamp(u));
 // Sine ramp eases the first/last steps without dragging feet through the stop.
 const progress=easedDistance;
 function travel(m,a,b,t,seconds,run,look=null,turnTo=null){
  const frac=progress(t/seconds), d=Math.hypot(a.x-b.x,a.z-b.z), yaw=angle(a,b);
  const end=turnTo?yaw+(liftAngle(yaw,angle(b,turnTo))-yaw)*ease((frac-.86)/.14):yaw;
  m.settle({pos:path(a,b,frac),yaw:end,travel:d*frac,span:d,speed:d/seconds,run,look,route:{x:a.x,z:a.z,yaw,seconds}});
 }
 function update(t){
  info.elapsed=t;
  if(t<1.32){childPose.rise(t,angle(center,invite),true);info.label='Young Explorer gets up';}
  else if(t<3.12){travel(childPose,center,invite,t-1.32,1.80,true,adults[0]?.m.origin,adults[0]?.m.origin);info.label='Young Explorer runs to her parents';}
  else if(t<5.32){
   const side=adults[0]?.m.origin??p(-3.91,89.23),face=angle(invite,side);
   childPose.settle({pos:invite,yaw:face,look:side.clone().add(new T.Vector3(0,.73,0)),point:ease((t-3.20)/.34)*(1-ease((t-4.54)/.55))});
   info.label=t<3.72?'Come see my sand angel!':'Her parents get up';
  }else if(t<8.22){
   travel(childPose,invite,lead,t-5.32,2.44,false,mark,mark);
   info.label='She leads her parents to the sand angel';
  }else if(t<LEAVE){
   childPose.settle({pos:lead,yaw:angle(lead,mark),look:mark,point:.78*ease((t-8.22)/.52)*(1-ease((t-9.80)/.65))});
   info.label='Her parents look at the sand angel';
  }else if(t<RUN_END){
   travel(childPose,lead,dry,t-LEAVE,RUN_END-LEAVE,true,null,inlet);
   info.label=t<13.6?'Her parents return to their towel':'Young Explorer runs toward the water';
  }else if(t<SWIM_START){
   const u=clamp((t-RUN_END)/(SWIM_START-RUN_END)), v=dry.clone().lerp(inlet,progress(u));v.y=physics.ground(v.x,v.z);
   if(u<.78)travel(childPose,dry,inlet,t-RUN_END,SWIM_START-RUN_END,false);
   else childPose.swim(v,liftAngle(angle(dry,inlet),angle(inlet,wetPath(.06)))*ease((u-.78)/.22)+angle(dry,inlet)*(1-ease((u-.78)/.22)),t-SWIM_START,ease((u-.78)/.22));
   info.label='She wades into the shallows';
  }else if(t<SWIM_END){
   const u=progress((t-SWIM_START)/(SWIM_END-SWIM_START)),v=wetPath(u);
   const heading=angle(wetPath(Math.max(0,u-.012)),wetPath(Math.min(1,u+.012)));
   childPose.swim(v,liftAngle(heading,angle(out,dry))*ease((u-.88)/.12)+heading*(1-ease((u-.88)/.12)),t-SWIM_START,1);
   ripple.visible=true;ripple.position.set(v.x,.023,v.z);ripple.scale.setScalar(1.1+.32*Math.sin((t-SWIM_START)*5.25));ripple.material.opacity=.22+.07*Math.sin(t*5.25);
   info.label='She swims along the shoreline';
  }else if(t<BEACH){
   const u=clamp((t-SWIM_END)/(BEACH-SWIM_END)),v=out.clone().lerp(dry,progress(u));v.y=physics.ground(v.x,v.z);
   ripple.visible=false;
   if(u<.30)childPose.swim(v,angle(out,dry),t-SWIM_START,1-ease(u/.30));
   else travel(childPose,out,dry,t-SWIM_END,BEACH-SWIM_END,false,null,sprintBack);
   info.label='She comes back out of the water';
  }else if(t<CASTLE){
   const jog=.84*(CASTLE-BEACH), walk=CASTLE-BEACH-jog, elapsed=t-BEACH;
   if(elapsed<jog)travel(childPose,dry,sprintBack,elapsed,jog,true,null,home);
   else travel(childPose,sprintBack,home,elapsed-jog,walk,false,null,mark);
   info.label='Young Explorer runs back to the sandcastle';
  }else{
   childPose.settle({pos:home,yaw:child.slot.yaw,look:mark,crouch:.74*ease((t-CASTLE)/(familyAngelDuration-CASTLE))});
   info.label='Back playing with her friends';
  }
  const f=child.anchor.position.clone().add(new T.Vector3(0,.65,0));
  adults.forEach(({actor,m,pos,look},i)=>{
   const start=3.58+i*.25, go=5.43+i*.26, duration=2.75;
   if(t>=start){
    if(!actor.guided&&t<LEAVE+i*.35+4){actor.greeting.restore();actor.guided=true;}
    if(t<go)m.rise(t-start,angle(m.origin,pos));
    else if(t<go+duration)travel(m,m.origin,pos,t-go,duration,false,look,look);
    else if(t<LEAVE+i*.35)m.settle({pos,yaw:angle(pos,look),look});
    else if(t<LEAVE+i*.35+2.65)travel(m,pos,m.origin,t-LEAVE-i*.35,2.65,false,null,lead);
    else if(t<LEAVE+i*.35+4){
     m.restoreInto(m.origin,angle(m.origin,lead),ease((t-LEAVE-i*.35-2.65)/1.35));
    }else if(actor.guided){m.reset();actor.guided=false;}
   }
   if(t>=3.02&&t<LEAVE)f.addScaledVector(actor.anchor.position.clone().sub(f),.26);
  });
  info.focus=f.toArray();
 }
 function clearRipple(){scene.remove(ripple);ripple.geometry.dispose();ripple.material.dispose();}
 function reset(){childPose.reset();for(const {actor,m} of adults){actor.guided=false;m.reset();}clearRipple();}
 function finish(){
  child.anchor.position.set(home.x,home.y+.005,home.z);
  child.anchor.quaternion.setFromAxisAngle(new T.Vector3(0,1,0),child.slot.yaw);child.anchor.updateMatrixWorld(true);
  clearRipple();
 }
 return {update,reset,finish,info,lengths};
}
