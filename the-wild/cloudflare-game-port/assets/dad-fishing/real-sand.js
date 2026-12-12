// Original freshwater sediment, sampled on the terrain already in the game.
// Single shared mipmapped texture; no extra draw calls, lights, or terrain geometry.
const clamp=(x)=>Math.max(0,Math.min(1,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x);};
export function sandBands(L){
 const weights=[],edge=[];
 for(let i=0;i<L.N;i++){
  const cliff=i>=L.cliffStart&&i<=L.cliffEnd?smooth(Math.min(i-L.cliffStart,L.cliffEnd-i)/9):0;
  const beach=smooth((i-40)/11)*smooth((88-i)/11);
  const values=[0,0,0,.03,.49,1,1,.26+.70*beach,0,0];
  for(let j=0;j<L.rings[i].length;j++){
   weights.push((values[j]??0)*(1-cliff));
   edge.push(Math.hypot(L.rings[i][j][0],L.rings[i][j][2])-Math.hypot(...L.shore[i]));
  }
 }
 return {weights,edge};
}
let shared;
function grains(T){
 if(!shared){
  // Typed RGB plus alpha data, not an sRGB image. Prevent browser RGBA decoding
  // from premultiplying grains with the (independent) alpha mineral channel.
  const texture=new T.Texture();
  texture.wrapS=texture.wrapT=T.RepeatWrapping;
  texture.minFilter=T.LinearMipmapLinearFilter;texture.magFilter=T.LinearFilter;
  texture.colorSpace=T.NoColorSpace;texture.anisotropy=2;
  shared={value:texture};
  fetch(new URL('./sand-grains-v1.png',import.meta.url)).then(r=>{
   if(!r.ok) throw new Error('Sand grain HTTP '+r.status);return r.blob();
  }).then(b=>createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'}))
    .then(bitmap=>{texture.image=bitmap;texture.needsUpdate=true;}).catch(e=>console.warn('Sand grain texture',e));
 }
 return shared;
}
const common=`
uniform sampler2D lakeSandGrains;
varying vec3 vLakeSandPos;
vec3 lakeSandColor(vec4 g, float field, float wet){
  // Linear-space freshwater sand: tan/silt, dark mineral grit and quartz.
  vec3 dry=mix(vec3(.365,.255,.142),vec3(.505,.376,.230),field);
  vec3 damp=mix(vec3(.123,.081,.043),vec3(.205,.143,.084),field);
  vec3 sand=mix(dry,damp,wet);
  sand*=.842+g.r*.31;
  sand=mix(sand,sand*vec3(.43,.43,.49),g.b*.59);
  return mix(sand,sand*vec3(1.46,1.52,1.58),g.a*.48);
}
`;
function hook(material,T,{vertex,fragment,key}){
 const previous=material.onBeforeCompile, oldKey=material.customProgramCacheKey();
 material.onBeforeCompile=s=>{
  previous.call(material,s);
  s.uniforms.lakeSandGrains=grains(T);
  s.vertexShader=vertex.header+'\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+vertex.body);
  s.fragmentShader=common+'\n'+fragment.header+'\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+fragment.body);
  if(fragment.roughness)s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+fragment.roughness);
 };
 material.customProgramCacheKey=()=>oldKey+'|'+key;
}
export function applyShoreSand(T,terrain,L){
 const {weights,edge}=sandBands(L);
 terrain.geometry.setAttribute('lakeSandWeight',new T.Float32BufferAttribute(weights,1));
 terrain.geometry.setAttribute('lakeSandEdge',new T.Float32BufferAttribute(edge,1));
 hook(terrain.material,T,{
   key:'shore-sediment-v1',
   vertex:{header:'attribute float lakeSandWeight,lakeSandEdge;varying vec3 vLakeSandPos;varying vec2 vLakeSandBand;',body:'vLakeSandPos=position;vLakeSandBand=vec2(lakeSandWeight,lakeSandEdge);'},
   fragment:{header:'varying vec2 vLakeSandBand;',
     body:`
  float sandWet=0.0;
  float sandMask=smoothstep(.04,.91,vLakeSandBand.x);
  // Compute gradients before branching for legal stable mip selection near the blend edge.
  vec2 fineUv=vLakeSandPos.xz*.84;
  vec2 macroUv=mat2(.071,-.038,.038,.071)*vLakeSandPos.xz;
  vec2 fineDx=dFdx(fineUv),fineDy=dFdy(fineUv);
  vec2 macroDx=dFdx(macroUv),macroDy=dFdy(macroUv);
  if(sandMask>.001){
   float field=textureGrad(lakeSandGrains,macroUv,macroDx,macroDy).g;
   float shoreEdge=vLakeSandBand.y+(field-.5)*1.24;
   sandWet=1.0-smoothstep(.33,3.05,shoreEdge);
   vec4 g=textureGrad(lakeSandGrains,fineUv,fineDx,fineDy);
   sandMask=smoothstep(.075,.91,vLakeSandBand.x+(field-.5)*.19*(1.-vLakeSandBand.x));
   diffuseColor.rgb=mix(diffuseColor.rgb,lakeSandColor(g,field,sandWet),sandMask);
  }`,
     roughness:'roughnessFactor=mix(roughnessFactor,mix(.96,.71,sandWet),sandMask);'}
 });
}
export function applyPackedSand(T,mat){
 hook(mat,T,{
  key:'packed-sediment-v1',
  vertex:{header:'varying vec3 vLakeSandPos;',body:'vLakeSandPos=position;'},
  fragment:{header:'',body:`
   vec3 p=vLakeSandPos;
   vec4 g=texture2D(lakeSandGrains,vec2(p.x+p.y*.63,p.z+p.y*.81)*1.17);
   diffuseColor.rgb=lakeSandColor(g,.38+g.g*.22,.27);
  `}
 });
}
