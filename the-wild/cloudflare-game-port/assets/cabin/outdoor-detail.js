// Outdoor surface work only: no player, interior, collision, or forest asset changes.
function rng(seed){
 return ()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
}
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const smooth=(a,b,x)=>{const u=clamp((x-a)/(b-a),0,1);return u*u*(3-2*u)};

export const bankRadius=a=>1.+.023*Math.sin(a*3.+.6)+.018*Math.cos(a*5.-.4)+.009*Math.sin(a*8.);
const glslBank=`
float bankRadiusAt(vec2 q){
 float a=atan(q.y,q.x);
 return 1.+.023*sin(a*3.+.6)+.018*cos(a*5.-.4)+.009*sin(a*8.);
}
`;
export const groundLayerCode=`
  vec2 wxz=cabinGround.xz;
  float a=sin(wxz.x*.88+sin(wxz.y*.58)*1.45)*cos(wxz.y*.63-wxz.x*.37);
  float b=sin(wxz.x*2.31+wxz.y*1.32)*sin(wxz.y*2.67-wxz.x*.54);
  float c=sin(wxz.x*8.1-wxz.y*6.6)*cos(wxz.y*9.3+wxz.x*4.8);
  vec2 rot=vec2(wxz.x*.82-wxz.y*.57,wxz.x*.57+wxz.y*.82);
  vec3 leaf=texture2D(cabinMeadow,wxz*.49).rgb;
  vec3 leaf2=texture2D(cabinMeadow,rot*.81+.37).rgb;
  vec3 soil=texture2D(cabinSoil,rot*.73).rgb;
  float fine=dot(mix(leaf,leaf2,.42),vec3(.34,.49,.17));
  float pz=clamp((wxz.y-6.7)/17.,0.,1.13);
  float px=.6+7.8*pow(pz,1.25);
  float boundary=abs(wxz.x-px)+.087*c+.10*b;
  float trail=(1.-smoothstep(.69,1.15,boundary))*smoothstep(6.56,7.02,wxz.y)*(1.-smoothstep(23.0,25.5,wxz.y));
  vec3 grass=mix(vec3(.105,.136,.038),vec3(.205,.237,.078),a*.5+.5);
  grass=mix(grass,vec3(.126,.107,.051),smoothstep(.28,.85,b)*.31);
  vec2 q=(wxz-cabinPond.xy)/cabinPond.zw;
  float shoreLength=length(q)/bankRadiusAt(q);
  float damp=(1.-smoothstep(1.0,1.20,shoreLength+.043*b));
  vec3 beach=mix(vec3(.133,.100,.063),vec3(.224,.170,.100),b*.5+.5);
  vec3 dirt=mix(vec3(.168,.138,.102),vec3(.282,.239,.169),.51+.23*a+.18*b);
  dirt+=vec3(.025,.025,.022)*smoothstep(.3,.84,c);
  float dryMottle=.7+1.33*dot(soil,vec3(.3333));
  grass=mix(grass,grass*(.65+.94*fine)+vec3(.037,.019,.004),smoothstep(.13,.69,b)*.48);
  diffuseColor.rgb*=mix(mix(grass*(.52+1.73*fine),beach*dryMottle,damp),dirt*dryMottle,trail);
`;
export const waterSlopeCode=`
  vec2 wp=vCabinWater.xz;
  float tick=cabinClock;
  float wa=wp.x*4.4+wp.y*2.1+tick*1.26;
  float wb=wp.x*-2.8+wp.y*5.3-tick*.88;
  float wc=wp.x*7.3-wp.y*8.9+tick*1.67;
  float gust=.7+.3*sin(wp.x*.66+wp.y*.44+tick*.40);
  vec2 slopes=gust*(.024*cos(wa)*vec2(1.,.48)+.017*cos(wb)*vec2(-.53,1.)+.013*cos(wc)*vec2(.64,-.78));
  float ripTex=texture2D(cabinRipple,vec2(wp.x*.29+wp.y*.13,wp.y*.49)+vec2(tick*.022,-tick*.038)).r-.5;
  slopes+=ripTex*.043*vec2(.62,1.);
  normal=normalize(normal+mat3(viewMatrix)*vec3(slopes.x,0.,slopes.y));
`;
export const waterFinishCode=`
  float facing=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
  float sheen=pow(1.-facing,3.2);
  vec2 q=(wp-cabinPond.xy)/cabinPond.zw;
  float d=length(q)/bankRadiusAt(q);
  float edge=smoothstep(.54,1.0,d);
  float shallows=smoothstep(.64,1.0,d);
  vec3 bedPhoto=texture2D(cabinBed,wp*.77+slopes*.38).rgb;
  vec3 bottom=mix(vec3(.032,.079,.065),vec3(.152,.134,.078)*(.58+1.55*bedPhoto),edge);
  vec3 viewWS=normalize(cameraPosition-vCabinWater);
  vec3 ripN=normalize(vec3(slopes.x,1.,slopes.y));
  vec3 reflected=reflect(-viewWS,ripN);
  float skyWeight=smoothstep(.04,.47,reflected.y);
  vec3 wash=mix(vec3(.065,.132,.064),vec3(.31,.46,.51),skyWeight);
  float glint=pow(max(dot(reflected,cabinDayDir),0.),126.);
  float wave=.96+.14*ripTex+.045*sin(wa+sin(wb)*.44);
  vec3 base=bottom*wave;
  outgoingLight=mix(base,mix(outgoingLight,wash,.62),.16+.60*sheen*(1.-shallows*.24));
  outgoingLight+=vec3(1.,.84,.65)*glint*.46+vec3(.70,.79,.77)*max(0.,ripTex-.035)*(.01+.16*sheen);

`;
export function outdoorGround(T,material,pond,leaf,soil){
 material.vertexColors=false;
 material.onBeforeCompile=s=>{
  s.uniforms.cabinMeadow={value:leaf};s.uniforms.cabinSoil={value:soil};s.uniforms.cabinPond={value:new T.Vector4(...pond)};
  s.vertexShader='varying vec3 cabinGround;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncabinGround=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='varying vec3 cabinGround;uniform sampler2D cabinMeadow,cabinSoil;uniform vec4 cabinPond;\n'+glslBank+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+groundLayerCode);
 };
 material.customProgramCacheKey=()=> 'cabin-photographic-ground-r2';
}
export function outdoorPond(T,scene,[x,z,rx,rz],clock,ripple,bed,sun){
 const geo=new T.CircleGeometry(1,96);geo.rotateX(-Math.PI/2);
 const p=geo.getAttribute('position');
 for(let i=1;i<p.count;i++){const a=Math.atan2(p.getZ(i),p.getX(i)), d=bankRadius(a)*1.052;p.setXYZ(i,p.getX(i)*rx*d,0,p.getZ(i)*rz*d);}
 p.needsUpdate=true;geo.computeBoundingSphere();
 const m=new T.MeshStandardMaterial({color:0x3b6467,metalness:0,roughness:.22});
 m.onBeforeCompile=s=>{
  s.uniforms.cabinClock=clock;s.uniforms.cabinRipple={value:ripple};s.uniforms.cabinBed={value:bed};s.uniforms.cabinDayDir={value:sun};s.uniforms.cabinPond={value:new T.Vector4(x,z,rx,rz)};
  s.vertexShader='varying vec3 vCabinWater;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvCabinWater=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='varying vec3 vCabinWater;uniform float cabinClock;uniform vec4 cabinPond;uniform sampler2D cabinRipple,cabinBed;uniform vec3 cabinDayDir;\n'+glslBank+s.fragmentShader
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+waterSlopeCode)
   .replace('#include <opaque_fragment>',waterFinishCode+'\n#include <opaque_fragment>');
 };
 m.customProgramCacheKey=()=> 'cabin-freshwater-photographic-r2';
 const water=new T.Mesh(geo,m);water.position.set(x,-.17,z);water.receiveShadow=true;water.name='Cabin pond · rippled shallows';
 scene.add(water);return water;
}

