// Matched foreground stone in Doug’s second screenshot (scatter index 13).
export const FIRE={x:.6175645818,z:6.877555934};
// First four bends are in camp. Index 4 is the first pair of real trunks.
export const TRAIL=[[2.15,6.21],[3.49,6.39],[4.64,6.82],[5.51,7.44],[6.10,8.20],[6.78,9.12],[7.70,9.92],[8.51,10.85],[8.69,11.98],[8.45,12.88]];
export const WOODS_ENTRY=4, WOODS_WALK_METERS=4.572;
export const LAKE_EXIT='/dad-fishing/overnight.html?spawn=dad-trail&rev=forest1';
const lengths=[0];
for(let i=1;i<TRAIL.length;i++)lengths.push(lengths[i-1]+Math.hypot(TRAIL[i][0]-TRAIL[i-1][0],TRAIL[i][1]-TRAIL[i-1][1]));
export const WOODS_START=lengths[WOODS_ENTRY];
export function trailProjection(x,z){
 let distance=Infinity,progress=0;
 for(let i=1;i<TRAIL.length;i++){
  const [a,b]=TRAIL[i-1],[c,e]=TRAIL[i],dx=c-a,dz=e-b;
  const t=Math.min(1,Math.max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)));
  const d=Math.hypot(x-a-dx*t,z-b-dz*t);
  if(d<distance){distance=d;progress=lengths[i-1]+t*(lengths[i]-lengths[i-1]);}
 }
 return {distance,progress};
}
export const trailDistance=(x,z)=>trailProjection(x,z).distance;
export function pointOnTrail(progress,lateral=0){
 let i=lengths.findIndex((n,k)=>k>0&&n>=progress);if(i<1)i=TRAIL.length-1;
 const [a,b]=TRAIL[i-1],[c,d]=TRAIL[i],span=lengths[i]-lengths[i-1],t=Math.max(0,Math.min(1,(progress-lengths[i-1])/span));
 return {x:a+(c-a)*t-(d-b)/span*lateral,z:b+(d-b)*t+(c-a)/span*lateral,yaw:Math.atan2(c-a,d-b)};
}
export const TREES=[
 [-.15,-1.34,.21,5.0],[.12,1.42,.29,6.1],[1.16,-2.15,.30,6.63],
 [1.58,1.32,.16,4.97],[2.63,-1.48,.25,6.25],[2.9,2.42,.31,6.95],
 [3.72,1.11,.23,5.65],[4.30,-1.34,.29,6.41],[4.55,2.22,.18,4.9],
 [5.62,-.78,.19,5.65],[5.5,1.10,.24,6.39],[5.65,-2.15,.27,5.87],
].map(([s,o,r,h])=>({...pointOnTrail(WOODS_START+s,o),r,h}));
export const LAKE_PREFETCH_METERS=.45;
export function shouldPrefetchLake(x,z){
 const p=trailProjection(x,z);
 return p.distance<1.08&&p.progress>=WOODS_START+LAKE_PREFETCH_METERS&&p.progress<=WOODS_START+WOODS_WALK_METERS+.12;
}
export function crossedLakeGate(oldX,oldZ,x,z){
 const a=trailProjection(oldX,oldZ),b=trailProjection(x,z),gate=WOODS_START+WOODS_WALK_METERS;
 return b.distance<.88 && a.progress<gate && b.progress>=gate;
}
// A single low branch at the edge of the campsite, separate from the trail trees.
export const HAT_TREE={x:-1.91,z:2.34,r:.125,tip:{x:-2.46,z:2.79,y:1.55}};
export const TENT={x:-4.9,z:1.35,yaw:.38};
export const VIEWS={
 overlook:{x:.85,z:2.4,yaw:.02,pitch:-.045},
 camp:{x:3.15,z:7.30,yaw:1.42,pitch:-.33},
 trail:{x:2.4,z:6.26,yaw:-1.82,pitch:-.18}
};
export const chairs=[{x:.39,z:5.48,r:.32},{x:-.68,z:7.59,r:.30}];
export function ground(x,z){
 const a=.024*Math.sin(x*.85)+.023*Math.cos(z*.93)+.020*Math.sin(z+x*.46);
 const lip=Math.max(0,-z-4.5);return a-.075*lip-.09*lip*lip-.19*Math.min(1,Math.max(0,(z-7.)/5.));
}
export function tentLocal(x,z){
 const dx=x-TENT.x,dz=z-TENT.z,c=Math.cos(TENT.yaw),s=Math.sin(TENT.yaw);
 return {u:c*dx-s*dz,v:s*dx+c*dz};
}
export function walkable(x,z){
 if(!Number.isFinite(x)||!Number.isFinite(z)||z<-5.88)return false;
 if(Math.hypot(x,z)>12.3&&(z<7.2||trailDistance(x,z)>1.68||Math.hypot(x,z)>15.45))return false;
 if(Math.hypot(x-HAT_TREE.x,z-HAT_TREE.z)<HAT_TREE.r+.16)return false;
 if(z>6.8&&TREES.some(t=>Math.hypot(x-t.x,z-t.z)<t.r+.16))return false;
 if(Math.hypot(x-FIRE.x,z-FIRE.z)<.90||chairs.some(a=>Math.hypot(x-a.x,z-a.z)<a.r+.22))return false;
 const {u,v}=tentLocal(x,z);
 if(Math.abs(u)<1.9&&Math.abs(v+1.5)<.16)return false;
 if(Math.abs(v)<1.55&&Math.abs(Math.abs(u)-1.71)<.21)return false;
 if(Math.abs(v-1.54)<.16&&Math.abs(u)>.86&&Math.abs(u)<1.9)return false;
 return true;
}
