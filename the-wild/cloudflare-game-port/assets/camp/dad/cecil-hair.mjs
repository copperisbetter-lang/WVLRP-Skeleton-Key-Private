// Mask in Cecil's source scan coordinates, before rig transforms. The
// scan shares one texture across hair, ears, beard and face.
const smooth=(a,b,value)=>{const t=Math.max(0,Math.min(1,(value-a)/(b-a)));return t*t*(3-2*t);};
const hairline=[[-.12,1.561],[-.071,1.571],[-.052,1.603],[-.031,1.648],[-.006,1.671],
 [.016,1.685],[.037,1.702],[.056,1.726],[.078,1.745],[.105,1.775],[.155,1.81]];
export function cecilScalpMask(x,y,z){
 let edge=hairline[0][1];
 for(let i=1;i<hairline.length;i++){
  const a=hairline[i-1],b=hairline[i],t=Math.max(0,Math.min(1,(z-a[0])/(b[0]-a[0])));
  edge=a[1]+(b[1]-a[1])*t;
  if(z<=b[0])break;
 }
 // Preserve the silhouette of the ears, even behind the sideburns.
 const ear=smooth(.084,.107,Math.abs(x))*(1-smooth(1.659,1.682,y))*smooth(-.068,-.024,z);
 return smooth(edge-.004,edge+.015,y)*(1-ear);
}
export function cecilHairEdge(x,y,z){
 // Include dark strands just below the original mask around the temple,
 // behind the ear and at the nape. The fragment test excludes skin.
 const temple=smooth(.054,.083,Math.abs(x))*smooth(1.654,1.680,y)*(1-smooth(.059,.085,z));
 const nape=smooth(1.568,1.609,y)*(1-smooth(-.052,-.030,z));
 const hairline=smooth(1.710,1.747,y)*(1-smooth(.069,.095,z));
 const ear=smooth(.079,.105,Math.abs(x))*(1-smooth(1.650,1.684,y))*smooth(-.053,-.022,z);
 return Math.max(temple,nape,hairline)*(1-ear);
}
export function matchCecilHair(T,model){
 const scan=model.getObjectByName('Dad_Original_Head_Neck_AND_Shoulders_Uncut');
 if(!scan)return false;
 let applied=false;
 scan.traverse(o=>{
  const geo=o.geometry,p=geo?.getAttribute('position');
  if(!o.isSkinnedMesh||p?.count!==16944||!o.material?.isMeshStandardMaterial)return;
  const mask=new Float32Array(p.count), edge=new Float32Array(p.count);
  for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
   mask[i]=cecilScalpMask(x,y,z);edge[i]=cecilHairEdge(x,y,z);
  }
  geo.setAttribute('cecilScalp',new T.BufferAttribute(mask,1));
  geo.setAttribute('cecilEdge',new T.BufferAttribute(edge,1));
  const mat=o.material.clone();o.material=mat;
  mat.customProgramCacheKey=()=> 'cecil-scalp-pepper-v2';
  mat.onBeforeCompile=s=>{
   s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float cecilScalp;\nattribute float cecilEdge;\nvarying float vCecilScalp;\nvarying float vCecilEdge;')
    .replace('#include <begin_vertex>','#include <begin_vertex>\nvCecilScalp=cecilScalp; vCecilEdge=cecilEdge;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vCecilScalp;\nvarying float vCecilEdge;')
    .replace('#include <map_fragment>',`#include <map_fragment>
    // Let the photographed texture mark the edge. Warm, brighter skin
    // remains skin; the darker strands below the old mask are blended in.
    float cecilLight=dot(diffuseColor.rgb,vec3(.2126,.7152,.0722));
    float cecilValue=pow(max(cecilLight,.0001),.45455);
    float warmth=max(0.0,diffuseColor.r-diffuseColor.b);
    float strand=(1.0-smoothstep(.43,.64,cecilValue))*(1.0-smoothstep(.085,.235,warmth));
    float core=smoothstep(.20,.93,vCecilScalp)*(1.0-smoothstep(.145,.275,warmth));
    float grayAmount=max(core*(.70+.24*strand),.89*strand*max(vCecilScalp,vCecilEdge));
    float lowlight=pow(clamp(cecilValue*.94+.153,0.0,.82),2.2);
    vec3 tone=lowlight*vec3(1.06,1.02,.963);
    diffuseColor.rgb=mix(diffuseColor.rgb,tone,grayAmount);`);
  };
  applied=true;
 });
 return applied;
}
