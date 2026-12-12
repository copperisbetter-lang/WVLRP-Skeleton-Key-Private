const clamp=(v,min=0,max=1)=>Math.max(min,Math.min(max,v));
const fade=(v)=>{const a=clamp(v);return a*a*(3-2*a);};
const fall=(d,ref,max)=>1/(1+(d/ref)**2)*(1-fade((d-max*.65)/(max*.35)));
const spot=(x,z,gain,hz)=>({x,z,gain,hz});
export function cabinMix({x,z,altitude=0,doorOpen=false},{pond,camp,hearth,front=3.7,side=3.2}){
 const inside=Math.abs(x)<side&&Math.abs(z)<front&&altitude<5;
 const throughDoor=doorOpen&&Math.abs(x)<1.35&&z>front-1.75&&z<front+2.7;
 const outdoor=inside?(throughDoor?.63:.31):1;
 const elevation=1-.77*fade(Math.max(0,altitude-2)/17);
 const [px,pz,rx,rz]=pond;
 const angle=Math.atan2((z-pz)/rz,(x-px)/rx);
 const waterX=px+.94*rx*Math.cos(angle),waterZ=pz+.94*rz*Math.sin(angle);
 const waterD=Math.hypot(x-waterX,z-waterZ);
 const d1=Math.hypot(x-camp.x,z-camp.z);
 const d2=Math.hypot(x-hearth.x,z-hearth.z);
 const pitBlock=inside?(throughDoor?.52:.12):1;
 const hearthBlock=inside?1:throughDoor?.33:.065;
 return {
  woods:spot(x,z,.15*outdoor*elevation,inside&&!throughDoor?1500:10500),
  birds:spot(x-4,z-9,.102*outdoor*elevation,inside&&!throughDoor?1800:9500),
  insects:spot(x+6,z+5,.043*outdoor*elevation,inside&&!throughDoor?1350:9000),
  pond:spot(waterX,waterZ,.20*fall(waterD,4.2,24)*outdoor*elevation,1600+4600*(1-fade(waterD/16))),
  campfire:spot(camp.x,camp.z,.78*fall(d1,3.1,24)*pitBlock*elevation,inside&&!throughDoor?1050:1750+9650*(1-fade(d1/15))),
  hearth:spot(hearth.x,hearth.z,.83*fall(d2,2.5,19)*hearthBlock*elevation,inside?2000+9000*(1-fade(d2/13)):throughDoor?2750:850),
 };
}
export function installCabinSound({button,layout,debug=false}){
 const key='thewild:cabin-sound';
 const files={woods:'woods',birds:'birds',insects:'insects',pond:'water',campfire:'fire-loop',hearth:'fire-loop'};
 const nodes=new Map(),loads=new Map(),state={active:false,layers:[],error:null};
 let ctx,bus,preparing=false,wanted=true,last=-Infinity;
 try{wanted=localStorage.getItem(key)!=='off';}catch{}
 function sync(){
  state.active=!!(wanted&&ctx?.state==='running'&&nodes.size);
  if(bus)bus.gain.setTargetAtTime(state.active&&!document.hidden?.88:0,ctx.currentTime,.14);
  button.textContent=!wanted?'Sound: off':state.active?'Sound: on':ctx&&ctx.state!=='running'?'Tap for sound':preparing?'Sound: loading…':'Enable sound';
  button.setAttribute('aria-pressed',String(state.active));
  if(debug){button.dataset.layers=String(nodes.size);button.dataset.active=String(state.active);}
 }
 function init(){
  if(ctx)return;
  const AC=globalThis.AudioContext??globalThis.webkitAudioContext;
  if(!AC)throw new Error('Audio unavailable');
  ctx=new AC();bus=ctx.createGain();bus.gain.value=0;bus.connect(ctx.destination);
  ctx.addEventListener('statechange',sync);
 }
 function load(name){
  if(!loads.has(name))loads.set(name,(async()=>{
   const r=await fetch(new URL('./sound/'+name+'.mp3',import.meta.url));
   if(!r.ok)throw new Error(name+' audio unavailable');
   return ctx.decodeAudioData(await r.arrayBuffer());
  })().catch(e=>{loads.delete(name);throw e;}));
  return loads.get(name);
 }
 async function prepare(){
  if(preparing||nodes.size===Object.keys(files).length)return;
  preparing=true;sync();
  const results=await Promise.allSettled(Object.entries(files).map(async([id,name],i)=>{
   if(nodes.has(id))return;
   const b=await load(name);
   const source=ctx.createBufferSource(),level=ctx.createGain(),tone=ctx.createBiquadFilter(),pan=ctx.createStereoPanner?.();
   source.buffer=b;source.loop=true;level.gain.value=0;tone.type='lowpass';tone.frequency.value=5000;tone.Q.value=.1;
   source.connect(tone);tone.connect(level);
   if(pan){level.connect(pan);pan.connect(bus);}else level.connect(bus);
   source.start(0,(i*.381966%1)*b.duration);
   nodes.set(id,{level,tone,pan});state.layers.push(id);
  }));
  state.error=results.find(r=>r.status==='rejected')?.reason?.message??null;
  preparing=false;sync();
 }
 function enable(){
  if(!wanted)return;
  try{init();if(ctx.state!=='running')ctx.resume().then(sync,sync);prepare();sync();}
  catch(e){state.error=e.message;sync();}
 }
 button.addEventListener('click',()=>{
  wanted=!state.active;
  try{localStorage.setItem(key,wanted?'on':'off');}catch{}
  if(wanted)enable();else sync();
 });
 const unlock=e=>{
  if(wanted&&!state.active&&e.isTrusted&&!(e.target===button||e.target?.closest?.('#cabin-sound'))&&e.key!=='Escape'&&!e.repeat)enable();
 };
 for(const type of ['pointerup','touchend','click','keydown'])document.addEventListener(type,unlock,{capture:true,passive:true});
 document.addEventListener('visibilitychange',sync);
 addEventListener('pageshow',sync);
 function step(listener){
  if(!state.active||document.hidden||ctx.currentTime-last<.10)return;
  last=ctx.currentTime;
  const mix=cabinMix(listener,layout),{x,z,rightX=1,rightZ=0}=listener;
  for(const [id,node] of nodes){
   const a=mix[id],dx=a.x-x,dz=a.z-z;
   node.level.gain.setTargetAtTime(a.gain,last,.25);
   node.tone.frequency.setTargetAtTime(a.hz,last,.23);
   if(node.pan)node.pan.pan.setTargetAtTime(clamp((dx*rightX+dz*rightZ)/Math.max(3,Math.hypot(dx,dz)),-.76,.76),last,.22);
   if(debug)button.dataset[id]=a.gain.toFixed(3);
  }
 }
 if(wanted)enable();else sync();
 return {step,state};
}
