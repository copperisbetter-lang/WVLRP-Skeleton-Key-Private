// Drive crawl through the same collision checks as ordinary movement.
export const CRAWL_SPEED=.54;
export function crawlStep({x,z,yaw,dt,forward,side,blocked}){
  const assisted=Math.hypot(forward,side)<.12;
  if(assisted){forward=1;side=0;}
  const n=Math.max(1,Math.hypot(forward,side));
  const dx=(-Math.sin(yaw)*forward+Math.cos(yaw)*side)*dt*CRAWL_SPEED/n;
  const dz=(-Math.cos(yaw)*forward-Math.sin(yaw)*side)*dt*CRAWL_SPEED/n;
  if(assisted){
    if(!blocked(x+dx,z+dz)&&!blocked(x+dx,z)&&!blocked(x,z+dz)){x+=dx;z+=dz;}
  }else{
    if(!blocked(x+dx,z))x+=dx;
    if(!blocked(x,z+dz))z+=dz;
  }
  return {x,z};
}
