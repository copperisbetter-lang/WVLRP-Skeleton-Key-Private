import {matchCecilHair} from './cecil-hair.mjs?rev=pepper2';
import * as T from 'three';
import {GLTFLoader} from '../vendor/addons/loaders/GLTFLoader.js';
import {HAT_TREE,TRAIL,FIRE,chairs,ground} from '../layout.mjs?rev=hat1';
import {cecilMotion,makePack,carryPack,makeRoute,walkDistance,smooth} from './dad-return.mjs?rev=relaxed1';

import {readingDirector} from './reading-beat.mjs?rev=campgreet1';

import {createCoffee} from './camp-coffee.mjs?rev=relaxed1';
import {createEvening,eveningLabels} from './camp-evening.mjs?rev=romance1';

export const gearSpot=[-2.48,3.31];
export const seatSpot={...chairs[0],height:.47,yaw:.86};
export const gearRoute=[...TRAIL.slice().reverse(),[2.16,5.82],[1.50,4.42],[.15,4.30],[-1.60,3.95],gearSpot];
export const seatRoute=[gearSpot,[-1.45,4.10],[-.34,4.52],[.86,4.67],[1.19,5.21],[.87,5.90]];
const qUp=new T.Vector3(0,1,0);
const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
function easeAngle(a,b,k){return a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*k;}
function createBook(scene,cover){
 const book=new T.Group();book.name='The Wild · Book One';scene.add(book);
 const pageMat=new T.MeshStandardMaterial({color:0xe2d5b5,roughness:.88});
 const coverMat=new T.MeshStandardMaterial({map:cover,roughness:.69,side:T.DoubleSide});
 const boardMat=new T.MeshStandardMaterial({color:0x3b3628,roughness:.76});
 function printedPage(){
  const card=document.createElement('canvas');card.width=240;card.height=335;
  const ctx=card.getContext('2d');let last=-1;
  const tex=new T.CanvasTexture(card);tex.colorSpace=T.SRGBColorSpace;
  const material=new T.MeshStandardMaterial({map:tex,roughness:.87});
  return {material,number(n){
   if(n===last)return;last=n;
   ctx.fillStyle='#eee1c3';ctx.fillRect(0,0,240,335);
   ctx.fillStyle='#332b22';ctx.font='bold 15px Georgia';ctx.textAlign='center';ctx.fillText('THE WILD',120,39);
   ctx.fillStyle='#5d4b3a';
   for(let i=0;i<24;i++){const y=61+i*9;ctx.fillRect(24,y,(i%7===6?111:187)-(12*Math.sin(i*2.4+n)),1.55);}
   ctx.font='13px Georgia';ctx.fillText(String(n),120,299);
   tex.needsUpdate=true;
  }};
 }
 const printL=printedPage(),printR=printedPage(),printFront=printedPage(),printBack=printedPage();
 const add=(p,geo,m,x,y,z)=>{const mesh=new T.Mesh(geo,m);mesh.position.set(x,y,z);p.add(mesh);return mesh;};
 // The top of each printed surface points away from Dad (+Z in book space).
 const left=new T.Group();book.add(left);
 add(book,new T.BoxGeometry(.160,.013,.223),pageMat,.080,.001,0);
 add(book,new T.BoxGeometry(.167,.008,.230),boardMat,.084,-.008,0);
 add(left,new T.BoxGeometry(.166,.010,.230),boardMat,-.084,-.0035,0);
 for(const [parent,x] of [[left,-.081],[book,.081]]){
  const m=add(parent,new T.PlaneGeometry(.155,.218),(x>0?printL:printR).material,x,.009,0);m.rotation.set(-Math.PI/2,0,Math.PI);m.name=x<0?'Left printed page':'Right printed page';
 }
 const front=add(left,new T.PlaneGeometry(.167,.230),coverMat,-.083,-.0087,0);front.rotation.x=Math.PI/2;front.name='Printed front cover';
 const turner=new T.Group();book.add(turner);
 const leaf=new T.PlaneGeometry(.154,.216);
 const flip=add(turner,leaf,printFront.material,-.079,.012,0);flip.rotation.set(-Math.PI/2,0,Math.PI);flip.name='Turning page front';
 const verso=add(turner,leaf,printBack.material,-.079,.0118,0);verso.rotation.x=Math.PI/2;verso.name='Turning page back';
 return {book,left,turner,setPages(turn,flip){
  const n=2*turn, ready=flip>=.999;
  printL.number(n+(ready?2:0));
  printR.number(n+(flip>.001?3:1));
  printFront.number(n+1);printBack.number(n+2);
 }};
}
export async function campReading({scene,onStatus=()=>{}}){
 const load=new GLTFLoader(), texture=new T.TextureLoader();
 const [g,cover]=await Promise.all([
  load.loadAsync(new URL('./cecil-lakeshore-relaxed.glb',import.meta.url).href),
  texture.loadAsync(new URL('./the-wild-cover.webp',import.meta.url).href)
 ]);
 cover.colorSpace=T.SRGBColorSpace;
 const actor=new T.Group();actor.name='Cecil returns to camp';scene.add(actor);actor.add(g.scene);
 matchCecilHair(T,g.scene);
 // Keep the clothed display intact while the boot rolls. Suppress just
 // the base skin under the closed boot in this runtime copy; no GLB edits.
 const covered=g.scene.getObjectByName('G9_Cecil1_BODY_below_measured_socket_WORKING_COPY');
 if(covered)covered.traverse(mesh=>{
  if(!mesh.isSkinnedMesh)return;
  const g0=mesh.geometry, pos=g0.attributes.position, index=g0.index;
  const toes=pos.count===790, legs=pos.count===6906;
  if(toes){mesh.visible=false;return;}
  if(!legs||!index)return;
  const visible=[];
  for(let i=0;i<index.count;i+=3){
   const a=index.getX(i),b=index.getX(i+1),c=index.getX(i+2);
   if(Math.max(pos.getY(a),pos.getY(b),pos.getY(c))>.19)visible.push(a,b,c);
  }
  mesh.geometry=g0.clone();mesh.geometry.setIndex(visible);
 });
 const shoes=g.scene.getObjectByName('Cecil1_Outfit_Separate_Skinned_Candidate');
 if(shoes)shoes.traverse(o=>{if(o.isSkinnedMesh&&/candidate_[456]$/i.test(o.name))o.frustumCulled=false;});

 const head=g.scene.getObjectByName('DAZ_G9_head');
 const dark=new T.MeshStandardMaterial({color:0x1b1a1d,roughness:.93}), band=new T.MeshStandardMaterial({color:0x272331,roughness:.83});
 const hatMount=new T.Group();hatMount.position.set(.002,.086,.014);hatMount.rotation.x=.07;head.add(hatMount);
 const hat=new T.Group();hat.name='Dad’s black felt hat';scene.add(hat);
 const hatSupport=v(HAT_TREE.tip.x-.035,ground(HAT_TREE.x,HAT_TREE.z)+HAT_TREE.tip.y-.107,HAT_TREE.tip.z+.064);
 const hatHungRotation=new T.Quaternion().setFromEuler(new T.Euler(1.49,-.22,.19,'YXZ'));
 const orientHat=(position,rotation)=>{hat.position.copy(position);hat.quaternion.copy(rotation);hat.updateMatrixWorld(true);};
 const onHead=()=>orientHat(hatMount.getWorldPosition(v()),hatMount.getWorldQuaternion(new T.Quaternion()));
 const onBranch=()=>orientHat(hatSupport,hatHungRotation);

 const attach=(geo,mat,y,z)=>{const o=new T.Mesh(geo,mat);o.position.set(0,y,z);hat.add(o);return o};
 const crown=new T.CylinderGeometry(.086,.105,.111,22,3), a=crown.attributes.position;
 for(let i=0;i<a.count;i++){const x=a.getX(i);a.setXYZ(i,x,a.getY(i)-.019*smooth(.013,.056,a.getY(i))*Math.exp(-((x/.035)**2)),a.getZ(i)*1.1);}
 crown.computeVertexNormals();attach(crown,dark,.063,-.008);
 attach(new T.CylinderGeometry(.103,.106,.016,24),band,.015,0).scale.z=1.1;
 const vertices=[],indices=[];
 for(let i=0;i<=40;i++){
  const a=i*Math.PI/20,c=Math.cos(a),s=Math.sin(a);
  vertices.push(.100*c,.005,.112*s-.006,.151*c,-.012+.050*Math.abs(c)**2.6-.015*Math.max(0,s),.196*s-.006);
  if(i){const j=(i-1)*2;indices.push(j,j+1,j+2,j+1,j+3,j+2);}
 }
 const brim=new T.BufferGeometry();brim.setAttribute('position',new T.Float32BufferAttribute(vertices,3));brim.setIndex(indices);brim.computeVertexNormals();
 const felt=dark.clone();felt.side=T.DoubleSide;attach(brim,felt,0,0);
 const rig=cecilMotion(T,g.scene,actor,ground);
 // Express each grip in book space. Lock both the palm direction and its roll,
 // so the fingertips support the covers rather than twisting through the pages.
 function handFrame(along,across){
  const x=along.normalize(), y=across.addScaledVector(x,-across.dot(x)).normalize();
  return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,v().crossVectors(x,y)));
 }
 rig.base(0,0,0);
 const grips=[['l',1],['r',-1]].map(([side,sign])=>{
  const hand=rig.bone(side+'_hand');
  const inHand=n=>hand.worldToLocal(rig.gp(rig.bone(side+'_'+n)));
  const from=handFrame(inHand('mid1'),inHand('index1').sub(inHand('pinky1'))).invert();
  const to=handFrame(v(-sign,.24,.22),v(0,0,-1));
  const digits=[];
  hand.traverse(b=>{if(b.isBone&&/(?:thumb|index|mid|ring|pinky)[123]$/.test(b.name))digits.push([b,b.quaternion.clone()]);});
  return {hand,rotation:to.multiply(from),digits};
 });
 const mixer=new T.AnimationMixer(g.scene), action=mixer.clipAction(g.animations.find(a=>a.name==='Watch the float'));action.play();mixer.update(0);
 const seated=rig.capture();mixer.stopAllAction();
 g.scene.getObjectByName('FishingEquipment').visible=false;
 const pack=makePack(T,scene), {book,left,turner,setPages}=createBook(scene,cover);
 const first=makeRoute(T,gearRoute),second=makeRoute(T,seatRoute);
 const setStart=walkDistance(0,first.length).span, setEnd=setStart+3.4;
 const hatStart=setEnd, hatEnd=hatStart+4.83;
 const sitStart=hatEnd+walkDistance(0,second.length,1.02).span, sitEnd=sitStart+2.75;
 const readStart=sitEnd+2.95, state={phase:'',time:0,subtitle:''}, directReading=readingDirector();
 const finalAngle=seatSpot.yaw, start=second.at(second.length), 
  chairGround=ground(seatSpot.x,seatSpot.z), startY=ground(start.x,start.z);
 const spotGround=ground(...gearSpot);
 const rear={shoulders:v(gearSpot[0]-.50,spotGround+.58,gearSpot[1]-.30),tackle:v(gearSpot[0]-.19,spotGround+.012,gearSpot[1]+.16)};
 const f0=second.yaw(second.length), g0=first.yaw(first.length);
 const coffee=createCoffee(T,scene,rig,seated,finalAngle);
 const coffeeLabels={
  'coffee-rise':'Dad puts his book away and gets up.',
  'coffee-to-tent':'Dad walks to the tent.',
  'coffee-fetch':'Dad picks up the coffee pot and folding stand.',
  'coffee-carry':'Dad carries the pot and stand back to the fire.',
  'coffee-setup':'Dad sets the stand and pot beside the fire.',
  'coffee-brew':'Dad adds water and grounds to make cowboy coffee.',
  'coffee-ready':'Dad watches the cowboy coffee brew by the fire.'
 };
 let coffeeAt=Infinity;
 function startCoffee(t){
  if(t<readStart||coffeeAt!==Infinity)return false;
  coffeeAt=t+(state.turning?1.06:0);return true;
 }
 function report(phase,label){if(state.phase!==phase){state.phase=phase;onStatus(label);}}
 function stash(s){pack.shoulders.position.lerp(rear.shoulders,s);pack.tackle.position.lerp(rear.tackle,s);pack.shoulders.rotation.set(.32,g0-.54,-.20,'YXZ');}
 function poseBook(t,visitor,closing=0,rest=0){
    const k=smooth(0,1.22,t-sitEnd), open=smooth(1.21,2.62,t-sitEnd);
    book.visible=k>.993&&closing<.99;
    const seen=visitor&&t>=readStart?(()=>{
     const dx=visitor.x-seatSpot.x,dz=visitor.z-seatSpot.z;
     return {dist:Math.hypot(dx,dz),yaw:Math.atan2(dx*Math.cos(finalAngle)-dz*Math.sin(finalAngle),dx*Math.sin(finalAngle)+dz*Math.cos(finalAngle))};
    })():null;
    const beat=directReading(Math.max(0,t-readStart),seen), {flip}=beat;
    setPages(beat.turn,flip);
    state.turning=flip>.001&&flip<.999;state.subtitle=closing===0?beat.subtitle:'';
    const breathe=Math.sin(t*1.65)*.003;
    rig.turn('spine1',rig.side(),.56*k);
    const elbowTargets=[rig.local(.14,.671,.36),rig.local(-.14,.671,.36)];
    book.position.copy(rig.local(.23*(1-k),.70+.063*k+breathe-.055*closing-.042*rest,.225+.418*k-.09*closing-.081*rest));
    book.quaternion.setFromAxisAngle(qUp,finalAngle).multiply(new T.Quaternion().setFromAxisAngle(v(1,0,0),-.26+.09*open));
    left.rotation.z=-Math.PI*Math.max(1-open,closing);turner.visible=closing===0&&flip>.001&&flip<.999;turner.rotation.z=-Math.PI*flip;
    book.updateMatrixWorld(true);
    const wrist=(x,y,z)=>book.localToWorld(v(x,y,z));
    const right=rig.local(-.29,.75,.27).lerp(wrist(-.244,-.060,-.042),k);
    const pick=rig.local(.34,.73,.15).lerp(wrist(.264,-.0637,-.042),k);
    rig.hands(pick,right,elbowTargets);
    for(const {hand,rotation,digits} of grips){
     for(const [finger,rest] of digits)finger.quaternion.slerp(rest,k*.96);
     const world=book.quaternion.clone().multiply(rotation);
     const relative=hand.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(world);
     hand.quaternion.slerp(relative,k);hand.updateWorldMatrix(false,true);
    }
    const lift=Math.max(rest*.92,T.MathUtils.lerp(beat.look*.91,1,beat.greet));
    const lookYaw=T.MathUtils.lerp(beat.look*beat.yaw,beat.greetingYaw,beat.greet);
    rig.turn('neck1',rig.side(),.12*open-.27*lift);
    rig.turn('head',rig.side(),.21*open-.43*lift-.19*beat.greet+.13*beat.nod+.018*Math.sin(t*1.6));
    rig.turn('neck1',qUp,lookYaw*.42);
    rig.turn('head',qUp,lookYaw*.58);
 }
 function hangHat(f){
  const faceBranch=Math.atan2(hatSupport.x-gearSpot[0],hatSupport.z-gearSpot[1]);
  const yaw=easeAngle(easeAngle(g0,faceBranch,smooth(.03,.73,f)),second.yaw(0),smooth(3.9,4.8,f));
  rig.base(...gearSpot,yaw);
  const concentration=smooth(.3,1.06,f)*(1-smooth(3.38,4.05,f));
  rig.turn('spine2',rig.side(),.08*concentration);
  rig.turn('head',rig.side(),.08*concentration);
  rig.placeFeet(.043);
  onHead();
  const raised=smooth(1.22,1.81,f),out=smooth(1.78,3.02,f),lower=smooth(2.99,3.38,f);
  if(raised>0){
   const lift=hat.position.clone().add(v(0,.115*raised,0)).addScaledVector(rig.side(),-.08*raised);
   const aboveBranch=hatSupport.clone().add(v(0,.125,0));
   hat.position.copy(lift.lerp(aboveBranch,out).lerp(hatSupport,lower));
   hat.quaternion.slerp(hatHungRotation,smooth(1.83,3.18,f));
   if(lower>.999)onBranch();else hat.updateMatrixWorld(true);
  }
  const amount=smooth(.36,1.19,f)*(1-smooth(3.39,4.27,f));
  const touch=hat.localToWorld(v(-.053,.077,.070));
  const along=rig.side().multiplyScalar(.70).add(v(0,.62,.0)).addScaledVector(rig.forward(),.36).normalize();
  const wrist=rig.local(-.258,.84,.10).lerp(touch.addScaledVector(along,-.087),amount);
  rig.hands(rig.local(.234,.85,.10),wrist,[rig.local(.25,1.14,-.11),rig.local(-.44,1.41,.26)]);
  rig.grip('r',along,rig.forward().clone().negate().add(v(0,.22,0)),amount);
  for(const n of ['index','mid','ring','pinky']){
   rig.turn('r_'+n+'1',rig.forward(),-.14*amount);
   rig.turn('r_'+n+'2',rig.forward(),-.25*amount);
  }
 }
 let currentGuest=null,prepared=false;
 const evening=createEvening(T,scene,rig,seated,seatSpot,coffee,(elapsed,rest)=>{
  rig.base(seatSpot.x,seatSpot.z,finalAngle,seated,chairGround-.015);
  rig.placeFeet(.41);
  poseBook(readStart+elapsed,rest>0?null:currentGuest,0,rest);
 });
 function jump(t,name){
  const chapter=evening.seq.chapters[name];
  if(chapter===undefined||t<readStart)return false;
  coffeeAt=t-.62-coffee.marks.end-chapter;
  prepared=false;return true;
 }
 function tick(t,visitor){
  state.time=t;state.subtitle='';state.night=0;state.musicAge=-1;state.coffeeAge=-1;state.skilletAge=-1;currentGuest=visitor;pack.shoulders.visible=pack.tackle.visible=true;book.visible=false;
  if(t>=hatEnd)onBranch();
  const sinceCoffee=t-coffeeAt, closing=smooth(0,.56,sinceCoffee);
  if(sinceCoffee>=.62+coffee.marks.end){
   if(!prepared){coffee.tick(coffee.marks.end);prepared=true;}
   const e=evening.render(sinceCoffee-.62-coffee.marks.end);
   state.night=e.night;state.musicAge=e.kind==='guitar'?e.age:-1;state.skilletAge=e.kind==='cook'?e.age:-1;
   report('evening-'+e.kind,eveningLabels[e.kind]);
   return;
  }
  if(sinceCoffee>=.62){
   const phase=coffee.tick(sinceCoffee-.62);
   if(phase==='coffee-brew')state.coffeeAge=sinceCoffee-.62-coffee.marks.brew;
   report(phase,coffeeLabels[phase]);
   return;
  }
  if(t<setStart){
   report('arrive','Dad is coming up the trail.');
   rig.walk(first,walkDistance(t,first.length).d);carryPack(rig,pack);onHead();
  }else if(t<setEnd){
   report('stow','Dad sets his fishing gear beside the tent.');
   const f=t-setStart,k=smooth(.45,2.55,f), bend=smooth(.22,1.42,f)*(1-smooth(2.08,3.28,f));
   rig.base(...gearSpot,g0);rig.shift(-.28*bend,.14*bend);rig.turn('spine2',rig.side(),.75*bend);rig.placeFeet(.09);
   const l=rig.local(.29,.85,.125).lerp(rear.shoulders,k);
   const r=rig.local(-.30,.76,.047).lerp(rear.tackle.clone().add(v(0,.20,0)),k);
   rig.hands(l,r);carryPack(rig,pack);stash(smooth(.96,2.44,f));
   if(f>2.45)rig.hands(rig.local(.32,.82,.14),rig.local(-.32,.82,.14));
   onHead();
  }else if(t<hatEnd){
   report('hang-hat','Dad takes off his hat and hangs it on a low branch.');
   carryPack(rig,pack);stash(1);
   hangHat(t-hatStart);
  }else if(t<sitStart){
   report('to-fire','Dad walks over to the fire.');
   carryPack(rig,pack);stash(1);
   rig.walk(second,walkDistance(t-hatEnd,second.length,1.02).d,0);
  }else{
   const f=t-sitStart, turn=smooth(0,.94,f), lower=smooth(.80,2.75,f);
   const px=T.MathUtils.lerp(start.x,seatSpot.x,lower),pz=T.MathUtils.lerp(start.z,seatSpot.z,lower);
   rig.base(px,pz,easeAngle(f0,finalAngle,turn),rig.rest,T.MathUtils.lerp(startY,chairGround-.015,lower),lower,seated);
   if(lower<.99){
    rig.shift(-.045*(1-lower),.036*Math.sin(lower*Math.PI));
    rig.placeFeet(.02+.33*lower);
   }else rig.placeFeet(.41);
   carryPack(rig,pack);stash(1);
   if(t<sitEnd){
    report('sit','Dad turns and sits on the stump by the fire.');
    rig.hands(rig.local(.31,.78,.24),rig.local(-.31,.78,.24));
   }else{
    report(t<readStart?'open-book':'reading',t<readStart?'Dad takes out The Wild.':'Dad is reading The Wild by the fire.');
    poseBook(t,visitor,closing);
   }
  }
 }
 tick(0);
 return {actor,state,tick,startCoffee,jump,evening,coffeeMarks:coffee.marks,marks:{setStart,setEnd,hatStart,hatEnd,sitStart,sitEnd,readStart}};
}
