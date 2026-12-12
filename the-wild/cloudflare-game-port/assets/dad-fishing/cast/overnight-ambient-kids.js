// One short outing at a time. Preserve the director-triggered full sand sequence.
export function createAmbientKids(events,{rng=Math.random,first=7,rest=11}={}) {
 let age=0, next=first, live=null, last=null, started=0, completed=0;
 const seen=new Set();
 function clear(){
  if(live){live.event.stop?.();live=null;}
 }
 return {
  tick(dt){
   if(!Number.isFinite(dt)||dt<=0)return;
   dt=Math.min(dt,.1);age+=dt;
   if(live){
    live.time+=dt;
    try {
     live.event.update(dt,Math.min(live.time,live.event.duration));
     if(live.time>=live.event.duration){
      clear();completed++;next=age+rest+rng()*14;
     }
    }catch(e){
     const key=live?.event.key; clear();next=age+rest+14;
     console.warn('Ambient beach activity failed:',key,e);
    }
    return;
   }
   if(age<next)return;
   const ready=events.filter(e=>e.ready());
   let options=ready.filter(e=>!seen.has(e.key));
   if(!options.length){seen.clear();options=ready.filter(e=>e.key!==last);}
   if(!options.length)options=ready;
   if(!options.length){next=age+3;return;}
   const event=options[Math.floor(rng()*options.length)]??options.at(-1);
   live={event,time:0};
   try {event.start?.();last=event.key;seen.add(last);started++;}
   catch(e){clear();next=age+rest+14;console.warn('Ambient beach activity could not start:',event.key,e);}
  },
  reset(){clear();next=age+first;},
  inspect(){return {key:live?.event.key??null,time:live?.time??0,started,completed};}
 };
}
