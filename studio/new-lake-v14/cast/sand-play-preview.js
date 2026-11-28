import {applyPackedSand} from '../real-sand-preview.js?v=2';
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
export function addSandPlay({T,scene,physics,outing,loader,naturalSand=true}) {
 const plan=sandPlayPlan(physics,outing), root=new T.Group();root.name='Four children playing with sand';scene.add(root);
 const palette={sand:0xb89260,amber:0xf1ad37,blue:0x37abcb};
 const mats=Object.fromEntries(Object.entries(palette).map(([k,c])=>[k,new T.MeshStandardMaterial({color:c,roughness:k==='sand'?1:.73})]));
 if(naturalSand)applyPackedSand(T,mats.sand);
 const configs=castleLayout(),center=plan.center;
 // Combine the small static prop meshes into one geometry per material.
 for(const shade of Object.keys(palette)){
  const pos=[],nor=[],idx=[];
  for(const o of configs.filter(x=>x.shade===shade)){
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
  const props=new T.Mesh(g,mats[shade]);props.name='Sand play props · '+shade;root.add(props);
 }
 const status={loaded:[],failed:[],total:kids.length,working:'Sand play'};
 const active=[], Y=new T.Vector3(0,1,0);
 let elapsed=0, ready=false;
 function setClip(name='Sand play',start=0){
  if(!['Sand play','Laugh','Giggle'].includes(name))return false;
  status.working=name;elapsed=start;
  for(const o of active){
   o.mix.stopAllAction();o.action=o.mix.clipAction(o.clips.get(name));
   o.action.reset().play();o.action.time=start;
   o.mix.update(0);
  }
  return true;
 }
 const done=Promise.all(plan.slots.map(async k=>{
  try {
   const {scene:model,animations}=await loader.loadAsync(new URL('./sand-swimwear-assets/kid-'+k.key+'.glb',import.meta.url).href);
   const clips=new Map(animations.map(a=>[a.name,a]));
   for(const n of ['Sand play','Laugh','Giggle'])if(!(clips.get(n)?.duration>0))throw new Error('Missing '+n);
   const anchor=new T.Group();anchor.name=k.key;anchor.position.set(k.x,k.y+.005,k.z);
   const slope=new T.Quaternion().setFromUnitVectors(Y,new T.Vector3(-k.dx,1,-k.dz).normalize());
   anchor.quaternion.copy(slope.multiply(new T.Quaternion().setFromAxisAngle(Y,k.yaw)));
   anchor.add(model);root.add(anchor);
   active.push({mix:new T.AnimationMixer(model),clips,anchor});
   status.loaded.push({key:k.key,age:k.age,family:k.family,role:k.role});
  }catch(e){status.failed.push({key:k.key,error:String(e)});console.warn('Sand play GLB',k.key,e);}
 })).then(()=>{ready=true;setClip(status.working,elapsed);return status;});
 return {root,plan,status,done,setClip,tick(dt){if(!ready)return;elapsed+=dt;for(const o of active)o.mix.update(dt);}};
}
