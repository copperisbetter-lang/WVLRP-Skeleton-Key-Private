import {FIRE,TENT,ground} from '../layout.mjs';
import {makeRoute,walkDistance,smooth} from './dad-return.mjs?rev=relaxed1';
const seat=[.39,5.48], ready=[.99,5.98], cook=[1.63,6.53], fireYaw=Math.atan2(FIRE.x-cook[0],FIRE.z-cook[1]);
const tent=(u,z)=>[TENT.x+Math.cos(TENT.yaw)*u+Math.sin(TENT.yaw)*z,TENT.z-Math.sin(TENT.yaw)*u+Math.cos(TENT.yaw)*z];
const mouth=tent(0,1.84), porch=tent(0,2.26), inside=tent(0,1.02);
const trail=[mouth,porch,[-3.31,3.91],[-2.05,4.32],[-.78,4.56],[.62,4.67],[1.31,5.08]];
export const coffeeRoutes={
 toTent:[ready,[1.27,5.75],...trail.slice().reverse(),inside],
 toFire:[inside,...trail,[1.48,5.57],[1.59,6.10],cook],
};
export const coffeeStand=[1.092,6.713]; // Inside the stone ring, just outside the centre of the flame.
const dz=.296; // height from ground to the grill
const wrap=(a,b,w)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*w;
export function createCoffee(T,scene,rig,seated,seatYaw){
 const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), Y=v(0,1);
 const pos=(xs,y=0)=>v(xs[0],ground(...xs)+y,xs[1]);
 const group=(label,parent=scene)=>{const g=new T.Group();g.name=label;parent.add(g);return g;};
 const m=(color,roughness=.75,metalness=.08)=>new T.MeshStandardMaterial({color,roughness,metalness});
 const iron=m(0x292929,.61,.52), enamel=m(0x213138,.36,.40), rim=m(0xb5ae93,.43,.6), lidMat=m(0x313a3b,.48,.35);
 const hide=m(0x6a5840), tan=m(0x9b5a36), grounds=m(0x30221b);
 const mesh=(g,mat,x=0,y=0,z=0,p)=>{const o=new T.Mesh(g,mat);p.add(o);o.position.set(x,y,z);return o;};
 const box=(p,mat,x,y,z,w,h,d)=>mesh(new T.BoxGeometry(w,h,d),mat,x,y,z,p);
 const cyl=(p,mat,x,y,z,l,u,h,n=12)=>mesh(new T.CylinderGeometry(u,l,h,n),mat,x,y,z,p);
 function bar(p,mat,a,b,r=.009){
  const d=b.clone().sub(a), mid=a.clone().lerp(b,.5);
  const o=cyl(p,mat,...mid.toArray(),r,r,d.length(),7);
  o.quaternion.setFromUnitVectors(Y,d.normalize());return o;
 }
 const coffee=group('Dad’s cowboy coffee');
 const stand=group('Folding iron coffee stand',coffee);
 for(const x of [-.109,.109])box(stand,iron,x,0,0,.019,.018,.232);
 for(const z of [-.105,-.052,0,.052,.105])box(stand,iron,0,0,z,.236,.013,.01);
 const legs=[];
 for(const sx of [-1,1])for(const sz of [-1,1]){
  const leg=group('Hinged stand leg',stand);leg.position.set(sx*.10,0,sz*.096);
  bar(leg,iron,v(),v(sx*.037,-dz,sz*.027),.009);legs.push({leg,sx,sz});
 }
 function unfold(amount){
  for(const {leg,sx,sz} of legs)leg.rotation.set(-sz*(1-amount)*.29,0,-sx*(1-amount)*1.72);
 }
 const pot=group('Blue steel coffee pot',coffee);
 const profile=[[0,0],[.082,0],[.103,.016],[.103,.093],[.090,.145],[.087,.158],[.084,.155],[.084,.126],[.086,.023],[0,.023]].map(([r,y])=>new T.Vector2(r,y));
 mesh(new T.LatheGeometry(profile,16),enamel,0,0,0,pot);
 const lip=mesh(new T.TorusGeometry(.086,.004,5,16),rim,0,.155,0,pot);lip.rotation.x=-Math.PI/2;
 const liquid=cyl(pot,grounds,0,.111,0,.082,.082,.003,16);liquid.visible=false;
 const lid=cyl(pot,lidMat,0,.160,0,.087,.079,.014,16), knob=cyl(pot,iron,0,.181,0,.018,.014,.028,10);
 const spout=[[.077,.057,0],[.118,.098,0],[.159,.17,0]].map(a=>v(...a));
 bar(pot,enamel,spout[0],spout[1],.029);bar(pot,enamel,spout[1],spout[2],.017);
 const bail=group('Swing handle',pot);bail.position.y=.120;
 for(let i=0;i<10;i++){
  const a=i*Math.PI/10,b=(i+1)*Math.PI/10;
  bar(bail,iron,v(.107*Math.cos(a),.127*Math.sin(a),0),v(.107*Math.cos(b),.127*Math.sin(b),0),.006);
 }
 bar(bail,hide,v(-.034,.123,0),v(.034,.123,0),.010);
 const canteen=group('Canvas water flask',coffee);
 cyl(canteen,hide,0,.065,0,.067,.059,.124,10).scale.set(1,1,.62);
 cyl(canteen,rim,0,.144,0,.020,.018,.047,9);
 const tin=group('Coffee grounds tin',coffee);
 cyl(tin,tan,0,.039,0,.045,.045,.076,10);
 cyl(tin,rim,0,.080,0,.049,.049,.009,10);
 const pourWater=m(0xb8d4dc,.24,.22), pourCoffee=m(0x4a2c1c);
 const stream=mesh(new T.CylinderGeometry(.008,.002,1,6),pourWater,0,0,0,coffee);
 const steam=group('Steam rising from pot',coffee);
 const puffs=[];
 for(let i=0;i<4;i++){
  const puff=mesh(new T.IcosahedronGeometry(.036,1),new T.MeshBasicMaterial({color:0xc8c2b5,transparent:true,opacity:0,depthWrite:false}),0,0,0,steam);
  puffs.push(puff);
 }
 const potGrip=v(0,.258,.010), standGrip=v(.088,.027,0);
 const atStand=pos(coffeeStand,dz), preStand=pos(tent(.38,.66),.125), prePot=pos(tent(-.43,.55),.043);
 const potFinal=atStand.clone().add(v(0,.011,0));
 const outbound=makeRoute(T,coffeeRoutes.toTent), inbound=makeRoute(T,coffeeRoutes.toFire);
 const toTent=1.57, arrived=toTent+walkDistance(0,outbound.length,1.27).span;
 const carrying=arrived+3.25, atFire=carrying+walkDistance(0,inbound.length,1.27).span;
 const setStand=atFire+.7,setPot=setStand+2.75, brew=setPot+2.4, end=brew+13.0;
 const grip=(at,rel,yaw)=>rel.clone().applyAxisAngle(Y,yaw).add(at);
 const move=(obj,from,to,w,yaw,roll=0)=>{obj.position.copy(from).lerp(to,w);obj.rotation.set(0,yaw,roll,'YXZ');};
 function alignGrip(prop,handle,side,w){
  const wrist=rig.gp(rig.bone(side+'_hand'));
  const palm=wrist.lerp(rig.gp(rig.bone(side+'_hand_anchor')),.33);
  prop.position.addScaledVector(palm.sub(prop.localToWorld(handle.clone())),w);
 }

 function live(t){
  const phase=t<toTent?'coffee-rise':t<arrived?'coffee-to-tent':t<carrying?'coffee-fetch':t<atFire?'coffee-carry':t<brew?'coffee-setup':t<end?'coffee-brew':'coffee-ready';
  unfold(0);coffee.visible=true;pot.visible=stand.visible=true;lid.visible=knob.visible=t<brew+.85;liquid.visible=t>brew+2.12;
  lid.position.set(0,.160,0);knob.position.set(0,.181,0);
  canteen.visible=t>=brew+.60;tin.visible=t>=brew+3.35;
  steam.visible=t>brew+8.2;stream.visible=false;
  const homeAngle=TENT.yaw+Math.PI;
  move(pot,prePot,prePot,0,homeAngle);move(stand,preStand,preStand,0,homeAngle,1.18);
  if(t<toTent){
   const k=smooth(.27,1.42,t);
   const a=ready[0]-seat[0],b=ready[1]-seat[1];
   const x=seat[0]+a*k,z=seat[1]+b*k,yaw=wrap(seatYaw,outbound.yaw(0),smooth(.64,1.57,t));
   rig.base(x,z,yaw,seated,ground(x,z)-.015*(1-k),k,rig.rest);
   rig.turn('spine2',rig.side(),.22*Math.sin(k*Math.PI));
   rig.placeFeet(.34*(1-k));rig.hands(rig.local(.23,.70+.13*k,.27-.12*k),rig.local(-.22,.70+.08*k,.27-.19*k));
  }else if(t<arrived){
   rig.walk(outbound,walkDistance(t-toTent,outbound.length,1.27).d,0);
  }else if(t<carrying){
   const f=t-arrived,k=smooth(1.05,2.85,f);
   const bend=smooth(.12,1.15,f)*(1-smooth(1.5,3.0,f));
   const a=wrap(outbound.yaw(outbound.length),homeAngle,smooth(0,.66,f));
   const yaw=wrap(a,inbound.yaw(0),smooth(2.14,3.24,f));
   rig.base(...inside,yaw);rig.shift(-.24*bend,.12*bend);rig.turn('spine2',rig.side(),.67*bend);
   rig.placeFeet(.05);
   move(pot,prePot,rig.local(-.31,.60,.17),k,yaw);
   move(stand,preStand,rig.local(.31,.80,.10),k,yaw,1.18);
   // Lead with each palm before the handle leaves its resting spot.
   rig.hands(rig.local(.29,.85,.125).lerp(stand.localToWorld(standGrip.clone()),smooth(.15,1.05,f)),
    rig.local(-.29,.79,.10).lerp(grip(pot.position,potGrip,yaw),smooth(.15,1.05,f)));
   const locked=smooth(1.05,1.46,f);alignGrip(pot,potGrip,'r',locked);alignGrip(stand,standGrip,'l',locked);
  }else if(t<atFire){
   rig.walk(inbound,walkDistance(t-carrying,inbound.length,1.27).d);
   const yaw=rig.forward(),a=Math.atan2(yaw.x,yaw.z),s=.02*Math.sin((t-carrying)*8.0);
   move(pot,rig.local(-.31,.60+s,.17),prePot,0,a);move(stand,rig.local(.31,.80-s,.10),preStand,0,a,1.18);
   rig.hands(stand.localToWorld(standGrip.clone()),grip(pot.position,potGrip,a));
   alignGrip(pot,potGrip,'r',1);alignGrip(stand,standGrip,'l',1);
  }else if(t<brew){
   const yaw=wrap(inbound.yaw(inbound.length),fireYaw,smooth(0,.66,t-atFire));
   const setS=smooth(setStand+.45,setStand+2.1,t), setP=smooth(setPot+.25,setPot+1.68,t);
   const bendS=smooth(setStand,setStand+1.1,t)*(1-smooth(setStand+2.08,setStand+2.68,t));
   const bendP=smooth(setPot,setPot+.9,t)*(1-smooth(setPot+1.5,brew,t));
   const bend=Math.max(bendS,bendP);
   rig.base(...cook,yaw);rig.shift(-.27*bend,.12*bend);rig.turn('spine2',rig.side(),.68*bend);
   rig.placeFeet(.04);
   move(stand,rig.local(.31,.80,.10),atStand,setS,wrap(yaw,.46,setS),1.18*(1-setS));unfold(smooth(setStand+.32,setStand+1.36,t));
   move(pot,rig.local(-.31,.60,.17),potFinal,setP,wrap(yaw,.46,setP));
   rig.hands(stand.localToWorld(standGrip.clone()).lerp(rig.local(.27,.82,.08),smooth(setStand+2.08,setStand+2.63,t)),
    grip(pot.position,potGrip,pot.rotation.y).lerp(rig.local(-.28,.75,.11),smooth(setPot+1.65,brew,t)));
   alignGrip(pot,potGrip,'r',1-smooth(.55,1,setP));alignGrip(stand,standGrip,'l',1-smooth(.55,1,setS));
  }else{
   move(stand,atStand,atStand,0,.46);unfold(1);
   move(pot,potFinal,potFinal,0,.46);
   const f=t-brew, pouring=f>=.70&&f<3.35, adding=f>=3.55&&f<6.05;
   const reach=pouring?smooth(.70,1.42,f)*(1-smooth(2.57,3.35,f)):
    adding?smooth(3.55,4.22,f)*(1-smooth(5.25,6.05,f)):0;
   const lidReach=smooth(0,.60,f)*(1-smooth(.63,1.12,f));
   const tilt=1.16*reach;
   const sideSpot=pos([1.43,6.14],.025);
   const bend=reach*.95+lidReach*.7;
   rig.base(...cook,fireYaw);
   rig.shift(-.16*bend,.055*bend);rig.turn('spine2',rig.side(),.45*bend);
   rig.placeFeet(.05);
   const at=potFinal.clone().add(v(.13,.245,-.043)), hand=rig.local(-.28,.76,.13).lerp(at,reach);
   const jar=adding?tin:canteen;
   canteen.position.copy(sideSpot);tin.position.copy(sideSpot).add(v(.16,0,-.028));
   canteen.rotation.set(0,0,0);tin.rotation.set(0,0,0);
   if(pouring||adding){
    jar.position.lerp(hand.clone().add(v(.033,-.052,.018)),smooth(0,.35,reach));
    jar.rotation.set(0,.64,tilt,'YXZ');
    if(reach>.85){
     const from=jar.localToWorld(v(pouring?-.025:-.045,pouring?.145:.08,0)),to=potFinal.clone().add(v(0,.14,0));
     const d=from.clone().sub(to);
     stream.visible=true;stream.material=pouring?pourWater:pourCoffee;
     stream.position.copy(from).lerp(to,.5);stream.quaternion.setFromUnitVectors(Y,d.normalize());stream.scale.y=from.distanceTo(to);
    }
   }
   const lidHand=rig.local(.26,.80,.11).lerp(potFinal.clone().add(v(.025,.22,0)),lidReach);
   if(f>=.69){lid.visible=knob.visible=true;const shift=smooth(.67,1.14,f);
    lid.position.set(-.162*shift,.16-.124*shift,0);knob.position.set(-.162*shift,.181-.124*shift,0);
    if(shift>.99){lid.visible=knob.visible=false;}
   }
   rig.hands(lidHand,hand);
   rig.turn('neck1',rig.side(),.09+.16*bend);rig.turn('head',rig.side(),.12+.15*bend);
   steam.position.copy(potFinal).add(v(0,.161,0));
   if(steam.visible)for(let i=0;i<puffs.length;i++){
    const u=((f-8.2)*.66+i*.26)%1;
    const p=puffs[i];p.position.set(-.09*u+.029*Math.sin(u*5+i),u*.37,.07*u);
    p.scale.setScalar(.38+1.30*u);p.material.opacity=.135*Math.sin(u*Math.PI)*smooth(8.2,9.7,f);
   }
  }
  return phase;
 }
 coffee.visible=true;unfold(0);move(pot,prePot,prePot,0,TENT.yaw+Math.PI);move(stand,preStand,preStand,0,TENT.yaw+Math.PI,1.18);
 for(const p of [canteen,tin,steam,stream])p.visible=false;
 return {tick:live,service:{pot,potFinal,liquid,steam},marks:{toTent,arrived,carrying,atFire,setStand,setPot,brew,end}};
}
