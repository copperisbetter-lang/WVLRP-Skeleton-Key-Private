const eased=(v)=>{const x=Math.min(1,Math.max(0,v));return x*x*(3-2*x);};
const window=(a,b,c,d,x)=>eased((x-a)/(b-a))*eased((d-x)/(d-c));
export function makeSandToss({T,scene,physics,tosser,neighbors}){
 const {model,anchor}=tosser,upper=model.getObjectByName('upperarm_r'),lower=model.getObjectByName('lowerarm_r'),hand=model.getObjectByName('hand_r');
 if(!upper||!lower||!hand)throw Error('Sand toss arm or hand missing');
 const chest=model.getObjectByName('spine_01');
 const heads=neighbors.map(o=>o.model.getObjectByName('head')).filter(Boolean);
 const braces=neighbors.filter(o=>o.key!=='girl-5').map(o=>o.model.getObjectByName('spine_02')).filter(Boolean);
 const face=[];
 for(const o of neighbors)o.model.traverse(m=>{const i=m.morphTargetDictionary?.['Laughter smile'];if(Number.isInteger(i))face.push([m,i]);});
 const bones=[upper,lower,...(chest?[chest]:[]),...heads,...braces],rest=bones.map(()=>new T.Quaternion()),faces=face.map(()=>0);
 const qa=new T.Quaternion(),qb=new T.Quaternion(),axis=new T.Vector3(),up=new T.Vector3(0,1,0);
 const elbow=new T.Vector3(),p=new T.Vector3(),from=new T.Vector3(),to=new T.Vector3(),target=new T.Vector3(),base=new T.Vector3(),headPos=new T.Vector3();
 const origin=new T.Vector3(),scoop=new T.Vector3(),hold=new T.Vector3(),fling=new T.Vector3(),outward=new T.Vector3(.69,0,.724).normalize();
 let saved=false,released=false;
 const num=46,pos=new Float32Array(num*3),speeds=[],geom=new T.BufferGeometry();
 geom.setAttribute('position',new T.BufferAttribute(pos,3).setUsage(T.DynamicDrawUsage));
 for(let i=0;i<num;i++){
  const u=i*2.39996323,s=i/(num-1);
  speeds.push(new T.Vector3(outward.x*(.55+s*.58)+Math.cos(u)*(.09+.2*s),1.24+.69*((17*i)%43)/42,outward.z*(.55+s*.58)+Math.sin(u)*(.10+.22*s)));
 }
 const mat=new T.PointsMaterial({color:0xcaa574,size:.024,transparent:true,depthWrite:false,opacity:.93,sizeAttenuation:true});
 const cloud=new T.Points(geom,mat);cloud.name='One handful of airborne sand';cloud.frustumCulled=false;cloud.visible=false;scene.add(cloud);
 function applyWorldDelta(bone,q){
  if(bone.parent){bone.parent.getWorldQuaternion(qa);qb.copy(qa).invert();bone.quaternion.premultiply(qb.multiply(q).multiply(qa));}else bone.quaternion.premultiply(q);
  bone.updateWorldMatrix(false,true);
 }
 const turnQ=new T.Quaternion();
 function steerArm(aim,amount){
  if(amount<=0)return;
  hand.getWorldPosition(base);target.copy(base).lerp(aim,amount);
  for(let j=0;j<5;j++)for(const bone of [lower,upper]){
   bone.getWorldPosition(elbow);hand.getWorldPosition(p);
   from.copy(p).sub(elbow).normalize();to.copy(target).sub(elbow).normalize();
   if(!from.lengthSq()||!to.lengthSq())continue;
   turnQ.setFromUnitVectors(from,to);turnQ.slerp(qa.identity(),.14);
   applyWorldDelta(bone,turnQ);
  }
 }
 function restore(){
  if(!saved)return;
  bones.forEach((b,i)=>b.quaternion.copy(rest[i]));face.forEach(([m,j],i)=>m.morphTargetInfluences[j]=faces[i]);saved=false;
 }
 function reset(){restore();released=false;cloud.visible=false;}
 function update(dt,t){
  bones.forEach((b,i)=>rest[i].copy(b.quaternion));face.forEach(([m,j],i)=>faces[i]=m.morphTargetInfluences[j]);saved=true;
  if(chest){
   axis.set(1,0,0).applyQuaternion(anchor.getWorldQuaternion(qa));
   applyWorldDelta(chest,turnQ.setFromAxisAngle(axis,.44*window(.0,.49,1.02,1.66,t)));
  }
  upper.getWorldPosition(base);
  scoop.set(anchor.position.x+.09,0,anchor.position.z-.30);
  scoop.y=(physics.ground(scoop.x,scoop.z)??anchor.position.y)+.05;
  hold.copy(base).add(new T.Vector3(.14,-.16,.19));
  fling.copy(base).addScaledVector(outward,.31);fling.y+=.27;
  if(t<.65)steerArm(scoop,eased(t/.65));
  else if(t<1.07)steerArm(scoop,1);
  else if(t<1.52)steerArm(scoop.lerp(hold,eased((t-1.07)/.45)),1);
  else if(t<2.14)steerArm(hold.lerp(fling,eased((t-1.52)/.45)),1);
  else steerArm(fling,1-eased((t-2.14)/.9));
  const flight=Math.max(0,t-1.97);
  if(t>=1.97&&!released){hand.getWorldPosition(origin);released=true;}
  cloud.visible=released&&flight<=.84; mat.opacity=.9*(1-eased((flight-.42)/.42));
  if(cloud.visible){
   for(let i=0;i<num;i++){
    const v=speeds[i],x=origin.x+v.x*flight,z=origin.z+v.z*flight;
    const y=origin.y+v.y*flight-4.2*flight*flight;
    pos.set([x,Math.max((physics.ground(x,z)??0)+.005,y),z],i*3);
   }geom.attributes.position.needsUpdate=true;
  }
  const react=window(1.96,2.24,2.76,3.66,t);
  for(let i=0;i<braces.length;i++){
   const j=braces[i];const flinch=window(2.04+i*.085,2.22+i*.085,2.34+i*.085,2.98+i*.085,t);
   if(flinch>0)j.rotateX(-.16*flinch);
  }
  if(react>0){
   for(const head of heads){
    head.getWorldPosition(headPos);
    from.set(0,0,1).applyQuaternion(head.getWorldQuaternion(qa));from.y=0;from.normalize();
    to.copy(origin).addScaledVector(outward,.4).sub(headPos);to.y=0;to.normalize();
    const signed=Math.atan2(from.x*to.z-from.z*to.x,from.dot(to));
    applyWorldDelta(head,turnQ.setFromAxisAngle(up,Math.max(-.58,Math.min(.58,-signed))*react));
    axis.set(1,0,0).applyQuaternion(head.getWorldQuaternion(qa));
    applyWorldDelta(head,turnQ.setFromAxisAngle(axis,-.13*react));
   }
   for(const [m,j] of face)m.morphTargetInfluences[j]=Math.max(m.morphTargetInfluences[j],.27*react);
  }
  return {released,visible:cloud.visible,react,position:origin.clone()};
 }
 return {update,restore,reset};
}
