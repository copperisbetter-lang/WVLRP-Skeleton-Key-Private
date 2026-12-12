const ease=(a,b,n)=>{const u=Math.min(1,Math.max(0,(n-a)/(b-a)));return u*u*(3-2*u);};
export const GREETING='Evenin’. Pull up a stump.';
export function readingBeat(elapsed){
 const turn=Math.floor(elapsed/12)+1, phase=elapsed%12;
 const look=turn%3===0?ease(3.65,4.68,phase)*(1-ease(7.18,8.12,phase)):0;
 const yaw=.46-.91*ease(4.82,6.70,phase);
 return {turn,phase,look,yaw,flip:ease(8.25,9.28,phase)};
}
export function readingDirector(){
 let prior=null, clock=0, greeting=null, armed=true, away=0;
 return (elapsed,visitor)=>{
  if(prior===null||elapsed<prior||elapsed-prior>.25){clock=elapsed;greeting=null;away=0;armed=true;prior=elapsed;}
  const dt=elapsed-prior;prior=elapsed;
  if(greeting===null)clock+=dt;
  const beat=readingBeat(clock);
  if(!visitor||visitor.dist>4.75){away+=dt;if(away>4.5)armed=true;}else away=0;
  if(greeting===null&&armed&&clock>1.1&&visitor&&visitor.dist<3.65&&visitor.dist>.55&&
     Math.abs(visitor.yaw)<.92+beat.look*.35&&(beat.flip===0||beat.flip===1)){
   greeting={time:elapsed,yaw:visitor.yaw};armed=false;
  }
  if(greeting!==null){
   const age=elapsed-greeting.time;
   if(age>=3.55){greeting=null;}
   else {
    const greet=ease(0,.70,age)*(1-ease(2.75,3.52,age));
    const nod=ease(.71,.98,age)*(1-ease(1.04,1.34,age));
    return {...beat,greet,nod,greetingYaw:greeting.yaw,subtitle:age>.66&&age<3.15?GREETING:''};
   }
  }
  return {...beat,greet:0,nod:0,greetingYaw:0,subtitle:''};
 };
}
