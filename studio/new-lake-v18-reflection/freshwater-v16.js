// The Wild V16: isolated procedural freshwater prototype, Three r160.
import {Reflector} from 'three/addons/objects/Reflector.js';

export function makeFreshwater(T,L,P,renderer,skyUniforms,worldLight){
 const positions=[],depths=[],indices=[],N=L.N,R=32;
 // Match the existing polygon and sample the actual terrain, not a circular depth gradient.
 // Reflector's local surface is XY; its +Z normal rotates to world +Y.
 for(let i=0;i<N;i++){
  const [x,z]=L.shore[i];
  for(let j=0;j<=R;j++){
   const f=j/R,wx=x*f,wz=z*f;
   positions.push(wx,-wz,0);
   const y=P.ground(wx,wz);
   depths.push(j===R?0:Math.max(0,-(Number.isFinite(y)?y:0)));
  }
 }
 for(let i=0;i<N;i++){const a=i*(R+1),b=((i+1)%N)*(R+1);
  for(let j=0;j<R;j++){
   if(j===0)indices.push(a,b+1,a+1);
   else indices.push(a+j,b+j,b+j+1,a+j,b+j+1,a+j+1);
  }
 }
 const geometry=new T.BufferGeometry();
 geometry.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 geometry.setAttribute('bedDepth',new T.Float32BufferAttribute(depths,1));
 geometry.setIndex(indices);geometry.computeBoundingSphere();
 const shader={
 name:'WildFreshwaterV16',
 uniforms:{color:{value:new T.Color(0xffffff)},tDiffuse:{value:null},textureMatrix:{value:new T.Matrix4()},
  time:{value:0},daylight:{value:1},worldLight:{value:1},moonDir:{value:new T.Vector3(0,1,0)},sunDir:{value:new T.Vector3(0,1,0)},moonStrength:{value:0},reflectionOn:{value:0}},
 vertexShader:`uniform mat4 textureMatrix;attribute float bedDepth;varying vec4 reflectUV;varying vec3 worldPos;varying float depth;
 void main(){depth=bedDepth;worldPos=(modelMatrix*vec4(position,1.)).xyz;reflectUV=textureMatrix*vec4(position,1.);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`precision highp float;
 uniform sampler2D tDiffuse;uniform float time,daylight,worldLight,moonStrength,reflectionOn;
 uniform vec3 moonDir,sunDir;varying vec4 reflectUV;varying vec3 worldPos;varying float depth;
 vec2 wave(vec2 p,vec2 k,float speed,float amplitude){return amplitude*k*cos(dot(p,k)-time*speed);}
 void main(){
 vec2 p=worldPos.xz;
 vec2 slope=wave(p,vec2(1.4,.62),1.8,.013)+wave(p,vec2(-.83,2.12),2.4,.007)
 +wave(p,vec2(4.1,2.9),3.8,.0019)+wave(p,vec2(-7.2,5.6),4.9,.0009)
 +wave(p,vec2(16.2,-8.4),7.2,.00018);
 vec3 n=normalize(vec3(-slope.x,1.,-slope.y));
 vec3 v=normalize(cameraPosition-worldPos);
 bool underwater=v.y<0.;
 if(underwater)n=-n;
 float incidence=max(.08,dot(n,v));
 float fresnel=.0204+.9796*pow(1.-incidence,5.);
 float opticalDepth=depth/max(.32,abs(v.y));
 float attenuation=1.-exp(-.53*opticalDepth);
 vec3 waterTint=mix(vec3(.14,.20,.105),vec3(.027,.075,.060),1.-exp(-depth*.42));
 waterTint*=worldLight;
 vec3 reflectedRay=reflect(-v,n);
 vec3 skyColor=mix(vec3(.010,.017,.035),mix(vec3(.53,.67,.75),vec3(.19,.39,.68),clamp(reflectedRay.y,0.,1.)),daylight);
 vec3 reflection=skyColor;
 if(reflectionOn>.5&&!underwater){
  vec2 uv=reflectUV.xy/max(reflectUV.w,.001);
  vec2 offset=slope*.10*(.35+.65*clamp(depth/2.,0.,1.));
  if(reflectUV.w>0.&&all(greaterThan(uv,vec2(.005)))&&all(lessThan(uv,vec2(.995))))reflection=texture2D(tDiffuse,clamp(uv+offset,vec2(.005),vec2(.995))).rgb;
 }
 if(underwater){reflection=vec3(.018,.050,.040)*worldLight;fresnel*=.30;}
 float rough=.046+.025*(1.-incidence);
 float sunSpec=pow(max(0.,dot(n,normalize(v+sunDir))),100.)*daylight*max(0.,sunDir.y);
 // Broaden the lunar glint into a broken path across small wind ripples.
 vec3 halfMoon=normalize(v+moonDir);
 float lunarCore=pow(max(0.,dot(n,halfMoon)),420.);
 float lunarWide=exp(-max(0.,1.-dot(n,halfMoon))/(rough*rough*1.4));
 float moonSpec=(lunarCore*.75+lunarWide*.20)*moonStrength*(1.-daylight)*smoothstep(0.,.03,moonDir.y);
 if(underwater){sunSpec=0.;moonSpec=0.;}
 float alpha=clamp(attenuation*(1.-fresnel)+fresnel,.025,1.);
 vec3 premix=waterTint*attenuation*(1.-fresnel)+reflection*fresnel;
 vec3 col=premix/max(alpha,.025)+vec3(1.,.84,.57)*sunSpec*.65+vec3(.76,.84,1.)*moonSpec*1.9;
 gl_FragColor=vec4(max(col,vec3(0.)),max(alpha,clamp(moonSpec*.35,0.,1.)));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`};
 // Use low-cost procedural fallback if float render targets are not available.
 const capable=renderer.capabilities.isWebGL2&&renderer.extensions.has('EXT_color_buffer_float');
 const water=new Reflector(geometry,{textureWidth:256,textureHeight:256,multisample:0,clipBias:.002,shader});
 water.rotation.x=-Math.PI/2;water.position.y=.012;water.renderOrder=2;
 water.material.transparent=true;water.material.depthWrite=false;water.material.side=T.DoubleSide;
 const u=water.material.uniforms;u.daylight=skyUniforms.uDaylight;u.moonDir=skyUniforms.uMoonDir;u.sunDir=skyUniforms.uSunDir;u.moonStrength=skyUniforms.uMoonStrength;u.worldLight=worldLight;
 let mode=capable?'reflect':'fast',last=-Infinity;const lastPosition=new T.Vector3(Infinity,Infinity,Infinity),lastRotation=new T.Quaternion();
 const renderReflection=water.onBeforeRender;
 water.onBeforeRender=function(r,s,c,...rest){
  if(mode!=='reflect'||c.position.y<=.03)return;
  const now=performance.now();
  // Hard rate limit: camera movement must never bypass the reflection budget.
  const elapsed=now-last;
  const moved=lastPosition.distanceToSquared(c.position)>=.35||Math.abs(lastRotation.dot(c.quaternion))<=.9995;
  if(elapsed<150||(!moved&&elapsed<400))return;
  last=now;lastPosition.copy(c.position);lastRotation.copy(c.quaternion);
  renderReflection.call(this,r,s,c,...rest);
 };
 function setMode(next){mode=next==='reflect'&&capable?'reflect':'fast';u.reflectionOn.value=mode==='reflect'?1:0;last=-Infinity;}
 setMode(mode);
 return {water,capable,get mode(){return mode},setMode,update(t){u.time.value=t},depthRange:[Math.min(...depths),Math.max(...depths)]};
}