function bladeGeometry(T,r,count,reeds=false){
 const vertices=[],colors=[],triangles=[];
 for(let i=0;i<count;i++){
  const angle=r()*Math.PI*2,ox=(r()-.5)*.15,oz=(r()-.5)*.14;
  const ux=Math.cos(angle),uz=Math.sin(angle),w=.008+r()*(reeds?.009:.015),h=(reeds?.29:.055)+r()*(reeds?.48:.14),lean=(.22+r()*.82)*h;
  const v=vertices.length/3;
  const a=[ox,0,oz],b=[ox+ux*lean*.32,h*.52,oz+uz*lean*.32],c=[ox+ux*lean,h,oz+uz*lean];
  for(const [point,f] of [[a,-1],[a,1],[b,-.65],[b,.65],[c,0]]){
   vertices.push(point[0]-uz*w*f,point[1],point[2]+ux*w*f);
   const q=point===a?.49:point===b?.74:.86;
   colors.push(q,q,q*.95);
  }
  triangles.push(v,v+1,v+2,v+2,v+1,v+3,v+2,v+3,v+4);
 }
 const geometry=new T.BufferGeometry();
 geometry.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
 geometry.setAttribute('color',new T.Float32BufferAttribute(colors,3));geometry.setIndex(triangles);
 geometry.computeVertexNormals();return geometry;
}
export function outdoorPlants(T,scene,{height,pondD,pond,pathX,campX,campZ}){
 const r=rng(72591),plant=new T.Object3D(),col=new T.Color(),grass=[],reeds=[];
 for(let i=0;i<4000;i++){
  const x=(r()-.5)*51,z=(r()-.5)*52;
  if(Math.hypot(x,z)>26||(Math.abs(x)<3.37&&z>-3.88&&z<6.66)|| (Math.abs(x)<1.32&&z>6.2&&z<7.45)||pondD(x,z)<1.01||Math.hypot(x-campX,z-campZ)<1.45)continue;
  const nearTrail=z>6.65&&z<25&&Math.abs(x-pathX(z))<1.04;
  if(nearTrail&&r()<.975)continue;
  const cluster=.49+.32*Math.sin(x*.64+z*.51)*Math.sin(z*.88-x*.32)+.09*Math.cos(x*.26-z*.36);
  if(r()>cluster)continue;
  grass.push([x,z,(.55+r()*.97)*(pondD(x,z)<1.4?1.18:1)]);
 }
 for(let i=0;i<146;i++){
  const a=r()*Math.PI*2;
  if(Math.sin(a*3.1+.5)+Math.cos(a*5.8)<-.35)continue;
  const scale=bankRadius(a)+.02+r()*.075;
  const [px,pz,rx,rz]=pond;const x=px+Math.cos(a)*rx*scale,z=pz+Math.sin(a)*rz*scale;
  if(z>6.4&&Math.abs(x-pathX(z))<1.38)continue;
  reeds.push([x,z,.46+r()*.68]);
 }
 for(const [items,isReeds] of [[grass,false],[reeds,true]]){
  const geo=bladeGeometry(T,r,isReeds?7:5,isReeds);
  const m=new T.MeshStandardMaterial({color:0xffffff,roughness:.98,side:T.DoubleSide,vertexColors:true});
  const mesh=new T.InstancedMesh(geo,m,items.length);
  items.forEach(([x,z,size],i)=>{
   plant.position.set(x,height(x,z)-.004,z);plant.rotation.y=r()*Math.PI*2;
   plant.scale.set(size,size*(.72+r()*.5),size);plant.updateMatrix();mesh.setMatrixAt(i,plant.matrix);
   col.setHSL(.169+r()*.084,.30+r()*.24,(isReeds?.195:.176)+r()*.115);
   mesh.setColorAt(i,col);
  });
  mesh.receiveShadow=true;mesh.name=isReeds?'Native-looking shoreline sedges':'Mixed meadow grass';scene.add(mesh);
 }
 return {grass:grass.length,reeds:reeds.length};
}
