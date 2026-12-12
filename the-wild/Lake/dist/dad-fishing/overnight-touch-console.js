// The Wild: local camera/joystick presentation and input. No render-loop work.
export function installStaceyTouchConsole({pad,nub,look,toggle,onMotion,setLookReset,isInspecting,
  viewport=window,idleMs=4200,now=()=>performance.now(),
  delay=setTimeout,clear=clearTimeout,doc=document}) {
  let active=null, fadeTimer, hidden=false, oneTap=null;
  const lookPointers=new Map();
  let lookMultitouch=false;
  function show() {
    hidden=false;
    pad.classList.remove('console-joystick-faded');
    toggle.textContent='HIDE JOYSTICK';
    toggle.setAttribute('aria-pressed','true');
    arm();
  }
  function arm() {
    clear(fadeTimer);
    if(active===null&&!hidden)fadeTimer=delay(hide,idleMs);
  }
  function hide() {
    clear(fadeTimer);
    stop();
    hidden=true;
    pad.classList.add('console-joystick-faded');
    toggle.textContent='SHOW JOYSTICK';
    toggle.setAttribute('aria-pressed','false');
  }
  function stop(id=active) {
    if(active===null||id!==active)return false;
    active=null;
    onMotion(0,0);
    nub.style.transform='';
    if(pad.hasPointerCapture(id))pad.releasePointerCapture(id);
    return true;
  }
  function move(e) {
    const r=pad.getBoundingClientRect(), reach=Math.max(1,Math.min(r.width,r.height)*.345);
    const x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2;
    const scale=1/Math.max(reach,Math.hypot(x,y));
    const a=x*scale,b=y*scale;
    onMotion(a,b);
    nub.style.transform='translate('+a*reach+'px,'+b*reach+'px)';
  }
  pad.addEventListener('pointerdown',e=>{
    if(hidden||active!==null||e.button!==0||isInspecting())return;
    active=e.pointerId;
    pad.setPointerCapture(e.pointerId);
    clear(fadeTimer);
    move(e);
  });
  pad.addEventListener('pointermove',e=>{if(active===e.pointerId)move(e);});
  const end=e=>{if(stop(e.pointerId))arm();};
  for(const type of ['pointerup','pointercancel','lostpointercapture'])pad.addEventListener(type,end);
  function resetLookGesture(){lookPointers.clear();lookMultitouch=false;oneTap=null;}
  function reset(){
    stop();
    onMotion(0,0);
    nub.style.transform='';
    resetLookGesture();
    setLookReset();
    arm();
  }
  // Listen only on the view surface, not on UI buttons or the minimap.
  look.addEventListener('pointerdown',e=>{
    if(e.pointerType!=='touch'||e.button!==0||isInspecting())return;
    if(lookPointers.size||active!==null||e.isPrimary===false){
      lookMultitouch=true;
      oneTap=null;
    }
    lookPointers.set(e.pointerId,{x:e.clientX,y:e.clientY,at:now(),moved:false});
  });
  look.addEventListener('pointermove',e=>{
    const tap=lookPointers.get(e.pointerId);
    if(tap&&Math.hypot(e.clientX-tap.x,e.clientY-tap.y)>12){
      tap.moved=true;
      oneTap=null;
    }
  });
  look.addEventListener('pointerup',e=>{
    const tap=lookPointers.get(e.pointerId);
    if(!tap)return;
    lookPointers.delete(e.pointerId);
    const wasMulti=lookMultitouch;
    if(!lookPointers.size)lookMultitouch=false;
    const at=now(),x=e.clientX,y=e.clientY;
    if(wasMulti||tap.moved||at-tap.at>240||Math.hypot(tap.x-x,tap.y-y)>12||isInspecting()){
      oneTap=null;return;
    }
    if(oneTap&&at-oneTap.at<=335&&Math.hypot(x-oneTap.x,y-oneTap.y)<=35){
      oneTap=null;show();return;
    }
    oneTap={at,x,y};
  });
  const cancel=e=>{
    if(!lookPointers.delete(e.pointerId))return;
    oneTap=null;
    if(!lookPointers.size)lookMultitouch=false;
  };
  look.addEventListener('pointercancel',cancel);
  look.addEventListener('lostpointercapture',cancel);
  toggle.addEventListener('click',()=>hidden?show():hide());
  viewport.addEventListener('blur',reset);
  doc.addEventListener('visibilitychange',()=>{if(doc.hidden)reset();});
  show();
  return {reset};
}
