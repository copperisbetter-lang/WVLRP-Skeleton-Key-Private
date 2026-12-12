export function createFraming(camera, status){
 const state={zoom:1,x:0,y:0,w:1,h:1};
 const apply=()=>{
  camera.zoom=state.zoom;
  camera.setViewOffset(state.w,state.h,-state.x*state.w,-state.y*state.h,state.w,state.h);
  const label=Math.round(state.zoom*100)+'%';
  if(status.textContent!==label)status.textContent=label;
 };
 return {
  state,
  resize(w,h){state.w=Math.max(1,w);state.h=Math.max(1,h);apply()},
  pan(dx,dy){state.x=Math.max(-.55,Math.min(.55,state.x+dx/state.w));state.y=Math.max(-.55,Math.min(.55,state.y+dy/state.h));apply()},
  zoom(ratio){if(Number.isFinite(ratio)&&ratio>0){state.zoom=Math.max(.7,Math.min(8,state.zoom*ratio));apply()}},
  reset(){Object.assign(state,{zoom:1,x:0,y:0});apply()}
 };
}
