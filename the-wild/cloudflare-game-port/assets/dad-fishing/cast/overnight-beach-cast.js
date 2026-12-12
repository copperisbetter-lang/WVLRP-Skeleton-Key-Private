import {visitorGreeting} from './visitor-greeting.js';
const SPEED=.68, INLAND=12.5, TURN_TIME=1.2, rad=Math.PI/180;
export const blankets=[
 {group:1,x:-3.42,z:89.2,file:'rust-weave.jpg',hem:0xd4ba91},
 {group:2,x:3.02,z:89.04,file:'coastal-weave.jpg',hem:0xdbd8c3}
];
const SLOTS=blankets.flatMap(b=>[
 {key:'woman-'+b.group,name:'Woman '+b.group,pose:'Sunbathe',group:b.group,x:b.x-.56,z:b.z+.03,yaw:Math.PI},
 {key:'man-'+b.group,name:'Man '+b.group,pose:'Sit supported',group:b.group,x:b.x+.53,z:b.z-.13,yaw:Math.PI+(b.group===1?-.08:.06)}
]);
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
function safeAt(P,x,z,clear=.55){
 const y=P.ground(x,z);
 if(!Number.isFinite(y)||y<.22||P.rocks.some(r=>Math.hypot(x-r.x,z-r.z)<r.r+clear))throw Error('Unsafe beach point at '+x+', '+z);
 return y;
}
export function glanceTarget(actor,walker){
 if(!walker)return {yaw:0,pitch:0,amount:0};
 const dx=walker.x-actor.x,dz=walker.z-actor.z,d=Math.hypot(dx,dz);
 const delta=Math.atan2(dx,dz)-actor.yaw;
 const relative=Math.atan2(Math.sin(delta),Math.cos(delta));
 // Only register a passerby in front of the sitter. Limit the turn and ease it out as she walks past.
 const amount=smooth((9.2-d)/2.3)*smooth((90*rad-Math.abs(relative))/(25*rad));
 return {yaw:clamp(relative,-57*rad,57*rad)*amount,pitch:clamp(Math.atan2((walker.y+1.32)-(actor.y+.71),Math.max(d,.1)),0,8*rad)*amount,amount};
}
export function outingPlan(L,P){
 const places=SLOTS.map(s=>({...s,y:safeAt(P,s.x,s.z)}));
 const points=[];let distance=0,start=0;
 for(let i=3;i<=132;i+=.125){
  const q=Math.floor(i),a=i-q;
  let [x,z]=L.shore[q].map((v,k)=>v+(L.shore[q+1][k]-v)*a);
  const r=Math.hypot(x,z);x*=1+INLAND/r;z*=1+INLAND/r;
  const y=safeAt(P,x,z,.88);
  if(places.some(o=>Math.hypot(x-o.x,z-o.z)<1.35))throw Error('Walking path crosses a blanket');
  const prev=points.at(-1);if(prev)distance+=Math.hypot(x-prev.x,z-prev.z);
  points.push({x,y,z,d:distance});
  if(i===58.125)start=distance;
 }
 const duration=distance/SPEED,total=2*(duration+TURN_TIME);
 function getAt(travel){
  const d=Math.max(0,Math.min(distance,travel));
  let lo=0,hi=points.length-1;
  while(hi-lo>1){const mid=(hi+lo)>>1;if(points[mid].d<=d)lo=mid;else hi=mid;}
  const a=points[lo],b=points[hi],f=(d-a.d)/(b.d-a.d);
  const x=a.x+(b.x-a.x)*f,z=a.z+(b.z-a.z)*f;
  return {x,z,y:P.ground(x,z),d};
 }
 function bearing(d){const a=getAt(d-.4),b=getAt(d+.4);return Math.atan2(b.x-a.x,b.z-a.z);}
 function at(elapsed){
  const t=((elapsed+start/SPEED)%total+total)%total;
  let d,yaw,walking;
  if(t<=duration){d=t*SPEED;yaw=bearing(d);walking=true;}
  else if(t<duration+TURN_TIME){d=distance;yaw=bearing(d)+Math.PI*smooth((t-duration)/TURN_TIME);walking=false;}
  else if(t<=2*duration+TURN_TIME){d=distance-(t-duration-TURN_TIME)*SPEED;yaw=bearing(d)+Math.PI;walking=true;}
  else{d=0;yaw=bearing(0)+Math.PI*(1+smooth((t-2*duration-TURN_TIME)/TURN_TIME));walking=false;}
  return {...getAt(d),yaw,walking};
 }
 return {places,points,distance,speed:SPEED,start,duration,total,at,pointAtDistance:getAt};
}
const W=2.45,H=2.88, GROUND_LIFT=.014;
export function clothHeight(u,v){
 const e=Math.min(1-Math.abs(u*2-1),1-Math.abs(v*2-1));
 const corners=Math.pow(Math.abs(u*2-1)*Math.abs(v*2-1),10);
 const rim=Math.exp(-e*30);
 return GROUND_LIFT + .0025*Math.sin(u*52+v*29) + .0050*Math.sin(u*21-v*17)*rim+.029*corners;
}
function addBlanket(T,root,P,slot){
 const NX=26,NY=36,pos=[],uv=[],idx=[];
 for(let z=0;z<=NY;z++)for(let x=0;x<=NX;x++){
  const u=x/NX,v=z/NY,edgeX=Math.pow(Math.abs(u*2-1),9),edgeZ=Math.pow(Math.abs(v*2-1),9);
  const px=slot.x+(u-.5)*W+.019*Math.sin(v*22+u)*edgeX;
  const pz=slot.z+(v-.5)*H+.023*Math.sin(u*18+v)*edgeZ;
  pos.push(px,P.ground(px,pz)+clothHeight(u,v),pz);uv.push(u,1-v);
  if(x<NX&&z<NY){const i=z*(NX+1)+x;idx.push(i,i+NX+1,i+1,i+1,i+NX+1,i+NX+2);}
 }
 function mesh(name,p,i,m,textureUv){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));
  if(textureUv)g.setAttribute('uv',new T.Float32BufferAttribute(textureUv,2));g.setIndex(i);g.computeVertexNormals();
  const o=new T.Mesh(g,m);o.name=name;root.add(o);
 }
 const tex=new T.TextureLoader().load(new URL('./outing-blankets/'+slot.file,import.meta.url).href);
 tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;
 mesh('Shared blanket '+slot.group,pos,idx,new T.MeshStandardMaterial({map:tex,roughness:.99,side:T.DoubleSide}),uv);
 const lp=[],li=[];
 for(const end of [-1,1])for(let k=0;k<84;k++){
  const u=.025+k/83*.95, px=slot.x+(u-.5)*W;
  const pz=slot.z+end*(H/2-.007)+.023*Math.sin(u*18+(end>0?1:0));
  const h=P.ground(px,pz)+clothHeight(u,end>0?1:0);
  const d=.037+.016*Math.sin(k*3.819+end),sx=.009*Math.cos(k*2.397);
  const id=lp.length/3;
  lp.push(px-.005,h,pz,px+.005,h,pz,px+sx+.003,P.ground(px+sx,pz+end*d)+.011,pz+end*d,px+sx-.003,P.ground(px+sx,pz+end*d)+.011,pz+end*d);
  li.push(id,id+1,id+2,id,id+2,id+3);
 }
 mesh('Blanket fringe '+slot.group,lp,li,new T.MeshStandardMaterial({color:slot.hem,roughness:1,side:T.DoubleSide}));
}
// Subtle torso movement for sampled resting poses, not a repeated stand/sit loop.
export function restingChest(elapsed,index,isSunbathing){
 const cycle=isSunbathing?5.2+index*.23:4.6+index*.31;
 const phase=index*1.63;
 const wave=Math.sin(elapsed*Math.PI*2/cycle+phase);
 const settle=Math.sin(elapsed*.23+phase*.77)*Math.sin(elapsed*.099+phase);
 return (wave*(isSunbathing?.42:.62)+settle*.18)*rad;
}
export function addBeachOutingV2({T,scene,layout,physics,loader,getVisitorPosition=()=>null}){
 const plan=outingPlan(layout,physics);
 const root=new T.Group();root.name='Beach outing · shared blankets';scene.add(root);
 const status={loaded:[],failed:[],total:5,routeM:Math.round(plan.distance),blankets:blankets.length};
 for(const b of blankets)addBlanket(T,root,physics,b);
 const sitters=[], greetings=[], familyActors=[], resting=[];
 const q=new T.Quaternion(),parentQ=new T.Quaternion(),localUp=new T.Vector3(),localRight=new T.Vector3();
 let walker=null,elapsed=0,animAccum=0,restAccum=0,tourPose=null;
 function tick(dt){
  if(!Number.isFinite(dt)||dt<0)return;
  for(const g of greetings)if(!g.guided)g.greeting.restore();
  if(!tourPose)elapsed+=dt;restAccum+=dt;
  const p=walker?(tourPose??plan.at(elapsed)):null;
  if(restAccum>=1/18){
   restAccum=0;
   for(const a of resting){
    if(a.actor.guided){a.wasGuided=true;continue;}
    if(a.wasGuided){a.rest.copy(a.chest.quaternion);a.wasGuided=false;}
    a.chest.quaternion.copy(a.rest).multiply(q.setFromAxisAngle(a.axis,restingChest(elapsed,a.index,a.sun)));
   }
  }
  if(walker&&p){
  walker.anchor.position.set(p.x,p.y+.018,p.z);
  walker.anchor.rotation.y=p.yaw;
  if(p.walking!==walker.walking){
    if(walker.walking===null){(p.walking?walker.walk:walker.idle).reset().play();}
    else if(p.walking){walker.walk.reset().play().crossFadeFrom(walker.idle,.24,false);}
    else{walker.idle.reset().play().crossFadeFrom(walker.walk,.24,false);}
    walker.walking=p.walking;
  }
  animAccum+=dt;
  if(animAccum>=1/25){walker.mix.update(animAccum);animAccum=0;}
  }
  for(const m of sitters){
   if(m.actor.guided)continue;
   const target=glanceTarget(m.slot,p);
   const damping=1-Math.exp(-dt/(target.amount>.015?.32:.57));
   m.yaw+=(target.yaw-m.yaw)*damping;m.pitch+=(target.pitch-m.pitch)*damping;
   m.head.parent.getWorldQuaternion(parentQ);parentQ.invert();
   localUp.set(0,1,0).applyQuaternion(parentQ);
   localRight.set(Math.cos(m.slot.yaw),0,-Math.sin(m.slot.yaw)).applyQuaternion(parentQ);
   m.head.quaternion.copy(m.rest).premultiply(q.setFromAxisAngle(localRight,-m.pitch)).premultiply(q.setFromAxisAngle(localUp,m.yaw));
  }
  const person=getVisitorPosition();
  for(const g of greetings)if(!g.guided)g.greeting.update(dt,person);
 }
 const slots=[...plan.places,{key:'woman-3',name:'Woman 3',walker:true,pose:'Walk'}];
 const done=(async()=>{
  for(const s of slots){
   try{
    const folder="./polished/actors/";
    const isWoman=s.key.startsWith('woman-');
    const name=s.walker?'beach-woman-3-tour.glb':'beach-'+s.key+(isWoman?'-greeting':'')+'.glb';
    const {scene:model,animations}=await loader.loadAsync(new URL(folder+name,import.meta.url).href);
    const anchor=new T.Group();anchor.name=s.name;
    const bounds=new T.Box3().setFromObject(model);
    if(bounds.isEmpty()||!Number.isFinite(bounds.min.y))throw Error('Empty model');
    const mix=new T.AnimationMixer(model),clip=n=>animations.find(a=>a.name.trim().toLowerCase()===n.toLowerCase());
    const a=clip(s.pose);if(!a||a.duration<=0)throw Error(s.pose+' not found');
    const greeting=visitorGreeting({T,model,kind:isWoman?'smile':'nod',phase:.11*slots.indexOf(s),maxTurn:s.walker?66:78});
    anchor.add(model);root.add(anchor);const actor={key:s.key,greeting,model,anchor,group:s.group,guided:false};greetings.push(actor);if(!s.walker)familyActors.push(actor);
    if(!s.walker){
     const act=mix.clipAction(a);act.setLoop(T.LoopOnce,1);act.clampWhenFinished=true;act.play();
     act.time=Math.max(0,a.duration-.025);mix.update(0);
     anchor.position.set(s.x,s.y+.018,s.z);anchor.rotation.y=s.yaw;
     const v=.86;
     const ahead=physics.ground(s.x+Math.sin(s.yaw)*v,s.z+Math.cos(s.yaw)*v);
     const behind=physics.ground(s.x-Math.sin(s.yaw)*v,s.z-Math.cos(s.yaw)*v);
     anchor.rotateX(-Math.atan2(ahead-behind,2*v));
     const chest=model.getObjectByName('spine_03');
     if(chest)resting.push({actor,chest,rest:chest.quaternion.clone(),axis:new T.Vector3(1,0,0),index:slots.indexOf(s),sun:s.pose==='Sunbathe',wasGuided:false});
     if(s.pose==='Sit supported'){
      const head=model.getObjectByName('head');if(!head?.parent)throw Error('Head bone missing');
      sitters.push({actor,head,rest:head.quaternion.clone(),slot:s,yaw:0,pitch:0});
     }
    }else{
     const idle=clip('Idle');if(!idle)throw Error('Walker Idle missing');
     walker={anchor,actor,mix,walk:mix.clipAction(a),idle:mix.clipAction(idle),walking:null};
     walker.walk.setEffectiveTimeScale(.564);tick(0);
    }
    status.loaded.push({key:s.key,clip:s.pose,group:s.group??null});
   }catch(e){status.failed.push({key:s.key,error:String(e)});console.warn('Blanket scene load',s.key,e);}
  }
  return status;
 })();
 return {plan,status,root,done,tick,getFamilyActors:(group)=>familyActors.filter(a=>a.group===group),getWalkerPosition:()=>walker?.anchor.position??null,
  getGuideActor:()=>walker?.actor??null,
  getGuidePose:()=>tourPose??plan.at(elapsed),
  setGuidePose(p){
   if(!walker)return;
   if(p){if(!tourPose)walker.actor.greeting.restore();walker.actor.guided=true;tourPose=p;}
   else if(tourPose){
    const d=tourPose.d,sign=tourPose.sign??1;
    elapsed=(sign<0?2*plan.duration+TURN_TIME-d/plan.speed:d/plan.speed)-plan.start/plan.speed;
    tourPose=null;walker.actor.guided=false;
   }
  },
  getVisitorGreetings:()=>greetings.map(g=>({key:g.key,...g.greeting.state})),
  getGlances:()=>sitters.map(s=>({key:s.slot.key,yaw:s.yaw,pitch:s.pitch})),
  replayPass(){if(!walker)return;for(const g of greetings)if(!g.guided)g.greeting.restore();elapsed=0;walker.walking=null;animAccum=0;for(const m of sitters){m.yaw=0;m.pitch=0;m.head.quaternion.copy(m.rest);}tick(0);}
 };
}
