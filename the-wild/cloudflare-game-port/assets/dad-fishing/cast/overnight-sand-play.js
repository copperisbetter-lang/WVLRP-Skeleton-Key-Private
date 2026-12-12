import {makeFamilyAngel,familyAngelDuration} from './overnight-family-angel.js?v=elbow2';
import {fitOriginalSwimBottom} from './play-coverage.js?v=3';
import {makeBlondeActivities} from './blonde-activities.js';
import {makeBucketActivities,bucketActivityDuration} from './overnight-bucket-activities.js?v=kid-gait1';
import {createAmbientKids} from './overnight-ambient-kids.js';
import {makeSandToss} from './sand-toss.js?v=beachwear';
import {visitorGreeting} from './visitor-greeting.js';
import {applyPackedSand} from '../real-sand.js?v=1';
const Z=86.62, X=0.0;
export const kids=[
 {key:'girl-5',age:5,height:1.09,family:1,x:-.65,z:.24,peak:1.35,role:'Pats a turret'},
 {key:'boy-6',age:6,height:1.15,family:2,x:-.03,z:.71,peak:3.05,role:'Scoops sand'},
 {key:'girl-7',age:7,height:1.20,family:2,x:.73,z:-.04,peak:4.9,role:'Smooths the wall'},
 {key:'boy-9',age:9,height:1.32,family:1,x:-.12,z:-.74,peak:6.85,role:'Packs a tower'}
];
export function sandPlayPlan(P,outing){
 const slots=kids.map(k=>{
  const x=k.x+X,z=k.z+Z,y=P.ground(x,z);
  const dx=(P.ground(x+.3,z)-P.ground(x-.3,z))/.6;
  const dz=(P.ground(x,z+.3)-P.ground(x,z-.3))/.6;
  const pathGap=Math.min(...outing.points.map(p=>Math.hypot(x-p.x,z-p.z)));
  if(y<.65||pathGap<1.42||P.rocks.some(r=>Math.hypot(x-r.x,z-r.z)<r.r+.55))throw new Error('Unsafe sand play slot '+k.key);
  return {...k,x,z,y,dx,dz,yaw:Math.atan2(-k.x,-k.z),pathGap};
 });
 return {slots,center:{x:X,y:P.ground(X,Z),z:Z}};
}
export function castleLayout() {
 const shapes=[{kind:'mound',x:0,z:0,r:.36,h:.094,y:.032,shade:'sand'}];
 for(const [x,z,r,h] of [[-.17,-.12,.082,.18],[.14,-.14,.075,.17],[.14,.13,.075,.17],[-.15,.13,.083,.165],[0,0,.115,.23]]){
  shapes.push({kind:'tower',x,z,r,h,y:h*.5+.039,shade:'sand'});
  for(let j=0;j<4;j++){
   const t=Math.PI*.5*j;shapes.push({kind:'block',x:x+r*.65*Math.cos(t),z:z+r*.65*Math.sin(t),r:r*.24,h:.028,y:h+.047,shade:'sand'});
  }
 }
 for(const k of kids){
  const a=Math.atan2(-k.x,-k.z), r=.47;
  const x=k.x+Math.sin(a)*r,z=k.z+Math.cos(a)*r;
  shapes.push({kind:'mound',x,z,r:.10,h:.15,y:.079,shade:'sand'});
 }
 shapes.push({kind:'pail',x:-.495,z:-.41,r:.075,h:.123,y:.064,shade:'amber'},{kind:'pail',x:.44,z:.44,r:.071,h:.11,y:.058,shade:'blue'});
 shapes.push({kind:'spade',x:-.37,z:.44,r:.030,h:.12,y:.014,shade:'blue'},{kind:'spade',x:.50,z:-.42,r:.030,h:.13,y:.016,shade:'amber'});
 return shapes;
}
export function addSandPlay({T,scene,physics,outing,loader,L,naturalSand=true,getVisitorPosition=()=>null,getFamilyActors=()=>[]}) {
 const plan=sandPlayPlan(physics,outing), root=new T.Group();root.name='Four children playing with sand';scene.add(root);
 const palette={sand:0xb89260,amber:0xf1ad37,blue:0x37abcb};
 const mats=Object.fromEntries(Object.entries(palette).map(([k,c])=>[k,new T.MeshStandardMaterial({color:c,roughness:k==='sand'?1:.73})]));
 if(naturalSand)applyPackedSand(T,mats.sand);
 const configs=castleLayout(),center=plan.center,pails=[];
 // Combine the small static prop meshes into one geometry per material.
 for(const [shade,onlyPail] of Object.keys(palette).flatMap(k=>k==='sand'?[[k,false]]:[[k,false],[k,true]])){
  const pos=[],nor=[],idx=[];
  for(const o of configs.filter(x=>x.shade===shade&&(x.kind==='pail')===onlyPail)){
   let g;
   if(o.kind==='mound'){g=new T.SphereGeometry(1,12,7);g.scale(o.r,o.h/2,o.r*.95);}
   else if(o.kind==='tower')g=new T.CylinderGeometry(o.r*.83,o.r,o.h,13,1);
   else if(o.kind==='block')g=new T.BoxGeometry(o.r*1.6,o.h,o.r*1.6);
   else if(o.kind==='spade'){g=new T.BoxGeometry(o.r*1.7,.012,o.h);g.rotateY(.4);}
   else {g=new T.CylinderGeometry(o.r,o.r*.69,o.h,12,1,true);g.translate(0,0,0);}
   const x=center.x+o.x,z=center.z+o.z;g.translate(x,physics.ground(x,z)+o.y,z);
   const a=g.getAttribute('position'),n=g.getAttribute('normal'),off=pos.length/3;
   for(let i=0;i<a.count;i++){pos.push(a.getX(i),a.getY(i),a.getZ(i));nor.push(n.getX(i),n.getY(i),n.getZ(i));}
   if(g.index)for(let i=0;i<g.index.count;i++)idx.push(off+g.index.getX(i));else for(let i=0;i<a.count;i++)idx.push(off+i);
   g.dispose();
  }
  const g=new T.BufferGeometry(); g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setIndex(idx);
  const props=new T.Mesh(g,mats[shade]);props.name=(onlyPail?'Spare pail · ':'Sand play props · ')+shade;root.add(props);if(onlyPail)pails.push(props);
 }
 const status={loaded:[],failed:[],total:kids.length,working:'Sand play'};
 const active=[], Y=new T.Vector3(0,1,0);
 let elapsed=0, ready=false,show=null,toss=null,family=null;
 const TOSS=.55,CRAWL=4.35,BUCKET=7.50,ANGEL=BUCKET+bucketActivityDuration+.85,ANGEL_DONE=ANGEL+7,FAMILY_START=ANGEL_DONE+1,END=FAMILY_START+1.70;
 // The older child lets the girl collect her pail first. Scope is the two bucket actors only.
 const bucketDelay=k=>k==='boy-9'?.62:0;
 const bucketTime=(t,k)=>t-BUCKET-bucketDelay(k);
 const bucketActive=(t,k)=>bucketTime(t,k)>=0&&bucketTime(t,k)<bucketActivityDuration;
 const byKey=k=>active.find(o=>o.key===k);
 // Visitors see independent dry-bank outings without pressing the directed-play button.
 // Each event uses the actors' authored rig posing and existing props.
 const ambient=createAmbientKids([
  ...['girl-7','boy-9'].map(key=>({
   key:'bucket:'+key,duration:bucketActivityDuration,ready:()=>!!byKey(key)?.ambientBucket,
   start(){pails.filter(p=>p.name.endsWith(key==='boy-9'?'amber':'blue')).forEach(p=>p.visible=false);},
   stop(){byKey(key)?.ambientBucket?.reset();pails.forEach(p=>p.visible=true);},
   update(dt,t){byKey(key).ambientBucket.update(dt,t);}
  })),
  {key:'sand-toss',duration:3.75,ready:()=>active.length===4,
   start(){toss??=makeSandToss({T,scene,physics,tosser:byKey('boy-6'),neighbors:active.filter(o=>o.key!=='boy-6')});},
   update(dt,t){toss.restore();toss.update(dt,t);},stop(){toss?.reset();}}
 ]);

 function stopActivities(){
  if(!show)return;
  family?.reset();family=null;
  toss?.reset();
  for(const o of active){o.blonde?.reset();if(o.bucketRunning){o.bucket?.reset();o.bucketRunning=false;}}
  show=null;pails.forEach(p=>p.visible=true);
 }
 function startActivities(){
  if(!ready||active.length!==4||!byKey('girl-5')?.blonde||!byKey('girl-7')?.bucket||!byKey('boy-9')?.bucket)return false;
  ambient.reset();stopActivities();setClip('Sand play',0);
  toss??=makeSandToss({T,scene,physics,tosser:byKey('boy-6'),neighbors:active.filter(o=>o.key!=='boy-6')});
  show={time:0,tossed:false,stage:'At the sandcastle',focus:null};
  return true;
 }
 function getActivities(){
  if(!show)return null;
  const {time,tossed}=show;
  if(family)return {time,tossed,label:family.info.label,focus:family.info.focus};
  if(show.done)return {time,tossed,label:'Back playing with her friends',focus:show.focus,done:true};
  if(time>=ANGEL_DONE&&!show.done){
   const f=byKey('girl-5').anchor.position.clone();f.y+=.48;
   return {time,tossed,label:'Sand angel complete',focus:f.toArray()};
  }
  const who=time>=ANGEL||time>=CRAWL&&time<BUCKET?[byKey('girl-5')]:time>=BUCKET?[byKey('girl-7'),byKey('boy-9')]:[byKey('boy-6')];
  const f=new T.Vector3();for(const o of who)f.add(o.anchor.position);
  f.multiplyScalar(1/who.length);f.y+=.48;
  let label=show.done?'Sand angel complete':time<1.8?'Sandcastle crew':time<4.3?'A handful of sand':time<BUCKET?'Young Explorer crawls across the sand':time<ANGEL?'Two buckets to the water':'Young Explorer makes a sand angel';
  return {time,tossed,label,focus:f.toArray()};
 }
 function tickActivities(dt){
  const t=show.time+=dt;
  if(family){
   family.update(Math.min(t-FAMILY_START,familyAngelDuration));
   for(const o of active)if(o.key!=='girl-5'){o.greeting.restore();o.mix.update(dt);}
   if(t>=FAMILY_START+familyAngelDuration){
    const child=byKey('girl-5');
    family.finish();family=null;
    child.mix.stopAllAction();child.action=child.mix.clipAction(child.clips.get('Sand play'));child.action.reset().play();child.mix.update(0);
    show.done=true;show.time=FAMILY_START+familyAngelDuration;
    show.focus=child.anchor.position.clone().add(new T.Vector3(0,.48,0)).toArray();
   }
   return;
  }
  pails.forEach(p=>p.visible=!bucketActive(t,p.name.endsWith('amber')?'boy-9':'girl-7'));
  toss?.restore();
  for(const o of active){
   o.greeting.restore();
   o.blonde?.restore();
   if(o.bucket&&bucketActive(t,o.key)){
    o.bucketRunning=true;
    o.bucket.update(dt,bucketTime(t,o.key));
   }else{
    if(o.bucketRunning){o.bucket.reset();o.bucketRunning=false;}
    o.mix.update(dt);
   }
  }
  if(t>=TOSS&&t<TOSS+3.75){
   const s=toss.update(dt,t-TOSS);
   if(s?.released)show.tossed=true;
  }
  const blonde=byKey('girl-5').blonde;
  if(t>=ANGEL)blonde.update(dt,Math.min(7,t-ANGEL),'angel');
  else if(t>=CRAWL)blonde.update(dt,Math.min(4.7,t-CRAWL),'crawl');
  if(t>=FAMILY_START){
   const child=byKey('girl-5'),parents=getFamilyActors(child.slot.family);
   if(parents.length===2){
    family=makeFamilyAngel({T,child,parents,physics,scene});family.update(t-FAMILY_START);
    return;
   }
  }
  if(t>END){show.done=true;show.time=END;show.focus=byKey('girl-5').anchor.position.clone().add(new T.Vector3(0,.48,0)).toArray();}
 }

 function setClip(name='Sand play',start=0){
  if(!['Sand play','Laugh','Giggle'].includes(name))return false;
  ambient.reset();stopActivities();
  status.working=name;elapsed=start;
  for(const o of active){
   o.greeting.restore();
   o.mix.stopAllAction();o.action=o.mix.clipAction(o.clips.get(name));
   o.action.reset().play();o.action.time=start;
   o.mix.update(0);
  }
  return true;
 }
 const done=Promise.all(plan.slots.map(async k=>{
  try {
   const suffix=k.key==='girl-5'?'':'-beachwear';
   const {scene:model,animations}=await loader.loadAsync(new URL('./polished/sand-swimwear-assets/kid-'+k.key+suffix+'.glb',import.meta.url).href);
   const clips=new Map(animations.map(a=>[a.name,a]));
   for(const n of ['Sand play','Laugh','Giggle'])if(!(clips.get(n)?.duration>0))throw new Error('Missing '+n);
   const anchor=new T.Group();anchor.name=k.key;anchor.position.set(k.x,k.y+.005,k.z);
   const slope=new T.Quaternion().setFromUnitVectors(Y,new T.Vector3(-k.dx,1,-k.dz).normalize());
   anchor.quaternion.copy(slope.multiply(new T.Quaternion().setFromAxisAngle(Y,k.yaw)));
   const g=visitorGreeting({T,model,kind:k.key.startsWith('girl')?'smile':'nod',phase:.12*kids.indexOf(k),maxTurn:77,near:4.7});
   if(k.key==='girl-5'){fitOriginalSwimBottom({T,model});model.scale.multiplyScalar(.8713858);model.position.y=-.0485;}
   anchor.add(model);root.add(anchor);
   const o={mix:new T.AnimationMixer(model),clips,anchor,model,key:k.key,slot:k,greeting:g,bucketRunning:false};
   if(k.key==='girl-5')o.blonde=makeBlondeActivities({T,model,anchor,physics,scene});
   if(L&&(k.key==='girl-7'||k.key==='boy-9')){
    const args={T,model,anchor,physics,scene,L,slot:k,index:k.key==='girl-7'?0:1};
    o.bucket=makeBucketActivities(args);
    try{o.ambientBucket=makeBucketActivities({...args,ambient:true});}
    catch(e){status.ambientSkipped??=[];status.ambientSkipped.push({key:k.key,error:e.message});}
   }
   active.push(o);
   status.loaded.push({key:k.key,age:k.age,family:k.family,role:k.role});
  }catch(e){status.failed.push({key:k.key,error:String(e)});console.warn('Sand play GLB',k.key,e);}
 })).then(()=>{ready=true;setClip(status.working,elapsed);return status;});
 return {root,plan,status,done,setClip,startActivities,stopActivities,getActivities,
  getSoundActors:()=>active.map(({key,anchor:{position:{x,z}}})=>({key,x,z})),
  getVisitorGreetings:()=>active.map(o=>({key:o.key,...o.greeting.state})),
  getAmbientActivities:()=>ambient.inspect(),
  tick(dt){
   if(!ready)return;
   elapsed+=dt;
   if(show&&!show.done){tickActivities(dt);return;}
   const person=getVisitorPosition(), event=ambient.inspect().key;
   if(event==='sand-toss')toss?.restore();
   for(const o of active){
    o.greeting.restore();
    if(event==='bucket:'+o.key)continue;
    o.mix.update(dt);
    if(event!=='sand-toss')o.greeting.update(dt,person);
   }
   if(status.working==='Sand play')ambient.tick(dt);
  }
 };
}
