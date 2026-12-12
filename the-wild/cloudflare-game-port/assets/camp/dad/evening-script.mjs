import {SPANISH_ROMANCE_SECONDS} from './finger-picking.mjs';
// Each reading block contains exactly N complete page turns.
export const PAGE_SECONDS=4.8;
export function eveningScript(){
 const all=[],chapters={};let t=0,page=0,pot=3,cup=0;
 function add(kind,d,options={}){
  const entry={kind,start:t,end:t+=d,d,page,pot,cup,...options};all.push(entry);return entry;
 }
 const read=n=>{add('read',n*PAGE_SECONDS,{count:n});page+=n;};
 const sip=(used)=>{const next=Math.max(0,Math.round((cup-used)*100)/100);add('sip',3.3,{cupAfter:next});cup=next;};
 const pour=()=>{add('to-pot',3.85);add('pour',4.4,{potAfter:pot-1});pot--;cup=1;};
 add('back-to-seat',4.15);read(5);
 chapters.coffee=t;
 for(const spacing of [[7,6,8],[6,8,7]]){
  pour();add('back-with-cup',4.4);chapters.sip??=t;sip(.28);
  for(const [i,n] of spacing.entries()){read(n);sip([.24,.24,.24][i]);}
 }
 chapters.dinner=t;
 pour();add('cup-aside',3.85);
 add('to-tent-dinner',8.1);add('fetch-skillet',3.4);chapters.walk=t;add('carry-skillet',8.1);
 const cook=add('cook',18.2);add('carry-dinner',4.0);
 const dinner=add('eat',22,{cupAfter:0});cup=0;
 chapters.cleanup=t;add('to-wash',4.0);chapters.wash=t;add('wash',10.8);
 add('to-tent-dishes',8.1);add('stow-dishes',4.0);
 add('carry-guitar',8.4);add('sit-guitar',2.05);
 chapters.guitar=t;add('guitar',SPANISH_ROMANCE_SECONDS);add('night',1);
 const darkStart=chapters.coffee+5;
 function sky(time){
  const ease=(x,y,n)=>{const q=Math.max(0,Math.min(1,(n-x)/(y-x)));return q*q*(3-2*q);};
  return .42*ease(darkStart,chapters.dinner,time)+.25*ease(chapters.dinner,cook.end,time)+.33*ease(cook.end,dinner.end,time);
 }
 function sample(time){
  const at=Math.max(0,Math.min(time,t-.001));
  const e=all.find(x=>at<x.end)??all.at(-1);
  return {...e,age:at-e.start,night:sky(at)};
 }
 return {all,chapters,duration:t,sample};
}
