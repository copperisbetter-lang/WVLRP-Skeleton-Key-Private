const clamp=(v,min=0,max=1)=>Math.max(min,Math.min(max,v));
const fall=(d,r)=>Math.pow(clamp(1-d/r),1.46);
const smooth=(v)=>{const t=clamp(v);return t*t*(3-2*t);};
const distanceGain=(d,ref)=>1/(1+(d/ref)**2);
const beds=['water','woods','birds','insects','kids'];
const fish=['fish1','fish2'];
const beachKids={x:0,z:86.62};
const kidKeys=['girl-5','boy-6','girl-7','boy-9'];
const closeFiles=Array.from({length:8},(_,i)=>'kids-close-'+i);
export function nearestKidVoice(x,z,actors=[]){
 return actors.flatMap(actor=>{
  const i=kidKeys.indexOf(actor.key);
  if(i<0||!Number.isFinite(actor.x)||!Number.isFinite(actor.z))return [];
  return [{...actor,i,d:Math.hypot(x-actor.x,z-actor.z)}];
 }).sort((a,b)=>a.d-b.d);
}
export function closeKidVoice(d){
 return {gain:.99*distanceGain(d,3.5)*(1-smooth((d-7)/5)),
  hz:3500+8000*(1-smooth(d/10))};
}
export function closestShore(points,x,z){
 let best=Infinity,px=0,pz=0;
 for(let i=0;i<points.length;i++){
  const a=points[i],b=points[(i+1)%points.length],dx=b[0]-a[0],dz=b[1]-a[1];
  const t=clamp(((x-a[0])*dx+(z-a[1])*dz)/Math.max(dx*dx+dz*dz,1e-8));
  const u=a[0]+t*dx,v=a[1]+t*dz,h=(x-u)**2+(z-v)**2;
  if(h<best){best=h;px=u;pz=v;}
 }
 return {x:px,z:pz,d:Math.sqrt(best)};
}
export function lakeGains({shore,children,height=0,underwater=false,speaking=false,time=0}){
 const duck=speaking?.47:1;
 if(underwater)return {water:.26*duck,woods:.017*duck,birds:.005*duck,insects:.004*duck,kids:.009*duck};
 const h=fall(Math.max(0,height-2),24),shift=.84+.16*Math.sin(time*.13+.7),bug=.75+.25*Math.sin(time*.095+2);
 return {
  water:(.014+.34*distanceGain(shore,5.5))*h*duck,
  woods:.105*h*duck,
  birds:(.075+.16*(1-fall(shore,42)))*h*duck*shift,
  insects:(.032+.14*(1-fall(shore,30)))*h*duck*bug,
  kids:.24*distanceGain(children,7.5)*(1-smooth((children-23)/17))*h*duck,
 };
}
export function lakeDistanceTone({shore,children,underwater=false}){
 // Distant sounds lose their bright detail as well as their volume.
 return underwater?{water:8000,kids:8000}:{
  water:1150+4850*(1-smooth(shore/22)),
  kids:1650+9850*(1-smooth(children/28)),
 };
}
export function pickFishWater(s,physics,random=Math.random){
 const n=Math.hypot(s.x,s.z);
 if(n<1)return null;
 const ux=s.x/n,uz=s.z/n;
 for(let i=0;i<10;i++){
  const inward=4.5+random()*11,lateral=(random()-.5)*21;
  const x=s.x-ux*inward-uz*lateral,z=s.z-uz*inward+ux*lateral;
  if(physics.ground(x,z)<-.62)return {x,z};
 }
 return null;
}
export function addLakeSoundscape({button,layout,physics,credits,random=Math.random}){
 const files=new Map(),nodes=new Map();
 const status={state:'off',beds:[],splashes:0,closeVoices:0,lastVoice:null,error:null,mix:null};
 const debugAudio=new URL(globalThis.location?.href??import.meta.url).searchParams.has('audioDebug');
 let currentKid=null,nextKid=Infinity,nearKids=false,lastKid='',voiceTurn=0;
 const key='thewild:stacey-lake-sound';
 let wanted=true;
 try{wanted=localStorage.getItem(key)!=='off';}catch{}
 let ctx,bus,low,enabled=false,inFlight=false,ready=false,nextFish=Infinity,last=.0,lastVariant=-1;
 const asset=name=>new URL('./lake-audio/'+name+'.mp3',import.meta.url);
 function show(){
  button.textContent=!wanted?'Turn on lake sound':status.state==='waiting'?'Tap for lake sound':enabled?'Lake sound: On':inFlight?'Lake sound: loading…':'Turn on lake sound';
  button.setAttribute('aria-pressed',String(enabled));
  button.setAttribute('aria-busy',String(inFlight));
  button.dataset.layers=String(status.beds.length);button.dataset.state=status.state;
 }
 function ramp(param,n,time=.30){param.setTargetAtTime(n,ctx.currentTime,time);}
 function init(){
  if(ctx)return;
  const AC=globalThis.AudioContext??globalThis.webkitAudioContext;
  if(!AC)throw Error('Audio playback is not supported in this browser');
  ctx=new AC();bus=ctx.createGain();bus.gain.value=0;
  low=ctx.createBiquadFilter();low.type='lowpass';low.frequency.value=16000;low.Q.value=.1;
  bus.connect(low);low.connect(ctx.destination);
  ctx.addEventListener('statechange',sync);
 }
 async function decode(n){
  if(files.has(n))return files.get(n);
  const res=await fetch(asset(n));
  if(!res.ok)throw Error('Sound file unavailable: '+n);
  const buf=await ctx.decodeAudioData(await res.arrayBuffer());
  files.set(n,buf);return buf;
 }
 function voice(n,b){
  const g=ctx.createGain(),pan=ctx.createStereoPanner?.();
  g.gain.value=0;if(pan){g.connect(pan);pan.connect(bus);}else g.connect(bus);
  const src=ctx.createBufferSource();src.buffer=b;src.loop=true;
  let tone;
  if(n==='water'||n==='kids'){
   tone=ctx.createBiquadFilter();tone.type='lowpass';tone.frequency.value=5000;tone.Q.value=.12;
   src.connect(tone);tone.connect(g);
  }else src.connect(g);
  src.start(0,random()*b.duration);
  nodes.set(n,{g,pan,src,tone});status.beds.push(n);
 }
 function preference(on){
  wanted=on;
  try{localStorage.setItem(key,on?'on':'off');}catch{}
 }
 function sync(){
  const active=wanted&&ready&&ctx?.state==='running';
  if(active&&!enabled){
   nextFish=ctx.currentTime+12+random()*10;nearKids=false;
   ramp(bus.gain,document.hidden?0:.93,.24);
  }else if(!active&&enabled&&ctx){ramp(bus.gain,0,.09);nextFish=Infinity;}
  enabled=!!active;
  status.state=!wanted?'off':enabled?'on':ctx&&ctx.state!=='running'?'waiting':inFlight?'loading':'off';
  show();
 }
 function prepare(){
  if(inFlight||ready)return;
  inFlight=true;status.error=null;sync();
  Promise.allSettled(beds.map(async n=>{
   const b=await decode(n);
   if(!nodes.has(n))voice(n,b);
  })).then(outcomes=>{
   const failed=outcomes.filter(x=>x.status==='rejected').length;
   ready=failed<beds.length;
   if(failed)status.error=failed===beds.length?'Lake recordings did not load':failed+' recording layers unavailable';
   if(ready)[...fish,...closeFiles].forEach(n=>decode(n).catch(e=>{status.error??=e.message;}));
  }).finally(()=>{inFlight=false;sync();});
 }
 function turnOn(){
  if(!wanted)return;
  try{
   init();
   // Do not await resume: Chrome can leave entry-time resume pending until
   // the next real tap. The gesture handler calls it again synchronously.
   if(ctx.state!=='running')ctx.resume().then(sync).catch(sync);
   prepare();sync();
  }catch(error){status.error=error.message;status.state='off';show();}
 }
 function off(){preference(false);sync();}
 button.addEventListener('click',()=>{
  if(enabled){off();return;}
  preference(true);turnOn();
 });
 const unlock=e=>{
  if(!wanted||enabled||!e.isTrusted||e.target?.closest?.('#lakeSound'))return;
  if(e.type==='keydown'&&(e.repeat||e.altKey||e.ctrlKey||e.metaKey))return;
  if(e.type==='keydown'&&e.key==='Escape')return;
  turnOn();
 };
 // Pointer-up works for touch devices; keydown covers keyboard navigation.
 document.addEventListener('pointerup',unlock,{capture:true,passive:true});
 document.addEventListener('touchend',unlock,{capture:true,passive:true});
 document.addEventListener('click',unlock,{capture:true,passive:true});
 document.addEventListener('keydown',unlock,{capture:true});
 document.addEventListener('visibilitychange',()=>{
  if(!ctx||!enabled)return;
  if(document.hidden){ramp(bus.gain,0,.08);}
  else{last=0;nextFish=ctx.currentTime+10+random()*12;ramp(bus.gain,.93,.22);}
 });
 function panFor(x,z,cam){
  const dx=x-cam.position.x,dz=z-cam.position.z;
  const e=cam.matrixWorld?.elements;
  return e?clamp((dx*e[0]+dz*e[2])/Math.max(3,Math.hypot(dx,dz)),-.83,.83):0;
 }
 function jump(pos,cam,speaking){
  const avail=fish.filter(n=>files.has(n));if(!avail.length||!pos)return;
  let idx=avail.length===1?0:Math.floor(random()*avail.length);
  if(idx===lastVariant&&avail.length>1&&random()>.14)idx=(idx+1)%avail.length;
  lastVariant=idx;
  const src=ctx.createBufferSource();src.buffer=files.get(avail[idx]);src.playbackRate.value=.91+random()*.18;
  const g=ctx.createGain(),pan=ctx.createStereoPanner?.();
  const d=Math.hypot(pos.x-cam.position.x,pos.z-cam.position.z);
  g.gain.value=(.27+.12*random())*fall(d,50)*(speaking?.38:1);
  if(pan){pan.pan.value=panFor(pos.x,pos.z,cam);g.connect(pan);pan.connect(bus);}else g.connect(bus);
  src.connect(g);src.onended=()=>{src.disconnect();g.disconnect();pan?.disconnect();};
  src.start();status.splashes++;button.dataset.splashes=String(status.splashes);
 }
 function startKid(actor,camera){
  const take=actor.i+((voiceTurn>>2)%2)*4;
  const file=files.get(closeFiles[take])??files.get(closeFiles[(take+4)%8]);
  if(!file)return false;
  const src=ctx.createBufferSource(),g=ctx.createGain(),tone=ctx.createBiquadFilter(),pan=ctx.createStereoPanner?.();
  src.buffer=file;tone.type='lowpass';tone.Q.value=.12;
  const here=closeKidVoice(actor.d);
  g.gain.value=here.gain;tone.frequency.value=here.hz;
  src.connect(tone);tone.connect(g);
  if(pan){pan.pan.value=panFor(actor.x,actor.z,camera)*.56;g.connect(pan);pan.connect(bus);}else g.connect(bus);
  const line={src,g,tone,pan,key:actor.key};
  currentKid=line;
  src.onended=()=>{src.disconnect();tone.disconnect();g.disconnect();pan?.disconnect();if(currentKid===line)currentKid=null;};
  src.start();
  lastKid=actor.key;voiceTurn++;status.closeVoices++;status.lastVoice=actor.key;
  nextKid=ctx.currentTime+file.duration+1.9+random()*2.0;
  return true;
 }
 function step(camera,{speaking=false,underwater=false,kids=true,kidActors=[]}={}){
  if(!enabled||!ctx||document.hidden||ctx.state!=='running'||ctx.currentTime-last<.12)return;
  last=ctx.currentTime;
  const {x,y,z}=camera.position,loc=closestShore(layout.shore,x,z),ground=physics.ground(x,z);
  const high=y-(ground??0);
  const children=Math.hypot(x-beachKids.x,z-beachKids.z);
  const gain=lakeGains({shore:loc.d,children,height:high,underwater,speaking,time:last});
  const tone=lakeDistanceTone({shore:loc.d,children,underwater});
  const actors=kids?nearestKidVoice(x,z,kidActors):[];
  const nearest=actors[0];
  const audible=nearest&&nearest.d<9&&!underwater&&high<5;
  if(audible&&!nearKids)nextKid=last+.18;
  nearKids=!!audible;
  if(currentKid){
   const actor=actors.find(k=>k.key===currentKid.key);
   const spot=closeKidVoice(actor?.d??99);
   ramp(currentKid.g.gain,underwater||high>=5?0:spot.gain*(speaking?.07:1),.12);
   ramp(currentKid.tone.frequency,spot.hz,.18);
   if(actor&&currentKid.pan)ramp(currentKid.pan.pan,panFor(actor.x,actor.z,camera)*.56,.18);
  }else if(nearKids&&!speaking&&last>=nextKid){
   const alternate=actors.find(k=>k.key!==lastKid&&k.d<Math.min(7.5,nearest.d+2.5));
   if(!startKid(alternate??nearest,camera))nextKid=last+.32;
  }
  if(!kids)gain.kids=0;
  if(audible){
   const foreground=1-smooth(nearest.d/8);
   gain.kids*=1-.63*foreground;
   gain.water*=1-.40*foreground;
  }
  if(debugAudio){
   button.dataset.nearestKid=nearest?nearest.d.toFixed(2):'none';
   button.dataset.closeVoices=String(status.closeVoices);
   button.dataset.lastVoice=status.lastVoice??'none';
   button.dataset.voiceGain=String(nearest?closeKidVoice(nearest.d).gain.toFixed(3):0);
   button.dataset.waterGain=gain.water.toFixed(3);
  }
  status.mix={shore:loc.d,children,water:gain.water,kids:gain.kids,waterHz:tone.water,kidsHz:tone.kids};
  const rad=Math.max(1,Math.hypot(loc.x,loc.z)),wx=loc.x/rad,wz=loc.z/rad;
  const targets={water:loc,kids:beachKids,woods:{x:loc.x+21*wx,z:loc.z+21*wz},birds:{x:loc.x+22*wx+6*wz,z:loc.z+22*wz-6*wx},insects:{x:loc.x+15*wx,z:loc.z+15*wz}};
  for(const [n,v] of nodes){
   ramp(v.g.gain,gain[n],.25);
   if(v.tone)ramp(v.tone.frequency,tone[n],.28);
   if(v.pan)ramp(v.pan.pan,panFor(targets[n].x,targets[n].z,camera)*(n==='woods'?.25:n==='water'?.55:.88),.33);
  }
  ramp(low.frequency,underwater?660:16000,.24);
  if(last>=nextFish){
   if(!underwater&&!speaking&&loc.d<31&&high<8){
    jump(pickFishWater(loc,physics,random),camera,false);
    nextFish=last+24+random()*39;
   }else nextFish=last+5+random()*8;
  }
 }
 credits.href=new URL('./lake-audio/credits.html',import.meta.url).href;
 if(wanted)turnOn();else sync();
 return {step,status,off};
}
