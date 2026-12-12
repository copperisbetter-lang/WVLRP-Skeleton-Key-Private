// Unity Labs Paris Flame02 / Flame03, CC0; see textures/unity-flame-flipbooks.txt.
const sheets=new WeakMap();
const fireVert=`
varying vec2 picture;
void main(){picture=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}
`;
const fireFrag=`
varying vec2 picture;
uniform sampler2D atlas;
uniform float clock;
uniform float seq;
uniform float rate;
uniform float phase;
uniform float opacity;
vec4 getFrame(float f){
 f=mod(f,64.);
 vec2 tile=vec2(mod(f,8.),15.-floor(f/8.)-8.*seq);
 return texture2D(atlas,(tile+(picture*126.+1.)/128.)/vec2(8.,16.));
}
void main(){
 float ctr=clock*rate+phase;
 vec4 a=getFrame(floor(ctr)), b=getFrame(floor(ctr)+1.);
 a.rgb*=a.a;b.rgb*=b.a;
 vec4 c=mix(a,b,fract(ctr));
 if(c.a<.009)discard;
 gl_FragColor=vec4(c.rgb/max(c.a,.0001),c.a*opacity);
 #include <colorspace_fragment>
}
`;
function getSheet(T){
 let sheet=sheets.get(T);
 if(!sheet){
  sheet=new T.TextureLoader().load(new URL('./textures/unity-flame-flipbooks.webp',import.meta.url).href);
  sheet.colorSpace=T.SRGBColorSpace;sheet.generateMipmaps=false;
  sheet.minFilter=T.LinearFilter;sheet.magFilter=T.LinearFilter;
  sheets.set(T,sheet);
 }
 return sheet;
}
export function installFire(T,scene,{x,y,z,w,h,seed,light,power}){
 const atlas=getSheet(T),clock={value:0};
 const layers=[
  {dx:-.095,dz:-.035,spread:1.20,tall:1.12,turn:-.12,seq:0,phase:seed*8,rate:20,level:.93},
  {dx:.115,dz:.065,spread:.94,tall:.88,turn:.15,seq:1,phase:seed*11+24,rate:22,level:.87}
 ].map(l=>{
   const height=h*l.tall;
   const material=new T.ShaderMaterial({uniforms:{clock,atlas:{value:atlas},seq:{value:l.seq},phase:{value:l.phase},rate:{value:l.rate},opacity:{value:l.level}},
    vertexShader:fireVert,fragmentShader:fireFrag,transparent:true,depthWrite:false,side:T.FrontSide,toneMapped:false});
   const mesh=new T.Mesh(new T.PlaneGeometry(w*l.spread,height),material);
   mesh.name='Unity Labs flame '+(l.seq+2);
   mesh.position.set(x,y+height*.39,z);
   scene.add(mesh);
   return {...l,mesh};
 });
 return (t,camera)=>{
  clock.value=t;
  const dx=camera.position.x-x,dz=camera.position.z-z;
  if(dx*dx+dz*dz>.0001){
   const angle=Math.atan2(dx,dz),sideX=Math.cos(angle),sideZ=-Math.sin(angle);
   const faceX=Math.sin(angle),faceZ=Math.cos(angle);
   for(const l of layers){
    l.mesh.rotation.y=angle+l.turn;
    l.mesh.position.x=x+l.dx*sideX+l.dz*faceX;
    l.mesh.position.z=z+l.dx*sideZ+l.dz*faceZ;
   }
  }
  light.intensity=power*(.93+.10*Math.sin(t*7.3+seed)+.07*Math.sin(t*13.6+seed)+.036*Math.sin(t*19.9));
 };
}

function endGrain(T){
 const n=256,px=new Uint8Array(n*n*4);
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
  const x=(i+.5)/n*2-1.09,y=(j+.5)/n*2-.94,a=Math.atan2(y,x),r=Math.hypot(x,y);
  const rr=r*(1+.034*Math.sin(a*4+1)+.025*Math.cos(a*7))+.011*Math.sin(i*.095+j*.064);
  const grain=Math.pow(.5+.5*Math.sin(rr*133+1.7*Math.sin(rr*27)),5);
  const hair=.5+.5*Math.sin(x*236+y*54+Math.sin(y*58));
  const crack=(Math.exp(-110*Math.abs(Math.sin(a-1.32)))*Number(y>0)*Number(r>.40)+
    Math.exp(-180*Math.abs(Math.sin(a+2.53)))*Number(x<0)*Number(r>.65));
  const sap=1-.28*Math.max(0,Math.min(1,(r-.75)/.25));
  const s=Math.max(.21,(.91-.19*grain+.06*hair-.49*crack)*sap);
  const k=(j*n+i)*4;px[k]=218*s;px[k+1]=179*s;px[k+2]=128*s;px[k+3]=255;
 }
 const t=new T.DataTexture(px,n,n,T.RGBAFormat);
 t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;
 t.anisotropy=4;t.needsUpdate=true;
 return t;
}
export function installStumps(T,scene,{seats,bark}){
 const top=new T.MeshStandardMaterial({map:endGrain(T),color:0xffeed4,roughness:.91});
 const side=new T.MeshStandardMaterial({map:bark.map,color:0xad8f70,roughness:.97});
 return seats.map(({x,y,z,r,h,seed},idx)=>{
  const g=new T.CylinderGeometry(r,r*1.22,h,22,3);
  const p=g.getAttribute('position');
  for(let i=0;i<p.count;i++){
    const u=p.getX(i),v=p.getZ(i),hy=p.getY(i);
    const a=Math.atan2(v,u),edge=1+.055*Math.sin(a*5+seed)+.035*Math.cos(a*8-seed);
    const root=Math.pow(Math.max(0,.5-hy/h),4)*.11*r*Math.max(0,Math.cos(a*4+seed));
    p.setXYZ(i,u*edge+Math.cos(a)*root*(u*u+v*v>1e-8),hy+.014*u/r-.010*v/r,v*edge+Math.sin(a)*root*(u*u+v*v>1e-8));
  }
  g.computeVertexNormals();
  const o=new T.Mesh(g,[side,top,side]);
  o.name='Cut log seat '+(idx+1);o.position.set(x,y+h*.48,z);o.rotation.y=seed;
  o.receiveShadow=true;
  scene.add(o);return o;
 });
}
