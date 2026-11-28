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
// Approved four towel designs, cropped from generated source and downsampled
// to a small palette atlas, with regenerated terry weave at runtime.
const atlasData='data:image/png;base64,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';
const W=1.04,H=2.65,GROUND_LIFT=.018;
export function clothHeight(u,v){
 const e=Math.min(1-Math.abs(u*2-1),1-Math.abs(v*2-1));
 return GROUND_LIFT+.003*Math.sin(u*18+v*11)+.008*Math.exp(-e*18)+.018*Math.pow(Math.abs(u*2-1)*Math.abs(v*2-1),10);
}
function towelAtlas(T,status){
 const c=document.createElement('canvas');c.width=512;c.height=1024;
 const ctx=c.getContext('2d'),tileW=256,tileH=512;
 const fallback=['#26999c','#dd8068','#38679a','#b6a5d7'];
 for(let i=0;i<4;i++){ctx.fillStyle=fallback[i];ctx.fillRect(i%2*tileW,Math.floor(i/2)*tileH,tileW,tileH);}
 const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;
 const im=new Image();
 im.onload=()=>{
  ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
  for(let i=0;i<4;i++){
   const x=i%2,y=Math.floor(i/2);ctx.drawImage(im,x*48,y*48,48,48,x*tileW,y*tileH,tileW,tileH);
  }
  const data=ctx.getImageData(0,0,c.width,c.height);let seed=6173;
  for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++){
   seed=(Math.imul(seed,1664525)+1013904223)>>>0;
   const k=(y*c.width+x)*4,noise=((seed>>>24)/255-.5)*18+Math.sin(x*2.1+y*.3)*2.5+Math.sin(y*2.8)*2.2;
   for(let ch=0;ch<3;ch++)data.data[k+ch]+=noise;
  }
  ctx.putImageData(data,0,0);tex.needsUpdate=true;status.towelTexture='four designs loaded';
 };
 im.onerror=()=>{status.towelTexture='atlas failed';console.error('Towel atlas failed to decode');};
 im.src=atlasData;status.towelTexture='loading';
 return tex;
}
function addTowels(T,root,P,status){
 const tex=towelAtlas(T,status),pos=[],uv=[],idx=[],NX=12,NY=22;
 for(const b of blankets)for(let side=0;side<2;side++){
  const style=(b.group-1)*2+side,cx=b.x+(side===0?-.56:.53),cz=b.z+(side===0?.03:-.13),ox=style%2,oy=Math.floor(style/2);
  const offset=pos.length/3;
  for(let z=0;z<=NY;z++)for(let x=0;x<=NX;x++){
   const u=x/NX,v=z/NY;
   const px=cx+(u-.5)*W+.013*Math.sin(v*20+u)*Math.pow(Math.abs(u*2-1),9);
   const pz=cz+(v-.5)*H+.017*Math.sin(u*17+v)*Math.pow(Math.abs(v*2-1),9);
   pos.push(px,P.ground(px,pz)+clothHeight(u,v),pz);
   uv.push((ox+(2+u*252)/256)/2,1-(oy+(2+v*508)/512)/2);
   if(x<NX&&z<NY){const i=offset+z*(NX+1)+x;idx.push(i,i+NX+1,i+1,i+1,i+NX+1,i+NX+2);}
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
 const o=new T.Mesh(g,new T.MeshStandardMaterial({map:tex,roughness:.99,side:T.DoubleSide}));o.name='Four individual coastal beach towels';root.add(o);
 status.towels=4;status.towelTriangles=idx.length/3;
}
export function addBeachOutingV2({T,scene,layout,physics,loader}){
 const plan=outingPlan(layout,physics);
 const root=new T.Group();root.name='Beach outing · four coastal towels';scene.add(root);
 const status={loaded:[],failed:[],total:5,routeM:Math.round(plan.distance),blankets:blankets.length};
 addTowels(T,root,physics,status);
 const sitters=[];
 const q=new T.Quaternion(),parentQ=new T.Quaternion(),localUp=new T.Vector3(),localRight=new T.Vector3();
 let walker=null,elapsed=0,animAccum=0;
 function tick(dt){
  if(!walker)return;
  elapsed+=dt;const p=plan.at(elapsed);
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
  for(const m of sitters){
   const target=glanceTarget(m.slot,p);
   const damping=1-Math.exp(-dt/(target.amount>.015?.32:.57));
   m.yaw+=(target.yaw-m.yaw)*damping;m.pitch+=(target.pitch-m.pitch)*damping;
   m.head.parent.getWorldQuaternion(parentQ);parentQ.invert();
   localUp.set(0,1,0).applyQuaternion(parentQ);
   localRight.set(Math.cos(m.slot.yaw),0,-Math.sin(m.slot.yaw)).applyQuaternion(parentQ);
   m.head.quaternion.copy(m.rest).premultiply(q.setFromAxisAngle(localRight,-m.pitch)).premultiply(q.setFromAxisAngle(localUp,m.yaw));
  }
 }
 const slots=[...plan.places,{key:'woman-3',name:'Woman 3',walker:true,pose:'Walk'}];
 const done=(async()=>{
  for(const s of slots){
   try{
    const folder="./actors/";
    const name='beach-'+s.key+'.glb';
    const {scene:model,animations}=await loader.loadAsync(new URL(folder+name,import.meta.url).href);
    const anchor=new T.Group();anchor.name=s.name;
    const bounds=new T.Box3().setFromObject(model);
    if(bounds.isEmpty()||!Number.isFinite(bounds.min.y))throw Error('Empty model');
    const mix=new T.AnimationMixer(model),clip=n=>animations.find(a=>a.name.trim().toLowerCase()===n.toLowerCase());
    const a=clip(s.pose);if(!a||a.duration<=0)throw Error(s.pose+' not found');
    anchor.add(model);root.add(anchor);
    if(!s.walker){
     const act=mix.clipAction(a);act.setLoop(T.LoopOnce,1);act.clampWhenFinished=true;act.play();
     act.time=Math.max(0,a.duration-.025);mix.update(0);
     anchor.position.set(s.x,s.y+.018,s.z);anchor.rotation.y=s.yaw;
     const v=.86;
     const ahead=physics.ground(s.x+Math.sin(s.yaw)*v,s.z+Math.cos(s.yaw)*v);
     const behind=physics.ground(s.x-Math.sin(s.yaw)*v,s.z-Math.cos(s.yaw)*v);
     anchor.rotateX(-Math.atan2(ahead-behind,2*v));
     if(s.pose==='Sit supported'){
      const head=model.getObjectByName('head');if(!head?.parent)throw Error('Head bone missing');
      sitters.push({head,rest:head.quaternion.clone(),slot:s,yaw:0,pitch:0});
     }
    }else{
     const idle=clip('Idle');if(!idle)throw Error('Walker Idle missing');
     walker={anchor,mix,walk:mix.clipAction(a),idle:mix.clipAction(idle),walking:null};
     walker.walk.setEffectiveTimeScale(.564);tick(0);
    }
    status.loaded.push({key:s.key,clip:s.pose,group:s.group??null});
   }catch(e){status.failed.push({key:s.key,error:String(e)});console.warn('Blanket scene load',s.key,e);}
  }
  return status;
 })();
 return {plan,status,root,done,tick,getWalkerPosition:()=>walker?.anchor.position??null,
  getGlances:()=>sitters.map(s=>({key:s.slot.key,yaw:s.yaw,pitch:s.pitch})),
  replayPass(){if(!walker)return;elapsed=0;walker.walking=null;animAccum=0;for(const m of sitters){m.yaw=0;m.pitch=0;m.head.quaternion.copy(m.rest);}tick(0);}
 };
}
