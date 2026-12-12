import {fingerPicking,SPANISH_ROMANCE_SECONDS} from './finger-picking.mjs';
import {FIRE,ground} from '../layout.mjs';
import {coffeeRoutes,coffeeStand} from './camp-coffee.mjs?rev=relaxed1';
import {makeRoute,walkDistance,smooth} from './dad-return.mjs?rev=relaxed1';
import {eveningScript,PAGE_SECONDS} from './evening-script.mjs?rev=romance1';
export const eveningLabels={
 'back-to-seat':'Dad sits back down to read while the coffee brews.',
 'read':'Dad is reading The Wild by the fire.',
 'to-pot':'Dad gets up to pour a cup of coffee.',
 'pour':'Dad pours cowboy coffee.',
 'back-with-cup':'Dad carries his cup back to his seat.',
 'sip':'Dad takes a sip and sets the cup back down.',
 'cup-aside':'Dad sets his last cup on the log table.',
 'to-tent-dinner':'Dad heads to the tent for the skillet.',
 'fetch-skillet':'Dad gets the skillet and dinner supplies.',
 'carry-skillet':'Dad carries the skillet to the fire.',
 'cook':'Dad sears a small steak and flips two over-easy eggs.',
 'carry-dinner':'Dad brings his supper back to his seat.',
 'eat':'Dad eats his steak and eggs and finishes his coffee.',
 'to-wash':'Dad carries the dishes to the wash tub.',
 'wash':'Dad washes his dishes in the tub.',
 'to-tent-dishes':'Dad carries the clean dishes back to the tent.',
 'stow-dishes':'Dad puts the dishes away and gets his guitar.',
 'carry-guitar':'Dad carries his acoustic guitar to the fire.',
 'sit-guitar':'Dad sits down with his guitar.',
 'guitar':'Dad plays Spanish Romance by the fire.',
 'night':'Dad rests by the fire under the stars.'
};
export function createEvening(T,scene,rig,seated,seat,coffee,readPose){
 const seq=eveningScript(), up=new T.Vector3(0,1,0);
 const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
 const root=new T.Group();root.name='Dad’s evening props';root.visible=false;scene.add(root);
 const g=(name,parent=root)=>{const o=new T.Group();o.name=name;parent.add(o);return o;};
 const mat=(c,r=.74,m=0)=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m});
 const iron=mat(0x252525,.74,.45), cream=mat(0xd1d8d4,.37,.22), blue=mat(0x253d60,.31,.24), brew=mat(0x3d1e12,.39),
 bark=mat(0x55321f),grain=mat(0xba8851),silver=mat(0x939085,.48,.47),wood=mat(0xbe742e,.37),
 darkWood=mat(0x603219,.58), black=mat(0x1f1713), white=mat(0xe8d5a1), yolk=mat(0xe49d25), water=mat(0x557f82,.27,.11),
 raw=mat(0xa35243), cooked=mat(0x683222), fat=mat(0xbc884f);
 const mesh=(p,geo,m,x=0,y=0,z=0)=>{const o=new T.Mesh(geo,m);p.add(o);o.position.set(x,y,z);return o;};
 const box=(p,m,w,h,d,x=0,y=0,z=0)=>mesh(p,new T.BoxGeometry(w,h,d),m,x,y,z);
 const cyl=(p,m,r1,r2,h,x=0,y=0,z=0,n=14)=>mesh(p,new T.CylinderGeometry(r1,r2,h,n),m,x,y,z);
 const ring=(p,m,r,t,x,y,z,flat=true)=>{
  const o=mesh(p,new T.TorusGeometry(r,t,5,18),m,x,y,z);if(flat)o.rotation.x=-Math.PI/2;return o;
 };
 const bar=(p,m,a,b,r)=>{
  const d=b.clone().sub(a),mid=a.clone().lerp(b,.5);
  const o=cyl(p,m,r,r,d.length(),...mid.toArray(),6);o.quaternion.setFromUnitVectors(up,d.normalize());return o;
 };
 const lathe=(p,m,points,n=16)=>mesh(p,new T.LatheGeometry(points.map(x=>new T.Vector2(...x)),n),m);
 const terrain=(x,z,y=0)=>v(x,ground(x,z)+y,z);
 const at=(p,y=0)=>terrain(p[0],p[1],y);
 const table=g('Small log side table');
 // Place by Dad’s right side, short of the armrest and out of the main trail.
 const sideTable=[.036,5.91];
 table.position.copy(at(sideTable));
 const tableTop=.345;
 cyl(table,bark,.195,.209,tableTop,0,tableTop*.5,0,13);
 cyl(table,grain,.192,.193,.018,0,tableTop,0,18);
 for(let i=1;i<=4;i++)ring(table,darkWood,i*.039,.0012,.004,tableTop+.009,-.004);
 const cup=g('Blue enamel coffee cup');
 lathe(cup,blue,[[.001,0],[.044,0],[.05,.012],[.054,.111],[.053,.116],[.049,.114],[.049,.102],[.046,.014],[.001,.012]]);
 ring(cup,cream,.052,.0025,0,.114,0);
 ring(cup,blue,.031,.005,-.064,.057,0,false).scale.y=1.15;
 const cupLevel=cyl(cup,brew,.048,.048,.002,0,.089,0);
 const cupHome=at(sideTable,tableTop+.011).add(v(.043,0,.054));
 const dishHome=at(sideTable,tableTop+.011).add(v(-.036,0,-.046));
 const plate=g('Enamel dinner plate');
 lathe(plate,cream,[[0,.004],[.11,.004],[.137,.009],[.143,.018],[.139,.025],[.131,.021],[.109,.014],[0,.014]],19);
 ring(plate,blue,.136,.0022,0,.021,0);
 const pan=g('Cast-iron skillet');
 lathe(pan,iron,[[0,.001],[.132,.001],[.145,.008],[.153,.039],[.147,.039],[.135,.014],[0,.014]],18);
 box(pan,iron,.169,.024,.039,.204,.024,0);
 const food=g('Steak and two eggs');
 const sh=new T.Shape();
 sh.moveTo(-.077,-.022);sh.bezierCurveTo(-.065,-.055,.009,-.06,.054,-.028);sh.bezierCurveTo(.095,.017,.049,.050,.012,.048);sh.bezierCurveTo(-.038,.043,-.086,.027,-.077,-.022);
 const cut=new T.ExtrudeGeometry(sh,{depth:.017,bevelEnabled:true,bevelThickness:.004,bevelSize:.004,bevelSegments:1,steps:1,curveSegments:8});
 cut.rotateX(-Math.PI/2);
 const steak=mesh(food,cut,raw,-.026,.023,.03);steak.scale.set(.96,1,.8);
 const sear=[];
 for(let i=0;i<4;i++)sear.push(bar(steak,iron,v(-.038+i*.023,.019,-.024),v(-.02+i*.023,.019,.024),.0013));
 const eggs=[];
 for(const x of [.056,-.038]){
  const egg=g('Over-easy egg',food);egg.position.set(x,.031,-.064);
  const spill=mesh(egg,new T.SphereGeometry(1,12,6),white);
  spill.scale.set(.035,.007,.034);
  const top=mesh(egg,new T.SphereGeometry(1,12,6),yolk,.004,.004,.002);top.scale.set(.016,.006,.018);
  mesh(egg,new T.SphereGeometry(1,9,5),white,0,-.002,0).scale.set(.032,.005,.030);eggs.push(egg);
 }
 const utensil=g('Camp fork');
 box(utensil,silver,.013,.010,.162,0,0,0);
 for(let i=-1;i<=1;i++)box(utensil,silver,.003,.004,.030,.006*i,0,.081);
 const spatula=g('Camp turner');
 box(spatula,darkWood,.019,.014,.12,0,0,-.038);box(spatula,silver,.048,.007,.067,0,0,.058);
 const forkBite=mesh(utensil,new T.BoxGeometry(.022,.012,.022),cooked,0,.012,.077);
 const basin=g('Galvanized wash tub');
 const wash=[1.43,5.41], tub=[1.84,5.40];
 basin.position.copy(at(tub,.107));
 const tubStand=g('Low wash tub stand');tubStand.position.copy(at(tub));
 for(const z of [-.145,.145])box(tubStand,bark,.44,.079,.095,0,.046,z);
 for(const x of [-.146,0,.146])box(tubStand,grain,.128,.023,.36,x,.096,0);
 lathe(basin,silver,[[0,0],[.161,0],[.205,.034],[.229,.162],[.222,.174],[.214,.159],[.19,.04],[0,.025]],18);
 ring(basin,silver,.224,.008,0,.168,0);
 cyl(basin,water,.203,.203,.004,0,.126,0,20);
 const cloth=g('Rolled dishcloth');
 mesh(cloth,new T.SphereGeometry(1,9,6),mat(0x9a9377)).scale.set(.037,.015,.025);
 const ripple=ring(basin,cream,.099,.0017,0,.13,0);
 const stream=cyl(root,brew,.006,.006,1,0,0,0,6);stream.visible=false;
 const guitar=g('Dad’s acoustic guitar');
 const outline=new T.Shape();
 outline.moveTo(-.35,0);outline.bezierCurveTo(-.35,.2,-.21,.24,-.09,.149);
 outline.bezierCurveTo(-.015,.092,.036,.157,.077,.144);outline.bezierCurveTo(.128,.127,.108,.054,.137,.041);outline.lineTo(.137,0);
 outline.bezierCurveTo(.136,-.111,.117,-.161,.058,-.135);outline.bezierCurveTo(-.035,-.087,-.058,-.14,-.139,-.173);
 outline.bezierCurveTo(-.263,-.219,-.35,-.153,-.35,0);
 const gt=new T.ExtrudeGeometry(outline,{depth:.068,bevelEnabled:true,bevelThickness:.006,bevelSize:.008,bevelSegments:1,steps:1,curveSegments:10});
 mesh(guitar,gt,[wood,darkWood]);
 // The soundboard faces local +Z; the neck and tuning pegs point toward Dad’s left.
 cyl(guitar,black,.060,.060,.001,.032,0,.075,20).rotation.x=Math.PI/2;
 ring(guitar,darkWood,.065,.002,.032,0,.076,false);
 box(guitar,darkWood,.57,.075,.035,.378,0,.051);box(guitar,black,.59,.069,.009,.381,0,.074);
 box(guitar,darkWood,.135,.102,.035,.724,0,.05).rotation.y=-.10;
 box(guitar,darkWood,.036,.118,.014,-.137,0,.083);
 for(let n=0;n<12;n++)box(guitar,silver,.002,.068,.003,.13+n*.041,0,.080);
 for(let i=0;i<6;i++){
  const y=(i-2.5)*.009;
  bar(guitar,silver,v(-.136,y,.091),v(.727,y,.08),.00075);
  cyl(guitar,silver,.009,.009,.024,.690+(i%3)*.026,(i>=3?1:-1)*.058,.046,6).rotation.x=Math.PI/2;
 }
 const stove=[1.63,6.53], seatedPoint=[seat.x,seat.z], standIn=[.99,5.98];
 const standPath=[standIn,[1.32,5.69],[1.51,5.91],[1.64,6.20],stove];
 const tentAt=coffeeRoutes.toTent.at(-1);
 const pRoutes={
  stove:makeRoute(T,standPath),seat:makeRoute(T,standPath.slice().reverse()),
  tent:makeRoute(T,coffeeRoutes.toTent),fire:makeRoute(T,coffeeRoutes.toFire),
  wash:makeRoute(T,[standIn,[1.26,5.78],wash]),
  washTent:makeRoute(T,[wash,[1.24,5.48],...coffeeRoutes.toTent.slice(1)]),
  guitar:makeRoute(T,coffeeRoutes.toTent.slice().reverse())
 };
 const stoveYaw=Math.atan2(FIRE.x-stove[0],FIRE.z-stove[1]), tentYaw=Math.PI+.38;
 const pot=coffee.service.pot,potHome=coffee.service.potFinal;
 const grill=at(coffeeStand,.307),emptyPot=terrain(1.36,6.34,.018),tentPot=terrain(tentAt[0]+.27,tentAt[1]-.44,.041);
 const panCarry=v();
 const fade=(a,b,f)=>smooth(a,b,f);
 const wave=(t,a,b,c,d)=>fade(a,b,t)*(1-fade(c,d,t));
 const go=(route,u,load=0)=>rig.walk(route,walkDistance(u*walkDistance(0,route.length).span,route.length).d,load);
 const orient=(x,z,yaw,lean=0)=>{
  rig.base(x,z,yaw);rig.shift(-.21*lean,.075*lean);rig.turn('spine2',rig.side(),.59*lean);
  rig.placeFeet(.065);rig.hands(rig.local(.27,.78,.12),rig.local(-.27,.78,.12));
 };
 const face=(x,z,xx,zz)=>Math.atan2(xx-x,zz-z);
 const mixYaw=(a,b,k)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*k;
 const fix=(o,p,turn=0,bend=0)=>{o.position.copy(p);o.rotation.set(0,turn,bend,'YXZ');};
 const palm=(side)=>rig.gp(rig.bone(side+'_hand')).lerp(rig.gp(rig.bone(side+'_hand_anchor')),.30);
 // Put the plate above an open palm. Using the side or top of the wrist
 // makes the plate intersect the cuff instead of resting on the hand.
 function carryPlate(side,yaw){
  rig.grip(side,rig.forward(),rig.side().multiplyScalar(side==='l'?1:-1));
  const pad=rig.gp(rig.bone(side+'_hand')).lerp(rig.gp(rig.bone(side+'_mid1')),.82);
  fix(plate,pad.addScaledVector(rig.forward(),.106).add(v(0,.046,0)),yaw);
 }

 function carry(o,side,off,yaw,roll=0){
  o.rotation.set(0,yaw,roll,'YXZ');o.position.copy(palm(side)).sub(off.clone().applyQuaternion(o.quaternion));
 }
 function sit(u,reverse,heading){
  const m=reverse?1-u:u;
  const xx=T.MathUtils.lerp(standIn[0],seat.x,m),zz=T.MathUtils.lerp(standIn[1],seat.z,m);
  rig.base(xx,zz,mixYaw(heading,seat.yaw,m),rig.rest,ground(xx,zz)-.015*m,m,seated);
  rig.turn('spine1',rig.side(),.34*Math.sin(Math.PI*m));
  rig.shift(-.062*Math.sin(Math.PI*m),.037*Math.sin(Math.PI*m));
  rig.placeFeet(.026+.334*m);
  rig.hands(rig.local(.23,.80-.10*m,.15+.10*m),rig.local(-.23,.80-.10*m,.15+.10*m));
 }
 function holdCup(t,amount,{from=cupHome,sink=cupHome,other=null}={}){
  const take=fade(.10,.70,t), drink=wave(t,.70,1.43,1.91,2.52);
  const back=fade(2.49,3.08,t), isolated=take*(1-back);
  // Place the near rim at the lips, not the wrist. Pitch the base away
  // from the chin, and pivot about the rim for the whole sip.
  const head=rig.bone('head');
  const lip=head.localToWorld(v(0,-.085,.136)).addScaledVector(rig.forward(),.010);
  const roll=-.65*drink;
  cup.rotation.set(roll,seat.yaw,0,'YXZ');
  const lipRim=v(0,.114,-.052).applyQuaternion(cup.quaternion);
  const mid=rig.local(-.183,.755,.444);
  if(drink>0)mid.lerp(lip.sub(lipRim),drink);
  cup.position.copy(from).lerp(mid,take).lerp(sink,back);
  const w=cup.localToWorld(v(-.196,.043,-.007));
  const elbow=rig.local(-.373,.79+.06*drink,.18+.16*drink);
  rig.hands(other,w,[rig.local(.17,.672,.36),elbow]);
  const axis=(x,y,z)=>v(x,y,z).applyQuaternion(cup.quaternion);
  rig.grip('r',axis(1,.14,.06),axis(-.10,.95,.14),Math.max(.82,isolated));
  for(const finger of ['index','mid','ring','pinky']){
   rig.turn('r_'+finger+'1',axis(0,-1,0),.28*isolated);
   rig.turn('r_'+finger+'2',axis(0,-1,0),.52*isolated);
  }
  // Preserve the exact grip despite arm reach limits. Before pickup and
  // after release, the cup stays put on the table.
  cup.position.addScaledVector(rig.gp(rig.bone('r_hand')).sub(w),isolated);
  cupLevel.visible=amount>.015;cupLevel.position.y=.018+.078*amount;
 }
 const handAt=(o,side,target,grip,yaw,weight=1)=>{
  rig.hands(side==='l'?target:null,side==='r'?target:null);
  o.position.lerp(palm(side).sub(grip.clone().applyAxisAngle(up,yaw)),weight);
 };
 function reset(e){
  root.visible=true;for(const o of [cup,plate,food,pan,utensil,spatula,basin,guitar,stream,cloth])o.visible=false;
  fix(cup,cupHome,seat.yaw);fix(plate,dishHome);fix(food,dishHome);
  fix(pan,grill,1.25);fix(guitar,v());fix(spatula,v());fix(utensil,v());
  cupLevel.visible=e.cup>.015;cupLevel.position.y=.018+.078*e.cup;
  steak.scale.set(.96,1,.8);steak.rotation.x=0;steak.position.y=.023;steak.visible=true;steak.material=raw;forkBite.visible=false;
  for(const line of sear)line.visible=false;
  for(const egg of eggs){egg.visible=true;egg.rotation.x=0;egg.position.y=.031;egg.scale.setScalar(1);}
  fix(pot,e.pot>0?potHome:e.start<seq.chapters.cleanup?emptyPot:tentPot,.46);coffee.service.steam.visible=e.pot>0;
  coffee.service.steam.position.copy(pot.position).add(v(0,.159,0));
  coffee.service.liquid.visible=e.pot>0;
  coffee.service.liquid.position.y=.034+.029*e.pot;
  if(e.start>=seq.chapters.coffee&&e.start<seq.chapters.cleanup&&e.kind!=='to-pot'&&e.kind!=='pour')cup.visible=e.pot<3;
  tubStand.visible=basin.visible=e.start>=seq.chapters.cleanup;
 }
 function render(time){
  const e=seq.sample(time),{age:a,d,kind}=e,u=a/d;reset(e);
  if(kind==='back-to-seat'||kind==='back-with-cup'||kind==='cup-aside'||kind==='carry-dinner'){
   const c=kind==='back-with-cup'||kind==='cup-aside', meal=kind==='carry-dinner';
   if(u<.64)go(pRoutes.seat,u/.64,c||meal?1:0);else sit(fade(.64,1,u),false,pRoutes.seat.yaw(pRoutes.seat.length));
   if(c){
    const close=fade(.64,.91,u),release=fade(.92,1,u),carryW=rig.carryTarget(-.254,.84,.225);
    cup.visible=true;fix(cup,cupHome,seat.yaw);
    const setW=cup.localToWorld(v(-.196,.043,-.007));
    rig.hands(null,carryW.clone().lerp(setW,close).lerp(rig.local(-.24,.73,.26),release));
    rig.grip('r',rig.side().add(v(0,.14,0)),v(0,.95,.14),1-release);
    const offset=v(-.196,.043,-.007).applyQuaternion(cup.quaternion);
    cup.position.lerp(rig.gp(rig.bone('r_hand')).sub(offset),1-release);
   }
   if(meal){
    pan.visible=true;plate.visible=food.visible=true;
    rig.hands(rig.carryTarget(.26,.85,.27),null);
    carryPlate('l',seat.yaw);plate.position.lerp(dishHome,fade(.73,.99,u));food.position.copy(plate.position);
    steak.material=cooked;for(const line of sear)line.visible=true;
   }
  }else if(kind==='read'||kind==='sip'){
   const virtual=kind==='read'?12*(e.page+a/PAGE_SECONDS):12*e.page+.2;
   const serving=kind==='sip'?wave(a,0,.62,2.54,3.17):0;
   readPose(virtual,serving);
   if(kind==='sip'){
    cup.visible=true;
    const amount=T.MathUtils.lerp(e.cup,e.cupAfter,fade(1.28,1.90,a));
    holdCup(a,amount);
   }
  }else if(kind==='to-pot'){
   if(u<.31)sit(fade(0,.31,u),true,pRoutes.stove.yaw(0));else go(pRoutes.stove,(u-.31)/.69);
  }else if(kind==='pour'){
   cup.visible=true;
   const pickup=fade(.16,1.34,a), tilt=wave(a,1.27,2.02,2.81,3.31), put=fade(3.08,4.23,a);
   orient(...stove,stoveYaw,wave(a,.06,.78,3.65,4.35)*.88);
   const lhs=rig.local(.25,.80,.44).lerp(rig.local(.16,.77,.49),tilt), rhs=rig.local(-.23,.79,.44);
   cup.position.copy(rhs).add(v(.033,-.055,0));
   const landing=e.potAfter===0?emptyPot:potHome;
   const handle=potHome.clone().add(v(0,.258,0)).lerp(lhs,pickup).lerp(landing.clone().add(v(0,.258,0)),put);
   rig.hands(handle,rhs);
   cupLevel.position.y=.018+.078*fade(1.68,3.11,a);cupLevel.visible=a>1.68;
   carry(cup,'r',v(-.065,.058,0),4.61);
   pot.rotation.set(0,4.63,-1.13*tilt,'YXZ');
   const lifted=fade(.54,1.34,a)*(1-put);
   pot.position.copy(potHome).lerp(landing,put).lerp(palm('l').sub(v(0,.253,0).applyQuaternion(pot.quaternion)),lifted);
   if(tilt>.7){
    const target=cup.localToWorld(v(0,.107,0)), nozzle=pot.localToWorld(v(.159,.17,0));
    const z=target.clone().sub(nozzle);
    stream.position.copy(nozzle).lerp(target,.5);stream.scale.y=z.length();
    stream.quaternion.setFromUnitVectors(up,z.normalize());stream.visible=true;
   }
   const fill=T.MathUtils.lerp(e.pot,e.potAfter,fade(1.7,3.07,a));
   coffee.service.liquid.position.y=.034+.029*fill;coffee.service.liquid.visible=fill>.03;coffee.service.steam.visible=fill>.03;
   coffee.service.steam.position.copy(pot.position).add(v(0,.159,0));
  }else if(kind==='to-tent-dinner'||kind==='to-tent-dishes'||kind==='carry-skillet'||kind==='carry-guitar'){
   const carrying=kind==='carry-skillet'||kind==='carry-guitar'||kind==='to-tent-dishes';
   if(kind==='to-tent-dinner'&&u<.155)sit(fade(0,.155,u),true,pRoutes.tent.yaw(0));
   else go(kind==='carry-skillet'?pRoutes.fire:kind==='carry-guitar'?pRoutes.guitar:kind==='to-tent-dishes'?pRoutes.washTent:pRoutes.tent,kind==='to-tent-dinner'?(u-.155)/.845:u,carrying?1:0);
   const yaw=Math.atan2(rig.forward().x,rig.forward().z);
   if(kind==='carry-guitar'){
    guitar.visible=true;rig.hands(rig.carryTarget(.26,.83,.21),null);carry(guitar,'l',v(.23,0,.055),yaw,.88);
   }else if(kind==='carry-skillet'||kind==='to-tent-dishes'){
    pan.visible=plate.visible=utensil.visible=true;
    rig.hands(rig.carryTarget(.29,.89,.25),rig.carryTarget(-.26,.88,.31));
    carry(pan,'l',v(.208,.026,0),yaw+1.1,.18);carryPlate('r',yaw);
    utensil.position.copy(plate.position).add(v(0,.047,.024));utensil.rotation.y=yaw;
    if(kind==='to-tent-dishes'){cup.visible=true;fix(cup,plate.position.clone().add(v(.085,.024,0)),yaw);fix(pot,pan.position.clone().add(v(-.03,.049,0)),yaw);}
   }
  }else if(kind==='fetch-skillet'||kind==='stow-dishes'){
   const endYaw=kind==='fetch-skillet'?pRoutes.fire.yaw(0):pRoutes.guitar.yaw(0);
   const yaw=mixYaw(tentYaw,endYaw,fade(.73,1,u));
   const bend=wave(u,.02,.32,.56,.88);orient(...tentAt,yaw,bend);
   const f=rig.local(-.27,.73-.20*bend,.19+.11*bend),l=rig.local(.27,.79-.20*bend,.20+.11*bend);
   rig.hands(l,f);
   pan.visible=plate.visible=kind==='fetch-skillet'||u<.48;
   carry(pan,'l',v(.208,.026,0),yaw+1.1);carryPlate('r',yaw);
   if(kind==='stow-dishes'&&u<=.48){cup.visible=true;fix(cup,plate.position.clone().add(v(.08,.02,0)));fix(pot,pan.position.clone().add(v(-.04,.05,0)));}
   if(kind==='stow-dishes'&&u>.52){guitar.visible=true;carry(guitar,'l',v(.23,0,.055),yaw,.85);}
  }else if(kind==='cook'){
   pan.visible=food.visible=spatula.visible=true;
   const settle=fade(.43,2.18,a), act=wave(a,6.3,7.55,14.00,16.0);
   orient(...stove,stoveYaw,Math.max(wave(a,0,.88,1.61,3.1),act*.77));
   const carryFrom=rig.local(.29,.67,.24);
   fix(pan,carryFrom.lerp(grill,settle),1.25);
   panCarry.copy(pan.position).add(v(.057,.02,-.19));
   rig.hands(panCarry.lerp(rig.local(.26,.80,.15),fade(2.25,3.0,a)),null);
   food.position.copy(pan.position).add(v(0,.001,0));
   steak.visible=a>2.0;for(const egg of eggs)egg.visible=a>5.55;
   const flip=fade(10.8,11.68,a), turn=fade(6.85,7.55,a);
   steak.rotation.x=Math.PI*turn;steak.position.y=.025+.063*Math.sin(turn*Math.PI);
   steak.material=a>7.18?cooked:raw;
   for(const line of sear)line.visible=a>7.18;
   for(const egg of eggs){egg.rotation.x=flip*Math.PI;egg.position.y=.032+.065*Math.sin(flip*Math.PI);}
   const target=rig.local(-.28,.76,.14).lerp(grill.clone().add(v(.23,.12,-.085)),act);
   rig.hands(null,target);
   carry(spatula,'r',v(0,.007,-.044),stoveYaw,Math.sin(a*2.6)*act*.34);
  }else if(kind==='eat'){
   pan.visible=plate.visible=food.visible=utensil.visible=true;
   sit(1,false,seat.yaw);
   const component=a<8?0:a<15?1:2;
   const part=a<8?a:a<15?a-8:a-15;
   const drink=a>3.72&&a<6.87||a>10.92&&a<14.23||a>17.8;
   const bite=wave(part,.5,1.4,2.25,3.3);
   const p=rig.local(.18,.716,.34), mouth=rig.gp(rig.bone('head')).addScaledVector(rig.forward(),.116).add(v(0,-.065,0));
   rig.hands(p,null);
   carryPlate('l',seat.yaw);food.position.copy(plate.position);
   steak.material=cooked;for(const line of sear)line.visible=true;
   steak.scale.setScalar(Math.max(.27,1-.82*fade(1.05,17.1,a)));
   eggs[0].scale.setScalar(1-fade(3.1,10.65,a));eggs[1].scale.setScalar(1-fade(10.5,17.8,a));
   cup.visible=true;
   if(drink){
    utensil.visible=false;
    const off=component===0?3.72:component===1?10.92:17.8;
    const fill=[.69,.36,0][component], start=[1,.69,.36][component];
    holdCup(a-off,T.MathUtils.lerp(start,fill,fade(1.25,1.95,a-off)),{other:p});
   }else{
    const rhs=dishHome.clone().lerp(plate.position.clone().add(v(0,.06,.04)),.8).lerp(mouth,bite);
    rig.hands(null,rhs);
    carry(utensil,'r',v(0,0,-.057),seat.yaw);
    forkBite.visible=bite>.4&&part<2.0;
    cupLevel.visible=component<2||a<17.8;
    cupLevel.position.y=.018+.078*(a<3.72?1:a<10.92?.69:a<17.8?.36:0);
   }
  }else if(kind==='to-wash'||kind==='wash'){
   basin.visible=pan.visible=plate.visible=utensil.visible=true;
   if(kind==='to-wash'){
    if(u<.30)sit(fade(0,.30,u),true,pRoutes.wash.yaw(0));else go(pRoutes.wash,(u-.3)/.7,1);
    rig.hands(rig.carryTarget(.29,.89,.25),rig.carryTarget(-.26,.88,.31));
    const y=Math.atan2(rig.forward().x,rig.forward().z);
    carry(pan,'l',v(.208,.026,0),y+1.3);
    carryPlate('r',y);utensil.position.copy(plate.position).add(v(0,.04,0));
    cup.visible=true;fix(cup,plate.position.clone().add(v(.08,.024,0)),y);
    fix(pot,emptyPot.clone().lerp(basin.position.clone().add(v(.24,.014,0)),fade(.50,.98,u)),.46);
   }else{
    const bend=wave(a,.02,1.85,9.08,10.71);
    const angle=face(...wash,...tub);
    const incoming=pRoutes.wash.yaw(pRoutes.wash.length), depart=pRoutes.washTent.yaw(0);
    rig.base(...wash,mixYaw(mixYaw(incoming,angle,fade(0,1.0,a)),depart,fade(9.55,10.79,a)));
    rig.shift(-.515*bend,-.045*bend);
    rig.turn('hip',rig.side(),.215*bend);
    rig.turn('spine1',rig.side(),.60*bend);
    rig.turn('spine2',rig.side(),.30*bend);
    rig.turn('head',rig.side(),.22*bend);
    rig.placeFeet(.015);
    const center=basin.localToWorld(v(-.006,.150,0));
    const y=angle;
    const items=[
     [plate,v(-.15,.151,.10),.0,.041,v(-.121,.027,-.005),v(-.042,.027,0)],
     [pan,v(.112,.034,-.14),1.30,.003,v(.175,.038,0),v(.020,.035,0)],
     [cup,v(.143,.146,.076),.05,-.005,v(-.058,.051,0),v(.032,.101,.001)]
    ];
    const mode=a<4.65?0:a<7.40?1:2,start=[1.30,4.65,7.40][mode],end=[4.65,7.40,9.37][mode];
    const scrub=wave(a,start,start+.47,end-.50,end);
    const rippleBeat=Math.sin(a*11)*scrub;
    const close=fade(0,1.70,a), release=fade(9.25,10.79,a);
    const carryL=rig.local(.29,.89,.25), carryR=rig.local(-.26,.88,.31);
    cup.visible=true;
    for(const [o,home,yaw] of items)fix(o,basin.localToWorld(home),y+yaw);
    const [work,home,yaw,raise,support,sponge]=items[mode];
    const slope=.15*Math.sin(a*3.2)*scrub;
    fix(work,basin.localToWorld(home).lerp(center.clone().add(v(0,raise,.015)),scrub),y+yaw,slope);
    const left=work.localToWorld(support.clone()), right=work.localToWorld(sponge.clone().add(v(rippleBeat*.055,0,rippleBeat*.026)));
    if(mode>0){
     const [last,,,,l0,r0]=items[mode-1], settle=fade(start,start+.46,a);
     left.lerp(last.localToWorld(l0.clone()),1-settle);
     right.lerp(last.localToWorld(r0.clone()),1-settle);
    }
    const tight=close*(1-release);
    const lw=carryL.lerp(left.clone().addScaledVector(rig.side(),.083),tight);
    const rw=carryR.lerp(right.clone().addScaledVector(rig.side(),-.090).add(v(0,.022,0)),tight);
    rig.hands(lw,rw,[rig.local(.27,.62,.05),rig.local(-.29,.62,.02)]);
    rig.grip('l',rig.side().negate().add(v(0,-.16,0)),rig.forward(),tight);
    rig.grip('r',rig.side().add(v(0,-.18,0)),rig.forward().negate(),tight);
    cloth.visible=scrub>.15;cloth.position.copy(palm('r')).lerp(rig.gp(rig.bone('r_mid2')),.72).add(v(0,-.016,0));
    const travel=1-tight;
    if(a<1.7||a>9.25){
     const carryPos=(side,offset)=>palm(side).sub(offset.applyAxisAngle(up,y));
     const support=rig.gp(rig.bone('r_hand')).lerp(rig.gp(rig.bone('r_mid1')),.82).addScaledVector(rig.forward(),.106).add(v(0,.046,0));
     plate.position.lerp(support,travel);
     pan.position.lerp(carryPos('l',v(.208,.026,0).applyAxisAngle(up,1.3)),travel);
     cup.position.lerp(plate.position.clone().add(v(.08,.024,0)),travel);
    }
    fix(utensil,plate.position.clone().add(v(0,.032,.02)),.72);
    fix(pot,basin.position.clone().add(v(.24,-.076,0)),.46);
    ripple.scale.setScalar(.90+.25*Math.sin(a*6.8)*scrub);ripple.visible=scrub>.15;
   }
  }else if(kind==='sit-guitar'||kind==='guitar'||kind==='night'){
   guitar.visible=true;
   sit(kind==='sit-guitar'?fade(0,1,u):1,false,pRoutes.guitar.yaw(pRoutes.guitar.length));
   const notes=fingerPicking(kind==='night'?SPANISH_ROMANCE_SECONDS:kind==='guitar'?a:0);
   const settle=kind==='sit-guitar'?fade(.08,.92,u):1;
   rig.turn('spine2',up,.15*settle);
   rig.turn('r_shoulder',up,.30*settle);
   rig.turn('l_shoulder',up,-.28*settle);
   // Keep the back of the body against the shirt, not down on the knees.
   const chest=rig.local(.057,.958,.220);
   const sway=.006*Math.sin(a*1.45)*settle;
   guitar.position.copy(chest).add(v(0,sway,0));
   guitar.rotation.set(-.067,seat.yaw,.44,'YXZ');
   const fret=notes.fret;
   const to=(x,y,z)=>guitar.localToWorld(v(x,y,z));
   const axis=(x,y,z)=>v(x,y,z).applyQuaternion(guitar.quaternion);
   const [bass,index,middle,ring]=notes.digits;
   const activity=Math.max(index,middle,ring);
   const stringY=-.017+.007*bass-.006*activity;
   const left=to(fret,-.059,.178);
   // Approach from over the edge; keep the cuff and forearm on the
   // camera side of the soundboard as the wrist crosses the strings.
   const right=to(-.095,stringY+.025,.212+.004*bass);
   const yaw=pRoutes.guitar.yaw(pRoutes.guitar.length);
   if(settle<1){guitar.position.lerp(rig.local(.04,.77,.275),1-settle);guitar.rotation.set(-.067*settle,mixYaw(yaw,seat.yaw,settle),.44*settle+.88*(1-settle),'YXZ');}
   rig.hands(rig.local(.26,.83,.21).lerp(left,settle),rig.local(-.25,.82,.14).lerp(right,settle),
     [to(fret+.17,-.68,.56),to(-.42,.61,1.0)]);
   rig.grip('l',axis(.06,.94,-.335),axis(.98,-.05,.11),settle);
   rig.grip('r',axis(.65,-.41,-.65),axis(.56,.22,.74),settle);
   // Keep the wrist quiet. Fingers make short individual plucks as
   // detected attacks pass; the left hand changes shape along the frets.
   for(const [digit,amount] of [['index',index],['mid',middle],['ring',ring]]){
    rig.turn('r_'+digit+'1',axis(0,1,0),(.062+.20*amount)*settle);
    rig.turn('r_'+digit+'2',axis(0,1,0),(.092+.30*amount)*settle);
   }
   rig.turn('r_thumb1',axis(0,0,-1),(.037+.23*bass)*settle);
   rig.turn('r_thumb2',axis(0,0,-1),.17*bass*settle);
   for(const [digit,amount] of [['index',middle],['mid',ring],['ring',index]]){
    rig.turn('l_'+digit+'1',axis(-1,0,0),(.025+.11*amount)*settle);
    rig.turn('l_'+digit+'2',axis(-1,0,0),(.022+.09*amount)*settle);
   }
   rig.turn('head',rig.side(),.18+.035*Math.sin(a*2.7));
  }
  return e;
 }
 return {seq,render,props:{root,cup,cupLevel,pot,pan,basin,guitar,steak,eggs},routes:pRoutes};
}
