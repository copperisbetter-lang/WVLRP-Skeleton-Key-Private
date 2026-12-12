/** Pure scene-time schedule, independent from the renderer. Times are seconds. */
export const bites={first:[18,36],later:[40,88],reaction:2,reel:3.4,land:1.3,release:1.3,reset:1.35,catchChance:.31};
const unit=n=>Math.min(1,Math.max(0,n));
export const smooth=(a,b,x)=>{const t=unit((x-a)/(b-a));return t*t*(3-2*t);};
export function interval(first,rng=Math.random){
 const [lo,hi]=first?bites.first:bites.later;
 return lo+(hi-lo)*unit(rng());
}
export function createFishingCycle({rng=Math.random,onChange=()=>{}}={}){
 let now=0, edge=interval(true,rng), since=0, compactStreak=0, hook=false, force=false, forcedOutcome=null;
 const state={mode:'waiting',bites:0,catches:0,landed:false,nextIn:edge,t:0,now:0};
 function enter(mode,duration){
  state.mode=mode;since=now;edge=now+duration;onChange(mode,state);
 }
 function trigger(outcome){
  if(state.mode!=='waiting')return false;
  force=true;forcedOutcome=outcome==='catch'?true:outcome==='miss'?false:null;
  edge=Math.min(edge,now+.15);return true;
 }
 function update(dt){
  const end=now+(Number.isFinite(dt)?Math.max(0,Math.min(dt,.1)):0);
  while (end>=edge) {
   now=edge;
   switch(state.mode){
    case 'waiting':{
     const scheduledCatch=compactStreak>=3 || rng()<bites.catchChance;
     hook=force&&forcedOutcome!==null?forcedOutcome:scheduledCatch;
     force=false;forcedOutcome=null;
     compactStreak=hook?0:compactStreak+1;
     state.bites++;state.landed=false;enter('bite',bites.reaction);break;
    }
    case 'bite': if(hook)enter('reel',bites.reel);else enter('reset',bites.reset);break;
    case 'reel': state.catches++;state.landed=true;enter('land',bites.land);break;
    case 'land': enter('release',bites.release);break;
    case 'release': enter('reset',bites.reset);break;
    case 'reset': state.landed=false;enter('waiting',interval(false,rng));break;
   }
  }
  now=end;state.now=now;state.t=now-since;state.nextIn=state.mode==='waiting'?Math.max(0,edge-now):null;
 }
 return {state,trigger,update};
}
