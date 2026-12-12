// Positional camp ambience. The character timeline supplies the real prop heat cues.
const clamp=(v,min=0,max=1)=>Math.max(min,Math.min(max,v));
const ease=(lo,hi,v)=>{const t=clamp((v-lo)/(hi-lo));return t*t*(3-2*t);};
const gainAt=(d,ref,max,reach)=>max/(1+(d/ref)**2)*(1-ease(reach*.60,reach,d));
export function cookingCues({coffeeAge=-1,skilletAge=-1}={}){
 // Brew age starts when Dad starts adding water. Allow the bottom of the
 // pot to heat first. More bubbles come in as the steam appears (~8.2 s).
 const simmer=coffeeAge<0?0:.31*ease(3.15,5.7,coffeeAge)+.69*ease(6.2,9.2,coffeeAge);
 // The skillet settles at 2.18 s; food starts touching it at ~2 s.
 const sizzle=skilletAge<0?0:(.76+.24*ease(5.40,6.05,skilletAge))*
  ease(1.95,2.38,skilletAge)*(1-.34*(ease(6.94,7.19,skilletAge)-ease(7.29,7.65,skilletAge)))*(1-ease(17.8,18.2,skilletAge));
 return {simmer,sizzle};
}
export function campAudioMix({fireDistance,potDistance,night=0,music=false,...time}){
 const {simmer,sizzle}=cookingCues(time), n=clamp(night), bed=music ? .47 : 1;
 return {
  woods:.13*(1-.24*n)*bed,
  birds:.16*(1-.91*n)*bed,
  insects:(.034+.13*n)*bed,
  'fire-crackle':gainAt(fireDistance,2.65,.93,17)*bed,
  'coffee-simmer':simmer*gainAt(potDistance,2.10,.79,10)*bed,
  'skillet-sizzle':sizzle*gainAt(potDistance,2.55,.84,11)*bed,
 };
}
const names=['woods','birds','insects','fire-crackle','coffee-simmer','skillet-sizzle'];
const key='thewild:camp-ambience';
export function createCampAudio({button,fire,pot}){
 let enabled=true;
 try{enabled=localStorage.getItem(key)!=='off';}catch{}
 let ctx,master,pending=false,last=-Infinity,failures=0;
 const nodes=new Map();
 function paint(){
  const running=enabled&&ctx?.state==='running';
  button.textContent=!enabled?'Camp sounds off':running?'Camp sounds on':'Tap for camp sounds';
  button.setAttribute('aria-pressed',String(!!running));
  button.dataset.audioState=!enabled?'off':pending?'loading':running?'on':'waiting';
  button.dataset.audioLayers=String(nodes.size);
  if(failures)button.dataset.audioMissing=String(failures);
 }
 function bus(){
  if(!ctx)return;
  master.gain.setTargetAtTime(enabled&&!document.hidden ? .86 : 0,ctx.currentTime,.10);
  paint();
 }
 function load(){
  if(pending||nodes.size+failures===names.length)return;
  pending=true;paint();
  Promise.allSettled(names.map(async name=>{
   const response=await fetch(new URL('./camp-audio/'+name+'.mp3',import.meta.url));
   if(!response.ok)throw new Error('Unavailable camp sound: '+name);
   const buffer=await ctx.decodeAudioData(await response.arrayBuffer());
   const source=ctx.createBufferSource(), gain=ctx.createGain();
   source.buffer=buffer;source.loop=true;gain.gain.value=0;
   if(name==='fire-crackle'){
    const filter=ctx.createBiquadFilter();filter.type='lowpass';filter.Q.value=.15;filter.frequency.value=5600;
    const pan=typeof ctx.createStereoPanner==='function'?ctx.createStereoPanner():null;
    source.connect(filter);filter.connect(gain);
    if(pan){gain.connect(pan);pan.connect(master);}else gain.connect(master);
    nodes.set(name,{gain,filter,pan});
   }else{source.connect(gain);gain.connect(master);nodes.set(name,{gain});}
   source.start(0,Math.random()*buffer.duration);
  })).then(results=>{failures=results.filter(x=>x.status==='rejected').length;})
    .finally(()=>{pending=false;paint();});
 }
 function arm(){
  if(!enabled)return;
  try{
   if(!ctx){
    const Audio=globalThis.AudioContext??globalThis.webkitAudioContext;
    if(!Audio)return;
    ctx=new Audio();master=ctx.createGain();master.gain.value=0;
    master.connect(ctx.destination);ctx.addEventListener('statechange',bus);
   }
   if(ctx.state!=='running')void ctx.resume().then(bus).catch(paint);
   load();bus();
  }catch{paint();}
 }
 const unlock=e=>{if(e.isTrusted&&!e.target?.closest?.('#campAmbience')&&ctx?.state!=='running')arm();};
 document.addEventListener('pointerup',unlock,{capture:true,passive:true});
 document.addEventListener('touchend',unlock,{capture:true,passive:true});
 document.addEventListener('click',unlock,{capture:true,passive:true});
 document.addEventListener('keydown',unlock,{capture:true});
 document.addEventListener('visibilitychange',bus);
 button.addEventListener('click',()=>{
  if(enabled&&ctx?.state!=='running'){arm();return;}
  enabled=!enabled;
  try{localStorage.setItem(key,enabled?'on':'off');}catch{}
  if(enabled)arm();else bus();
  paint();
 });
 function step(camera,state={}){
  if(!enabled||!ctx||ctx.state!=='running'||document.hidden||ctx.currentTime-last<.105)return;
  const when=ctx.currentTime;last=when;
  const {x,z}=camera.position;
  const fireDistance=Math.hypot(fire.x-x,fire.z-z),potDistance=Math.hypot(pot.x-x,pot.z-z);
  const mix=campAudioMix({fireDistance,potDistance,...state});
  for(const [name,node] of nodes){
   node.gain.gain.setTargetAtTime(mix[name],when,name.startsWith('coffee')||name.startsWith('skillet') ? .15 : .21);
   if(node.filter)node.filter.frequency.setTargetAtTime(1150+6400*(1-ease(1.3,12,fireDistance)),when,.20);
   if(node.pan){
    const e=camera.matrixWorld?.elements, dx=fire.x-x,dz=fire.z-z;
    const p=e?clamp((e[0]*dx+e[2]*dz)/Math.max(2,fireDistance),-.68,.68):0;
    node.pan.pan.setTargetAtTime(p,when,.20);
   }
  }
  if(debug){
   button.dataset.fireGain=mix['fire-crackle'].toFixed(3);
   button.dataset.simmerGain=mix['coffee-simmer'].toFixed(3);
   button.dataset.sizzleGain=mix['skillet-sizzle'].toFixed(3);
  }
 }
 const debug=new URLSearchParams(globalThis.location?.search??'').has('audioDebug');
 paint();arm();
 return {step};
}
