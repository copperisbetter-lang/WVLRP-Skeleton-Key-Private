export const bites={first:[18,36],later:[40,88],reaction:2};
export function interval(first,rng=Math.random){
 const [lo,hi]=first?bites.first:bites.later;
 return lo+(hi-lo)*Math.min(1,Math.max(0,rng()));
}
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
export async function addDadFishing({T,scene,L,physics,loader,camera,getVisitorPosition,rng=Math.random,onStatus=()=>{}}){
 const site=fishingSite(L,physics);
 const group=new T.Group();group.name='Dad’s fishing spot';group.position.set(site.x,site.y,site.z);
 group.rotation.y=Math.atan2(-site.nx,-site.nz);
 const g=await loader.loadAsync(new URL('./cecil-lakeshore-relaxed.glb',import.meta.url).href);
 const find=(name)=>g.scene.getObjectByName(name);
 const chair=find('FoldingChair'),spareChair=find('RodChair'),gear=find('FishingEquipment');
 const tip=find('RodTip'),float=find('FishingFloat'),net=find('LandingNet'),bass=find('Bass'),oldLine=find('FishingLine'),bait=find('Bait');
 const head=find('DAZ_G9_head'),neck1=find('DAZ_G9_neck1'),neck2=find('DAZ_G9_neck2');
 const smiles=[];
 g.scene.traverse(o=>{const index=o.morphTargetDictionary?.Smile;if(Number.isInteger(index))smiles.push([o,index]);});
 if(!neck1||!neck2||!smiles.length)throw new Error('Dad’s glance and smile controls didn’t load.');
 const wait=g.animations.find(a=>a.name==='Watch the float'),bite=g.animations.find(a=>a.name==='Read the bite');
 if(![chair,spareChair,gear,tip,float,net,bass,oldLine,bait,head,wait,bite].every(Boolean))throw new Error('Dad is missing a chair, fishing gear, or a motion clip');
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
 m(new T.CylinderGeometry(.046,.045,.233,14),green,.50,.122,.035);
 m(new T.CylinderGeometry(.049,.049,.032,14),steel,.50,.251,.035);
 plate(.285,.118,.204,box,.56,.066,.36);plate(.298,.025,.216,black,.56,.133,.36);
 plate(.026,.016,.022,steel,.56,.119,.469);
 m(new T.CylinderGeometry(.033,.033,.064,12),steel,.65,.177,.34);
 for(let k=0;k<2;k++){
  const x=-.78-.10*k,z=.18+.075*k;
  pipe([x,0,z],[x+.04,.26,z+.15],.012,.012,handle);
  pipe([x+.04,.25,z+.148],[x+.11,.82,z+.50],.0065,.004,black);
  pipe([x+.11,.82,z+.50],[x+.17,1.24,z+.80],.004,.0015,black);
  const reel=m(new T.CylinderGeometry(.025,.025,.03,10),steel,x+.048,.239,z+.128);reel.rotation.z=Math.PI/2;
 }
 // The original chair, spare chair, rod and net remain on the rig. Only the line
 // is redrawn here, so it stays taut to the waterline on this sloping bank.
 oldLine.visible=false;bait.visible=false;
 const floatp=new T.Vector3(),tipP=new T.Vector3(),lineP=new Float32Array(9);
 const lineGeo=new T.BufferGeometry();lineGeo.setAttribute('position',new T.BufferAttribute(lineP,3));
 const line=new T.Line(lineGeo,new T.LineBasicMaterial({color:0xc7d0c2,transparent:true,opacity:.72}));line.frustumCulled=false;scene.add(line);
 const ringMat=new T.MeshBasicMaterial({color:0xb3dac9,side:T.DoubleSide,transparent:true,opacity:0,depthWrite:false});
 const ripple=new T.Mesh(new T.RingGeometry(.89,1,30),ringMat);ripple.rotation.x=-Math.PI/2;ripple.visible=false;scene.add(ripple);
 const bm=new T.AnimationMixer(g.scene);const wa=bm.clipAction(wait);const ba=bm.clipAction(bite);ba.loop=T.LoopOnce;ba.clampWhenFinished=true;
 wa.play();bm.update(0);
 let elapsed=0,start=-100,due=interval(true,rng),count=0;
 let floatOffsetApplied=false;const floatY=.017-site.y-.06, floatZ=.64;
 const state={loaded:true,mode:'waiting',bites:0,nextIn:due,seat:chair.name,gear:['primary rod','two spare rods','landing net','second folding chair','thermos','tackle box'],site};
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
 function trigger(){if(state.mode==='waiting')due=Math.min(due,elapsed+.15);}
 function update(dt){
  restoreGlance();
  elapsed+=Math.max(0,Math.min(.1,dt));
  if(floatOffsetApplied){float.position.y-=floatY;float.position.z-=floatZ;}
  if(elapsed>=due&&state.mode==='waiting'){
   start=elapsed;due=Infinity;count++;state.mode='bite';state.bites=count;
   wa.enabled=false;wa.stop();ba.reset();ba.enabled=true;ba.setEffectiveWeight(1);ba.play();onStatus('A fish just took the bait.');
  }
  let t=elapsed-start;
  if(state.mode==='bite'&&t>=bite.duration){
   ba.enabled=false;ba.stop();wa.reset();wa.enabled=true;wa.setEffectiveWeight(1);wa.play();due=elapsed+interval(false,rng);state.mode='waiting';
   onStatus('Dad is watching the bobber.');
  }
  bm.update(dt);
  animateGlance(dt);
  const active=state.mode==='bite';
  net.position.set(.68,.065,-.48);net.quaternion.setFromEuler(new T.Euler(Math.PI*.5,Math.PI*.5,0,"YXZ"));
  float.position.z+=floatZ;
  float.position.y+=floatY;floatOffsetApplied=true;
  bass.visible=active;
  if(active){
   const peak=ease(0,.72,t)*(1-ease(1.04,2,t)), back=ease(.95,1.90,t);
   bass.position.set(-.72+.67*peak+.44*back,.015-site.y-.31+.25*peak,4.14-.59*peak-.12*back);
   bass.scale.setScalar(.85);bass.rotation.y=1.25-1.9*back+.11*Math.sin(t*15);
  }
  group.updateMatrixWorld(true);
  tip.localToWorld(tipP.set(0,.48,0));float.getWorldPosition(floatp);
  lineP.set([tipP.x,tipP.y,tipP.z,(tipP.x+floatp.x)*.5,(tipP.y+floatp.y)*.5-.11,(tipP.z+floatp.z)*.5,floatp.x,floatp.y+.014,floatp.z]);
  lineGeo.attributes.position.needsUpdate=true;
  ripple.visible=active&&t>.29;
  if(ripple.visible){
   const r=.055+.30*ease(.29,1.9,t);ripple.scale.set(r,r,r);ripple.position.set(floatp.x,.021,floatp.z);
   ringMat.opacity=.53*ease(.29,.48,t)*(1-ease(.76,1.9,t));
  }
  state.nextIn=active?null:Math.max(0,due-elapsed);
 }
 update(0);onStatus('Dad is watching the bobber.');
 return {site,update,state,trigger};
}
