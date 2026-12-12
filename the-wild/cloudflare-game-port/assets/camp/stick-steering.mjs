// Touch travel is relative to the view at the start of the push, not to a
// rotating camera. Holding the stick right turns once rather than spinning.
export function createStickSteering({deadzone=.10,turnRate=10.5}={}){
 let anchor=null;
 return (yaw,right,forward,dt,enabled=true)=>{
  const strength=Math.min(1,Math.hypot(right,forward));
  if(!enabled||strength<=deadzone){anchor=null;return null;}
  if(anchor===null)anchor=yaw;
  const target=anchor+Math.atan2(-right,forward);
  const delta=Math.atan2(Math.sin(target-yaw),Math.cos(target-yaw));
  const max=turnRate*Math.max(0,Math.min(.05,dt));
  const change=Math.max(-max,Math.min(max,delta));
  const remaining=Math.abs(delta-change);
  // Turn first for a sharp change; walk forward into the turn, never strafe.
  return {yaw:yaw+change,forward:strength*Math.max(0,Math.cos(remaining))};
 };
}
