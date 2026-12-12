// Brief, terrain-following bucket trip from the castle to the shallow shoreline.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const blend=x=>{x=clamp(x);return x*x*(3-2*x);};
const T0=1.95, T1=10.0, T2=12.45, T3=12.97, T4=20.55, END=22;
const pace=u=>u-.72*Math.sin(2*Math.PI*u)/(2*Math.PI);
export const bucketActivityDuration=END;
export function makeBucketActivities({T,model,anchor,physics,scene,L,slot,index=0}){
 const left=index===0?1:-1, lane=left*(index===0?2.30:1.80);
 const home=anchor.position.clone(), homeRot=anchor.quaternion.clone(), root=model.getObjectByName('Root');
 if(!root)throw Error('Bucket actor rig has no root');
 let hi=home.z,lo=home.z-28;const waterLevel=L?.waterLevel??0;
 const ground=(x,z)=>{const p=physics.ground(x,z);return Number.isFinite(p)?p:home.y-.005;};
 for(let i=0;i<30;i++){const z=(hi+lo)/2;if(ground(lane,z)>waterLevel+.013)hi=z;else lo=z;}
 const shore=new T.Vector3(lane,0,hi);
 if(ground(shore.x,shore.z)>.16||ground(shore.x,shore.z)<-.03)throw Error('Bucket route has no safe shallow edge');
 const at=(x,z)=>new T.Vector3(x,0,z);
 const points=[at(home.x,home.z),at(lane,home.z-.91),at(lane+left*.26,home.z-3.1),shore.clone()];
 const route=new T.CatmullRomCurve3(points,false,'centripetal');
 route.arcLengthDivisions=160; const routeLen=route.getLength();
 const Y=new T.Vector3(0,1,0), zero=new T.Vector3(), qtmp=new T.Quaternion(), worldUp=new T.Vector3(0,1,0);
 const blue=new T.MeshStandardMaterial({color:index===0?0x269aa8:0xca8430,roughness:.72,side:T.DoubleSide});
 const rims=new T.MeshStandardMaterial({color:index===0?0x1a6574:0x9b571d,roughness:.68});
 const handleMat=new T.MeshStandardMaterial({color:0xdedccc,roughness:.46,metalness:.16});
 const waterMat=new T.MeshStandardMaterial({color:0x69b3bd,roughness:.21,transparent:true,opacity:.82,side:T.DoubleSide});
 const bucket=new T.Group();bucket.name='Water pail '+slot.key;scene.add(bucket);
 const mesh=(g,m,x=0,y=0,z=0)=>{const a=new T.Mesh(g,m);a.position.set(x,y,z);bucket.add(a);return a;};
 mesh(new T.CylinderGeometry(.080,.059,.117,20,1,true),blue,0,.059);
 mesh(new T.CylinderGeometry(.061,.059,.008,20),rims,0,.004);
 const rim=mesh(new T.TorusGeometry(.079,.005,5,23),rims,0,.117);rim.rotation.x=Math.PI/2;
 const p=[];for(let j=0;j<=17;j++){const a=j/17*Math.PI;p.push(new T.Vector3(Math.cos(a)*.078,.094+Math.sin(a)*.087,0));}
 mesh(new T.TubeGeometry(new T.CatmullRomCurve3(p),17,.0035,5,false),handleMat);
 const surface=mesh(new T.CircleGeometry(.074,19),waterMat,0,.095);surface.rotation.x=-Math.PI/2;surface.visible=false;
 const pointsMat=new T.MeshBasicMaterial({color:0xafdae0,transparent:true,opacity:0,side:T.DoubleSide,depthWrite:false});
 const ripple=new T.Mesh(new T.RingGeometry(.089,.099,25),pointsMat);ripple.rotation.x=-Math.PI/2;ripple.visible=false;scene.add(ripple);
 const names=['pelvis','spine_01','spine_02','spine_03','neck_01','head',
   ...['l','r'].flatMap(n=>['thigh','calf','foot','ball','clavicle','upperarm','lowerarm','hand'].map(s=>s+'_'+n)),
   ...['index','middle','ring','pinky','thumb'].flatMap(n=>[1,2,3].map(i=>n+'_0'+i+'_r'))];
 const rig=Object.fromEntries(names.map(n=>[n,model.getObjectByName(n)]));
 if(Object.values(rig).some(n=>!n))throw Error('Bucket actor rig lacks a limb chain');
 const all=[];model.traverse(x=>{if(x.isBone)all.push(x);});
 const snap=()=>all.map(n=>({position:n.position.clone(),q:n.quaternion.clone(),scale:n.scale.clone()}));
 const put=(pose)=>all.forEach((n,i)=>{const p=pose[i];n.position.copy(p.position);n.quaternion.copy(p.q);n.scale.copy(p.scale);});
 const before=snap(); // At construction no clip should be playing.
 const sk=[];model.traverse(x=>{if(x.isSkinnedMesh&&x.skeleton&&!sk.includes(x.skeleton))sk.push(x.skeleton);});
 for(const s of sk)s.pose();
 const rest=snap();put(before);
 let initial=null,bucketFloor=null,worldFloor=null,returnBase=null,lastT=0;
 const gp=n=>rig[n].getWorldPosition(new T.Vector3());
 const heelRest={};
 const posed={};
 const worldQ=(b,q)=>{b.parent.getWorldQuaternion(qtmp).invert();b.quaternion.copy(qtmp).multiply(q);b.updateWorldMatrix(false,true);};
 const aim=(bone,child,target)=>{
   const o=bone.getWorldPosition(new T.Vector3()), v=child.getWorldPosition(new T.Vector3()).sub(o), t=target.clone().sub(o);
   if(v.lengthSq()<1e-9||t.lengthSq()<1e-9)return;
   const q=bone.getWorldQuaternion(new T.Quaternion());
   worldQ(bone,new T.Quaternion().setFromUnitVectors(v.normalize(),t.normalize()).multiply(q));
 };
 const ik=(a,b,c,target,pole)=>{
   const h=a.getWorldPosition(new T.Vector3()), k=b.getWorldPosition(new T.Vector3()), f=c.getWorldPosition(new T.Vector3());
   const ll=k.distanceTo(h), rr=f.distanceTo(k), dir=target.clone().sub(h);let d=dir.length();
   if(d<.003)return;
   dir.divideScalar(d); d=clamp(d,Math.abs(ll-rr)+.003,ll+rr-.003);
   const along=(ll*ll-rr*rr+d*d)/(2*d);
   const off=pole.clone().addScaledVector(dir,-pole.dot(dir)).normalize();
   const mid=h.clone().addScaledVector(dir,along).addScaledVector(off,Math.sqrt(Math.max(0,ll*ll-along*along)));
   aim(a,b,mid);aim(b,c,h.clone().addScaledVector(dir,d));
 };
 const posAt=(s,reverse=false)=>route.getPointAt(clamp(reverse?1-s/routeLen:s/routeLen));
 const tangentAt=(s,rev=false)=>route.getTangentAt(clamp(rev?1-s/routeLen:s/routeLen)).multiplyScalar(rev?-1:1);
 const angle=f=>Math.atan2(f.x,f.z);
 const wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
 const setAnchor=(p,yaw)=>{anchor.position.set(p.x,ground(p.x,p.z)+.005,p.z);anchor.quaternion.setFromAxisAngle(Y,yaw);anchor.updateMatrixWorld(true);};
 const local=(x,y,z)=>anchor.localToWorld(new T.Vector3(x,y,z));
 const poseBase=(p,q,lower=0,lean=0,bob=0)=>{
  put(rest);setAnchor(p,q);
  const hip=rig.pelvis, h=hip.getWorldPosition(new T.Vector3());
  h.y-=lower-bob;h.addScaledVector(new T.Vector3(Math.sin(q),0,Math.cos(q)),lower*.30);
  hip.position.copy(hip.parent.worldToLocal(h));hip.updateWorldMatrix(false,true);
  if(lean){
   const b=rig.spine_01;const ax=new T.Vector3(Math.cos(q),0,-Math.sin(q));const r=b.getWorldQuaternion(new T.Quaternion());
   worldQ(b,new T.Quaternion().setFromAxisAngle(ax,lean).multiply(r));
  }
 };
 const leg=(suffix,goal,forward)=>{
  const a=rig['thigh_'+suffix],b=rig['calf_'+suffix],c=rig['foot_'+suffix];
  const nq=c.getWorldQuaternion(new T.Quaternion());
  ik(a,b,c,goal,forward);worldQ(c,nq);
 };
 const arm=(s,target,q,point=.4)=>{
  const r=new T.Vector3(Math.cos(q),0,-Math.sin(q)), f=new T.Vector3(Math.sin(q),0,Math.cos(q));
  const h=rig['hand_'+s];
  ik(rig['upperarm_'+s],rig['lowerarm_'+s],h,target,r.multiplyScalar(s==='r'?-1:1).addScaledVector(f,-point));
 };
 const stride=routeLen/(Math.ceil(routeLen/1.025));
 const vmax=.05;
 function plantedFoot(s,suffix,reverse){
  const side=suffix==='l'?1:-1;
  const offset=side>0?0:.5;
  const ph=s/stride+offset, i=Math.floor(ph), f=ph-i;
  const a=(i-offset+.22)*stride, b=a+stride;
  const pct=f<.60?0:blend((f-.60)/.40);
  const atS=a+(b-a)*pct,p=posAt(atS,reverse), d=tangentAt(atS,reverse);
  p.x+=d.z*side*.100;p.z-=d.x*side*.100;
  p.y=ground(p.x,p.z)+(heelRest[suffix]||.056)+(f<.60?0:Math.sin(Math.PI*clamp((f-.60)/.40))*vmax);
  return p;
 }
 function standFeet(q,rot=0){
  const f=new T.Vector3(Math.sin(q),0,Math.cos(q));
  for(const s of ['l','r']){const sign=s==='l'?1:-1, a=local(sign*.12,0,-.016+rot*sign*.05);a.y=ground(a.x,a.z)+(.056+(Math.max(0,rot*sign)*.025));leg(s,a,f);}
 }
 const offsetHand=new T.Vector3();
 function attached(q,t,amount=1){
  const h=gp('hand_r');offsetHand.set(.014*Math.sin(q),-.181,.022*Math.cos(q));
  const dst=h.clone().add(offsetHand);
  if(amount<1&&bucketFloor)dst.lerp(bucketFloor,1-amount);
  bucket.position.copy(dst);bucket.rotation.set(.035*Math.sin(t*5),q,.06*Math.sin(t*4));
 }
 function curl(gain){
  for(const dig of ['index','middle','ring','pinky','thumb'])for(let i=1;i<=3;i++)rig[dig+'_0'+i+'_r'].rotateX(gain*(dig==='thumb'?.16:.33));
 }
 function initialize(){
  initial=snap();returnBase=initial;anchor.updateMatrixWorld(true);
  const grab=anchor.localToWorld(new T.Vector3(-.265,0,.195));
  bucketFloor=grab.clone();bucketFloor.y=ground(grab.x,grab.z)+.007;
  worldFloor=bucketFloor.clone().add(new T.Vector3(0,.181,0));
  put(rest);anchor.updateMatrixWorld(true);
  for(const n of ['l','r'])heelRest[n]=clamp(gp('foot_'+n).y-anchor.position.y,.045,.079);
  put(initial);anchor.updateMatrixWorld(true);bucket.position.copy(bucketFloor);bucket.visible=true;
 }
 function update(dt,t){
  if(!initial)initialize();
  t=clamp(t,0,END);lastT=t;bucket.visible=true;
  surface.visible=t>11.43;
  ripple.visible=t>10.94&&t<12.41;
  const yaw0=slot.yaw??angle(tangentAt(0)), outbound=angle(tangentAt(0)), waterYaw=angle(tangentAt(routeLen));
  if(t<.85){
   put(initial);anchor.position.copy(home);anchor.quaternion.copy(homeRot);anchor.updateMatrixWorld(true);
   const f=blend(t/.85),target=gp('hand_r').lerp(worldFloor,f);
   arm('r',target,yaw0);curl(f*.72);bucket.position.copy(bucketFloor);bucket.rotation.set(0,yaw0,0);
   return;
  }
  if(t<T0){
   const f=blend((t-.85)/(T0-.85));
   const q=yaw0+wrap(outbound-yaw0)*blend((t-1.38)/(T0-1.38));
   // Blend existing seated motion into standing without changing the base assets.
   all.forEach((j,i)=>{j.position.copy(initial[i].position).lerp(rest[i].position,f);j.quaternion.copy(initial[i].q).slerp(rest[i].q,f);j.scale.copy(rest[i].scale);});
   setAnchor(home,q);
   const target=worldFloor.clone().lerp(local(-.219,.550,.115),f);
   arm('r',target,q);curl(.79);attached(q,t,blend((t-.85)/.24));
   return;
  }
  if(t<T1||(t>=T3&&t<T4)){
   const rev=t>=T3, span=rev?T4-T3:T1-T0;
   const s=routeLen*pace(clamp((t-(rev?T3:T0))/span)), p=posAt(s,rev), d=tangentAt(s,rev), q=angle(d);
   const wave=s/stride*2*Math.PI, stepBlend=blend(s/.38)*blend((routeLen-s)/.35);
   poseBase(p,q,.067,.04+.05*stepBlend,.011*Math.cos(wave*2)*stepBlend);
   leg('l',plantedFoot(s,'l',rev),d);leg('r',plantedFoot(s,'r',rev),d);
   arm('l',local(.225,.57,.04+.123*Math.sin(wave)*stepBlend),q);
   arm('r',local(-.219,.553+.013*Math.cos(wave*2)*stepBlend,.107+.029*Math.sin(wave)),q);curl(.84);attached(q,t);
   return;
  }
  if(t<T3){
   const fill=blend((t-T1)/.59)*(1-blend((t-11.55)/.88));
   const pr=blend((t-T2)/(T3-T2));
   const q=waterYaw+Math.PI*pr;
   poseBase(shore,q,fill*.451,.79*fill);
   standFeet(q,pr<1?Math.sin(pr*Math.PI*2):0);
   arm('l',local(.218,.56-fill*.366,.047+fill*.23),q);
   arm('r',local(-.204,.55-fill*.522,.11+fill*.285),q);curl(.87);attached(q,t);
   if(ripple.visible){
    const k=clamp((t-10.94)/1.45);pointsMat.opacity=.47*(1-k);ripple.scale.setScalar(.7+2*k);
    ripple.position.set(bucket.position.x,waterLevel+.017,bucket.position.z);
   }
   return;
  }
  const f=blend((t-T4)/(END-T4)), q=outbound+Math.PI+wrap(yaw0-outbound-Math.PI)*f;
  setAnchor(home,q);
  all.forEach((j,i)=>{j.position.copy(rest[i].position).lerp(returnBase[i].position,f);j.quaternion.copy(rest[i].q).slerp(returnBase[i].q,f);j.scale.copy(rest[i].scale);});
  anchor.updateMatrixWorld(true);
  const tgt=local(-.219,.550,.115).lerp(worldFloor,f);
  arm('r',tgt,q);curl(.86*(1-f));attached(q,t,1-blend((f-.78)/.22));
 }
 function reset(){
  if(initial)put(initial);anchor.position.copy(home);anchor.quaternion.copy(homeRot);anchor.updateMatrixWorld(true);
  ripple.visible=false;bucket.visible=false;surface.visible=false;initial=null;lastT=0;
 }
 bucket.visible=false;
 return {update,reset,duration:END,bucket,shore,routeLength:routeLen,diagnostics:()=>({elapsed:lastT,filled:surface.visible})};
}
