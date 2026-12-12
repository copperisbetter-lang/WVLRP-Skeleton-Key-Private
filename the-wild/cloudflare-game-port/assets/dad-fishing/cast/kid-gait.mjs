// Distance-driven cadence; the support target stays put as the hips move over it.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x);};
export function easedDistance(u,edge=.16){
 u=clamp(u);
 const ramp=t=>t**3-.5*t**4; // integral of smoothstep acceleration
 return (u<edge?edge*ramp(u/edge):u>1-edge?1-edge-edge*ramp((1-u)/edge):u-edge/2)/(1-edge);
}
export function gaitProfile(length,seconds,height,style){
 const run=style==='run', carry=style==='carry';
 const speed=length/seconds;
 const frequency=run?1.86:(carry?1.13:1.04);
 const desired=clamp(speed/frequency,height*(run?.61:.39),height*(run?1.10:.65));
 const stride=length/Math.max(1,Math.round(length/desired));
 return {stride,contact:run?.438:.626, lift:height*(run?.132:carry?.047:.059), run,carry};
}
export function travelWeight(s,length,stride){
 return smooth(s/(stride*.72))*smooth((length-s)/(stride*.72));
}
export function stepAt(s,offset,{stride,contact,lift,run}){
 const phase=s/stride+offset, i=Math.floor(phase), u=phase-i;
 const w=clamp((u-contact)/(1-contact));
 const from=(i-offset+contact*.5)*stride;
 // Ease through the planted ends; peak clearance is slightly early on a run.
 const arc=Math.sin(Math.PI*w);
 const heel=run?.09:.17, push=run?.40:.29;
 const pitch=u<contact
   ? -heel*(1-smooth(u/(contact*.22)))+push*smooth((u/contact-.69)/.31)
   : push*(1-smooth(w/.52))-heel*smooth((w-.66)/.34);
 return {distance:from+stride*smooth(w),lift:lift*arc**2*(1+.25*(.5-w)),pitch,u};
}
