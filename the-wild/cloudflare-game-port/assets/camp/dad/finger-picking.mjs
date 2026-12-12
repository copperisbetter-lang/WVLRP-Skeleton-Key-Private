import {ROMANCE_CUES} from './spanish-romance-cues.mjs';
export const SPANISH_ROMANCE_SECONDS=150.36;
const smooth=(x)=>{const t=Math.min(1,Math.max(0,x));return t*t*(3-2*t);};
export function fingerPicking(age){
 const digits=[0,0,0,0];let lo=0,hi=ROMANCE_CUES.length;
 while(lo<hi){const i=(lo+hi)>>>1;if(ROMANCE_CUES[i][0]<age-.155)lo=i+1;else hi=i;}
 for(let i=lo;i<ROMANCE_CUES.length;i++){
  const [when,finger,amount]=ROMANCE_CUES[i], dt=age-when;
  if(dt<-.075)break;
  const attack=smooth((dt+.075)/.085)*(1-smooth((dt-.01)/.145));
  digits[finger]=Math.max(digits[finger],amount*attack);
 }
 const bars=[.350,.350,.379,.356,.340,.368,.394,.364];
 const section=Math.floor(age/2.04),f=age/2.04-section;
 const fret=bars[section%bars.length]+(bars[(section+1)%bars.length]-bars[section%bars.length])*smooth((f-.87)/.13);
 return {digits,fret};
}
