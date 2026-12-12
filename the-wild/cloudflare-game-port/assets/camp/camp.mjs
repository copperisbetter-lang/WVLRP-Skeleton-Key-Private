import * as T from 'three';
import {installFire,installStumps} from './fire-and-stumps.js';
import {createCampAudio} from './camp-audio.mjs?rev=woodland1';
import {coffeeStand} from './dad/camp-coffee.mjs?rev=relaxed1';
import {guitarAudio} from './dad/guitar-audio.mjs?rev=romance1';
import {createStickSteering} from './stick-steering.mjs';
import {HAT_TREE,FIRE,TENT,VIEWS,chairs,ground,walkable,TRAIL,WOODS_START,TREES,pointOnTrail,trailDistance,shouldPrefetchLake,crossedLakeGate,LAKE_EXIT} from './layout.mjs?rev=hat1';
const $=sel=>document.querySelector(sel);
const scene=new T.Scene(),cam=new T.PerspectiveCamera(64,innerWidth/innerHeight,.065,105);
const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(Math.min(devicePixelRatio,1.35));
renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.07;
const canvas=renderer.domElement;canvas.setAttribute('aria-label','First-person walkable campsite overlooking an Appalachian valley');document.body.prepend(canvas);
const load=new T.TextureLoader(),tex=name=>{
 const t=load.load('./textures/'+name+'.webp');t.colorSpace=T.SRGBColorSpace;t.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());return t;
};
const pano=tex('approved-overlook-360'),woods=tex('cabin-forest-wrap-crisp');
pano.wrapS=T.RepeatWrapping;woods.wrapS=T.RepeatWrapping;
const backdrop=new T.Mesh(new T.SphereGeometry(32,64,38),new T.ShaderMaterial({
 uniforms:{pano:{value:pano},woods:{value:woods},night:{value:0}},side:T.BackSide,depthWrite:false,toneMapped:false,
 vertexShader:`varying vec3 ray;void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec3 ray;uniform sampler2D pano;uniform sampler2D woods;uniform float night;
 void main(){
  vec3 d=normalize(ray);float v=acos(clamp(d.y,-1.,1.))/3.14159265;
  float u=fract(atan(d.x,-d.z)/6.2831853+.739);
  vec3 original=texture2D(pano,vec2(u,1.-v)).rgb;
  // Preserve the original skyline and valley sector; cover the photographed
  // tent, stump, and fire with the real cabin woods behind the walkable camp.
  float sector=1.-smoothstep(.542,.602,u);
  float wrapped=fract(u+.021); float first=1.-smoothstep(.144,.203,wrapped);
  float props=sector*smoothstep(.346,.410,v);
  props=max(props,first*smoothstep(.55,.612,v));
  props*=1.-smoothstep(.864,.927,v);
  vec4 trees=texture2D(woods,vec2(fract(u*1.78+.33),clamp(1.-(v-.285)*1.87,.015,.985)));
  vec3 donor=texture2D(pano,vec2(.177+.082*fract(u*2.2),1.-v)).rgb;
  vec3 forest=mix(donor,trees.rgb*vec3(1.09,.91,.73),smoothstep(.04,.49,trees.a));
  vec3 day=mix(original,forest,props);
  if(night>.001){
   float loft=smoothstep(.025,.38,d.y);
   float luma=dot(day,vec3(.2126,.7152,.0722));
   float openSky=(1.-props)*smoothstep(.016,.10,d.y)*smoothstep(.14,.48,luma);
   vec3 landscape=day*vec3(.038,.058,.108);
   vec3 sky=mix(vec3(.019,.028,.053),vec3(.004,.009,.025),loft);
   vec3 dark=mix(landscape,sky,openSky*.91)+vec3(.0006,.0011,.0028);
   vec2 cell=floor(vec2(u,v)*vec2(381.,241.)), grain=fract(vec2(u,v)*vec2(381.,241.))-.5;
   float h=fract(sin(dot(cell,vec2(31.941,73.193)))*43893.111);
   float star=step(.989,h)*(1.-smoothstep(.038,.21,length(grain)))*smoothstep(.19,.35,d.y);
   day=mix(day,dark,night)+star*openSky*night*night*vec3(.48,.57,.73);
  }
  gl_FragColor=vec4(day,1.);
  #include <colorspace_fragment>
 }`
}));backdrop.renderOrder=-9;scene.add(backdrop);
const ambient=new T.HemisphereLight(0xffecce,0x504325,2.05);scene.add(ambient);const sun=new T.DirectionalLight(0xffbd76,2.15);sun.position.set(-4,6,-9);scene.add(sun);
const daySky=new T.Color(0xffecce),nightSky=new T.Color(0x9ab7e8);
function setLateLight(n){
 backdrop.material.uniforms.night.value=n;
 ambient.intensity=2.05-1.69*n;
 ambient.color.copy(daySky).lerp(nightSky,n);
 sun.intensity=2.15*(1-n)**2+.08*n;
}
const leaf=tex('dad-leaf-litter');leaf.wrapS=leaf.wrapT=T.RepeatWrapping;
const landGeo=new T.PlaneGeometry(38,38,72,72);landGeo.rotateX(-Math.PI/2);
const gp=landGeo.attributes.position,gu=landGeo.attributes.uv;
for(let i=0;i<gp.count;i++){const x=gp.getX(i),z=gp.getZ(i);gp.setY(i,ground(x,z)-.018);gu.setXY(i,x/2.25,z/2.25);}
landGeo.computeVertexNormals();
const groundBlend=load.load('./textures/ground-blend.png');
const landMat=new T.MeshStandardMaterial({map:leaf,color:0x978165,roughness:1,transparent:true});
landMat.onBeforeCompile=s=>{
 s.vertexShader='varying vec2 landXZ;\n'+s.vertexShader;
 s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlandXZ=position.xz;');
 s.uniforms.groundBlend={value:groundBlend};
 s.fragmentShader='varying vec2 landXZ;uniform sampler2D groundBlend;\n'+s.fragmentShader;
 s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
 #include <map_fragment>
 vec2 blend=texture2D(groundBlend,vec2(landXZ.x/38.+.5,.5-landXZ.y/38.)).rg;
 float track=blend.r,edge=blend.g;
 diffuseColor.rgb*=mix(vec3(1.),vec3(.70,1.10,.56),edge*(1.-track)*.70);
 vec3 packed=vec3(.18,.119,.067)+diffuseColor.rgb*.35;
 diffuseColor.rgb=mix(diffuseColor.rgb,packed,track*.81);
 `);
 s.fragmentShader=s.fragmentShader.replace('#include <dithering_fragment>',`
 float woodsPad=(1.-smoothstep(2.15,4.40,length((landXZ-vec2(7.65,10.75))*vec2(1.,.66))))*smoothstep(6.7,8.2,landXZ.y);
 float fall=smoothstep(12.3,15.3,length(landXZ))*(1.-woodsPad);
 float bluff=1.-smoothstep(-8.7,-5.7,landXZ.y);
 gl_FragColor.a*=1.-max(fall,bluff);
 if(gl_FragColor.a<.008)discard;
 #include <dithering_fragment>
 `);
};
const land=new T.Mesh(landGeo,landMat);land.renderOrder=-4;scene.add(land);
const V=(x,y,z)=>new T.Vector3(x,y,z);
const material=(color,opts={})=>new T.MeshStandardMaterial({color,roughness:.95,...opts});
const bark=material(0x956b43,{map:tex('camp-bark')}),charred=material(0x3b2a20,{map:bark.map});
const brown=material(0x593b22),ash=material(0x211815),coal=material(0x39190a,{emissive:0xde3e08,emissiveIntensity:.44});
const rockMaps=[0,1,2].map(i=>tex('shore-stone-'+i));
function add(geo,mat,x,y,z,parent=scene){const m=new T.Mesh(geo,mat);m.position.set(x,y,z);parent.add(m);return m;}
const box=(m,x,y,z,w,h,d,parent)=>add(new T.BoxGeometry(w,h,d),m,x,y,z,parent);
const drift=(a,b,w,m,parent)=>{const delta=b.clone().sub(a),p=a.clone().lerp(b,.5);const o=add(new T.CylinderGeometry(w*.88,w,delta.length(),7),m,p.x,p.y,p.z,parent);o.quaternion.setFromUnitVectors(V(0,1,0),delta.normalize());return o;};
let seed=902591;const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
const scatter=[[],[],[]];
for(let i=0;i<17;i++){const a=i*2*Math.PI/17,j=.65+(rand()-.5)*.075;scatter[i%3].push({x:FIRE.x+Math.cos(a)*j,z:FIRE.z+Math.sin(a)*j,s:.14+rand()*.072,h:.61+rand()*.35});}
for(let i=0;i<27;i++){const x=-11+22*rand(),z=-5.35+rand()*.62;scatter[i%3].push({x,z,s:.125+rand()*.41,h:.55+rand()*.53});}
for(let i=0;i<30;i++){const x=-11+22*rand(),z=-4.5+14*rand();if(Math.hypot(x+1.85,z+.65)>1.2)scatter[i%3].push({x,z,s:.028+rand()*.125,h:.45+rand()*.35,loose:true});}
for(let j=0;j<3;j++){
 const g=new T.IcosahedronGeometry(1,1),p=g.attributes.position;
 for(let k=0;k<p.count;k++){const x=p.getX(k),y=p.getY(k),z=p.getZ(k),f=1+.14*Math.sin(7*x+4*z+3*y+j);p.setXYZ(k,x*f,y*f,z*f);}
 g.computeVertexNormals();
 const rocks=new T.InstancedMesh(g,material(0xc1b099,{map:rockMaps[j]}),scatter[j].length),o=new T.Object3D();
 scatter[j].forEach((a,i)=>{o.position.set(a.x,ground(a.x,a.z)+a.s*a.h*.48,a.z);o.scale.set(a.s,a.s*a.h,a.s*(.76+rand()*.45));o.rotation.set(rand()*.29,rand()*6.28,rand()*.25);if(a.loose&&(Math.hypot(a.x-FIRE.x,a.z-FIRE.z)<1.1||trailDistance(a.x,a.z)<.42))o.scale.setScalar(0);o.updateMatrix();rocks.setMatrixAt(i,o.matrix);});scene.add(rocks);
}
const fireBase=ground(FIRE.x,FIRE.z);
add(new T.CylinderGeometry(.57,.60,.055,18),ash,FIRE.x,fireBase+.019,FIRE.z);
const coals=new T.InstancedMesh(new T.DodecahedronGeometry(.029,0),coal,26),obj=new T.Object3D();
for(let i=0;i<26;i++){let a=i*2.39996,r=.43*Math.sqrt((i+.4)/26);obj.position.set(FIRE.x+Math.cos(a)*r,fireBase+.049+rand()*.021,FIRE.z+Math.sin(a)*r);obj.rotation.set(rand(),a,rand());obj.scale.setScalar(.55+rand()*1.35);obj.updateMatrix();coals.setMatrixAt(i,obj.matrix);}scene.add(coals);
for(let i=0;i<6;i++){const a=i*Math.PI*.78,x=FIRE.x+(rand()-.5)*.13,z=FIRE.z+(rand()-.5)*.17,d=.31+rand()*.1,y=fireBase+.112+.042*(i%3);drift(V(x+Math.cos(a)*d,y,z+Math.sin(a)*d),V(x-Math.cos(a)*d,y+.05,z-Math.sin(a)*d),.068, i<4?charred:bark);}
installStumps(T,scene,{seats:chairs.map((a,i)=>({...a,y:ground(a.x,a.z),h:i?.42:.47,seed:i+1.84})),bark});
const firelight=new T.PointLight(0xff8e3f,8,4.6,2);firelight.position.set(FIRE.x,fireBase+.42,FIRE.z);scene.add(firelight);
const flicker=installFire(T,scene,{...FIRE,y:fireBase+.17,w:1.22,h:1.18,seed:4.3,light:firelight,power:7.2});
// A canvas wall tent, open along the front center. The valley stays unobstructed.
const tent=new T.Group();tent.position.set(TENT.x,ground(TENT.x,TENT.z),TENT.z);tent.rotation.y=TENT.yaw;scene.add(tent);
const fabric=material(0xaa906b,{side:T.DoubleSide}),fabricDark=material(0x706043,{side:T.DoubleSide}),flap=material(0xb29a74,{side:T.DoubleSide});
const seam=material(0x6e5335),pole=material(0x554431),linen=material(0xa39b82),blanket=material(0x812f20);
const weave=new Uint8Array(128*128*4);
for(let j=0;j<128;j++)for(let i=0;i<128;i++){let v=Math.round(214+24*Math.sin(i*Math.PI/2)*Math.sin(j*Math.PI/2)+8*Math.sin(j*.33)+10*(rand()-.5));let k=(j*128+i)*4;weave.set([v,v,v,255],k);}
const cloth=new T.DataTexture(weave,128,128);cloth.colorSpace=T.SRGBColorSpace;cloth.magFilter=T.LinearFilter;cloth.minFilter=T.LinearMipmapLinearFilter;cloth.generateMipmaps=true;cloth.needsUpdate=true;for(const m of [fabric,fabricDark,flap])m.map=cloth;
function panel(a,b,c,d,mat,sag=.035){
 const geo=new T.PlaneGeometry(1,1,14,10),p=geo.attributes.position,uv=geo.attributes.uv;
 for(let i=0;i<p.count;i++){const u=uv.getX(i),v=uv.getY(i);const f=a.clone().lerp(b,u).lerp(d.clone().lerp(c,u),v);f.y-=sag*Math.sin(u*Math.PI)*Math.sin(v*Math.PI)*(.7+.3*Math.cos(u*31+v*9));p.setXYZ(i,f.x,f.y,f.z);}
 geo.computeVertexNormals();return add(geo,mat,0,0,0,tent);
}
for(const sign of [-1,1]){
 const front=V(sign*1.78,.97,1.64),back=V(sign*1.78,.97,-1.60),ridgeF=V(0,2.46,1.65),ridgeB=V(0,2.46,-1.59);
 panel(front,back,ridgeB,ridgeF,fabric,.105);
 panel(V(sign*1.74,.06,1.50),V(sign*1.74,.06,-1.54),back,front,fabricDark,.022);
 panel(V(sign*1.76,.05,1.54),V(sign*.82,.12,1.60),V(0,2.40,1.64),front,flap,.085);
 drift(front,ridgeF,.021,seam,tent);drift(V(sign*1.76,.02,1.51),front,.027,pole,tent);
 drift(front,V(sign*2.29,.08,2.15),.009,seam,tent);
}
panel(V(-1.77,.05,-1.55),V(1.77,.05,-1.55),V(1.77,.96,-1.55),V(-1.77,.96,-1.55),fabricDark);
panel(V(-1.77,.96,-1.55),V(1.77,.96,-1.55),V(0,2.44,-1.56),V(0,2.44,-1.56),fabric);
drift(V(0,.02,-1.48),V(0,2.42,-1.48),.035,pole,tent);drift(V(0,2.43,-1.58),V(0,2.43,1.66),.025,seam,tent);
box(seam,0,.018,0,3.38,.035,3.01,tent);
box(pole,-.97,.255,-.30,.78,.15,1.95,tent);box(linen,-.97,.368,-.28,.72,.10,1.90,tent);
box(blanket,-.97,.427,-.18,.73,.030,1.49,tent);box(linen,-.97,.46,-1.02,.59,.15,.35,tent);
for(const x of [-1.28,-.68])for(const z of [-1.16,.55])box(pole,x,.13,z,.052,.27,.055,tent);
box(brown,.97,.27,-.57,.58,.053,.49,tent);box(brown,.97,.14,-.57,.36,.26,.31,tent);
const lantern=material(0xefb364,{emissive:0xef721f,emissiveIntensity:.8});
add(new T.CylinderGeometry(.069,.076,.16,10),lantern,.97,.40,-.57,tent);
for(const y of [.31,.49])add(new T.CylinderGeometry(.092,.085,.035,10),pole,.97,y,-.57,tent);
const lamp=new T.PointLight(0xffb25d,2.5,2.4,2);lamp.position.set(.97,.45,-.57);tent.add(lamp);
for(let i=0;i<8;i++){const col=i%4,row=Math.floor(i/4),x=-6.70+col*.145,z=-.58,y=ground(x,z)+.085+row*.13;drift(V(x,y,z-.28),V(x+.03,y+.01,z+.28),.074,bark);}
// Clumped grass meshes in a single draw call. Leave the footpath and
// the open downhill sightline clear, and mix olive tips with dry seed stalks.
{
 const pos=[],col=[];
 for(let b=0;b<9;b++){
  const az=b*2.39996, sl=Math.sin(az),cl=Math.cos(az),h=.24+(b%5)*.055;
  const start=V(sl*.05,0,cl*.05),mid=V(sl*.15,h*.60,cl*.15),tip=V(sl*(.21+h*.26),h,cl*(.21+h*.26));
  const left=(v,w)=>[v.x+cl*w,v.y,v.z-sl*w],right=(v,w)=>[v.x-cl*w,v.y,v.z+sl*w];
  const w=.014+(b%3)*.006, lo=left(start,w),ro=right(start,w),lm=left(mid,w*.54),rm=right(mid,w*.54),tp=tip.toArray();
  pos.push(...lo,...ro,...lm,...ro,...rm,...lm,...lm,...rm,...tp);
  const shade=b%4===0?[[.22,.17,.06],[.36,.32,.11],[.50,.40,.15]]:[[.12,.15,.04],[.23,.28,.07],[.35,.39,.12]];
  for(const k of [0,0,1,0,1,1,1,1,2]) col.push(...shade[k]);
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('color',new T.Float32BufferAttribute(col,3));geo.computeVertexNormals();
 const mesh=new T.InstancedMesh(geo,material(0xffffff,{side:T.DoubleSide,vertexColors:true}),1950);
 const o=new T.Object3D();let n=0;
 const tuft=(x,z,scale)=>{
  if(n>=1950||trailDistance(x,z)<.59+rand()*.22||Math.hypot(x-FIRE.x,z-FIRE.z)<1.65||chairs.some(a=>Math.hypot(x-a.x,z-a.z)<.51))return;
  const tx=x-TENT.x,tz=z-TENT.z;if(Math.abs(tx)<2.5&&Math.abs(tz)<2.25)return;
  o.position.set(x,ground(x,z)-.037,z);o.rotation.set(0,rand()*Math.PI*2,0);
  o.scale.set(scale*(.64+rand()*.59),scale*(.74+rand()*.51),scale*(.72+rand()*.48));o.updateMatrix();mesh.setMatrixAt(n,o.matrix);
  const tint=new T.Color();tint.setRGB(.65+rand()*.26,.67+rand()*.30,.58+rand()*.28);mesh.setColorAt(n++,tint);
 };
 for(let i=0;i<265;i++){
  const az=rand()*Math.PI*2,r=5.3+8.45*Math.sqrt(rand()),x=Math.cos(az)*r,z=Math.sin(az)*r;
  if(z<-5.35||r<8.8&&rand()>.39)continue;
  const count=3+Math.floor(rand()*9),sc=.53+rand()*.50;
  for(let j=0;j<count;j++)tuft(x+(rand()-.5)*1.65,z+(rand()-.5)*1.65,sc);
 }
 for(let i=0;i<175;i++)tuft(-10.8+rand()*21.6,-5.53+rand()*1.10,.35+rand()*.42);
 for(let i=0;i<TRAIL.length-1;i++){
  const [x,z]=TRAIL[i],[nx,nz]=TRAIL[i+1],dx=nx-x,dz=nz-z,len=Math.hypot(dx,dz);
  for(let j=0;j<23;j++){
   const t=rand(),s=(j%2?1:-1)*(.7+rand()*.99);
   tuft(x+t*dx-dz*s/len,z+t*dz+dx*s/len,.42+rand()*.45);
  }
 }
 mesh.count=n;mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();scene.add(mesh);
}
{
 // Real trunks form the trail entrance. Two light-weight foliage batches
 // use cropped leaves from the same forest wrap, not extra shadow-casting trees.
 const treeBark=material(0x766246,{map:bark.map});
 const trunk=new T.InstancedMesh(new T.CylinderGeometry(.62,1,1,8,1),treeBark,TREES.length);
 const branch=new T.InstancedMesh(new T.CylinderGeometry(.37,1,1,5),treeBark,TREES.length*3);
 const canopies=new T.InstancedMesh(new T.PlaneGeometry(1,1),new T.MeshStandardMaterial({
  map:tex('woods-canopy'),color:0x9d9b73,alphaTest:.49,side:T.DoubleSide,roughness:1
 }),TREES.length*5);
 const o=new T.Object3D();let j=0,k=0;
 for(const [i,t] of TREES.entries()){
  const y=ground(t.x,t.z),r=t.r,h=t.h;
  o.position.set(t.x,y+h*.46,t.z);o.rotation.set((i%3-1)*.055,0,((i%4)-1.4)*.035);o.scale.set(r,h,r);o.updateMatrix();trunk.setMatrixAt(i,o.matrix);
  for(let w=0;w<3;w++){
   const a=i*2.39996+w*2.094,span=1.05+.25*(i%3);
   const base=V(t.x,y+h*(.47+w*.054),t.z),tip=V(t.x+Math.cos(a)*span,base.y+.98,t.z+Math.sin(a)*span);
   const d=tip.clone().sub(base);o.position.copy(base).lerp(tip,.5);o.quaternion.setFromUnitVectors(V(0,1,0),d.clone().normalize());o.scale.set(r*.53,d.length(),r*.53);o.updateMatrix();branch.setMatrixAt(j++,o.matrix);
   for(let b=0;b<(w===0?1:2);b++){
    o.position.copy(tip);o.position.y+=.36+b*.47;o.rotation.set((w%2?.20:-.12)+b*.22,a+b*1.42,.09);o.scale.set(2.9+.35*(i%3),2.10,1);o.updateMatrix();canopies.setMatrixAt(k++,o.matrix);
   }
  }
 }
 for(const mesh of [trunk,branch,canopies]){mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();scene.add(mesh);}
 // The camp tree has a low hooked branch so the hat has real support.
 const {x,z,r,tip}=HAT_TREE, gy=ground(x,z);
 const sapling=new T.Group();sapling.name='Tree where Dad hangs his hat';scene.add(sapling);
 const twig=(a,b,from,to)=>{
  const d=b.clone().sub(a),m=new T.Mesh(new T.CylinderGeometry(to,from,d.length(),7),treeBark);
  m.position.copy(a).lerp(b,.5);m.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());sapling.add(m);
 };
 const foot=V(x,gy-.02,z),joint=V(x-.05,gy+1.48,z+.075),top=V(x+.20,gy+3.19,z-.02);
 twig(foot,joint,r,.090);twig(joint,top,.092,.032);
 const knuckle=V(x-.25,gy+1.42,z+.27);
 const hook=V(tip.x,gy+tip.y,tip.z);
 twig(joint,knuckle,.057,.039);twig(knuckle,hook,.040,.023);
 twig(hook,hook.clone().add(V(-.045,.13,.024)),.025,.009);
 const leaves=new T.MeshStandardMaterial({map:tex('woods-canopy'),color:0x898960,side:T.DoubleSide,alphaTest:.49,roughness:1});
 const plane=new T.PlaneGeometry(1,1);
 for(let i=0;i<5;i++){
  const a=i*2.39996, fork=V(x-.012,gy+2.02+i*.15,z+.03);
  const end=V(x+Math.cos(a)*(.60+i*.039),gy+2.78+i*.128,z+Math.sin(a)*.65);
  twig(fork,end,.046,.012);
  const crown=new T.Mesh(plane,leaves);
  crown.position.copy(end).add(V(0,.27,0));crown.rotation.set(.16,a,.13*Math.sin(a));crown.scale.set(1.45,1.21,1);sapling.add(crown);
 }
 const sign=new T.Group(),p=pointOnTrail(WOODS_START-.54,-1.22);
 sign.position.set(p.x,ground(p.x,p.z),p.z);sign.rotation.y=p.yaw+Math.PI;scene.add(sign);
 box(bark,0,.61,0,.11,1.22,.09,sign);
 box(brown,0,1.06,.012,.90,.28,.064,sign);
 const board=document.createElement('canvas');board.width=512;board.height=156;
 const ctx=board.getContext('2d');ctx.fillStyle='#ffe8ba';ctx.textAlign='center';ctx.font='bold 57px Georgia';ctx.fillText('Stacey Lake',253,68);ctx.font='34px system-ui';ctx.fillText('↑  WOODLAND TRAIL',256,119);
 const letters=new T.CanvasTexture(board);letters.colorSpace=T.SRGBColorSpace;
 add(new T.PlaneGeometry(.87,.264),new T.MeshBasicMaterial({map:letters,transparent:true,polygonOffset:true,polygonOffsetFactor:-1}),0,1.06,.047,sign);
}
let {x,z,yaw,pitch}=VIEWS.overlook;
let zoom=1,jx=0,jy=0,id=null;const stick=$('#stick'),nub=$('#knob');
const steer=createStickSteering(),keys=new Set();
const urlParams=new URLSearchParams(location.search);
const arrival=urlParams.get('arrival'),yanTest=urlParams.get('player')==='yan';
let yanPlayer=null,yanTrail=LAKE_EXIT;
const arrivedWithDad=arrival==='dad-return', readingView=arrival==='dad-reading',hatView=arrival==='dad-hat';
const campAudio=createCampAudio({button:$('#campAmbience'),fire:FIRE,pot:{x:coffeeStand[0],z:coffeeStand[1]}});
const music=guitarAudio(),chapter=$('#dadChapter'),sound=$('#dadSound'),credit=$('#guitarCredit');
const coffeeButton=$('#dadCoffee'),dadButton=$('#watchDad'), dadSpeech=$('#dadSpeech'), dadVisitor={x:0,z:0};let dad=null,dadTime=0, followingDad=arrivedWithDad||readingView||hatView,dadLabel='',firstDadFrame=true;
let readingSaved=false;
try{readingSaved=sessionStorage.getItem('cecil-at-fire')==='reading1';}catch{}
function stopFollowing(){
 if(followingDad)yanPlayer?.reset();
 followingDad=false;firstDadFrame=true;
}
if(yanTest){
 document.documentElement.setAttribute('data-yan-test','');
 canvas.setAttribute('aria-label','Walkable campsite with Yan’s third-person or first-person view');
 const link=new URL(LAKE_EXIT);link.searchParams.set('player','yan');yanTrail=link.href;
 import('./camp-yan.mjs?rev=yan1').then(({mountCampYan})=>{
  yanPlayer=mountCampYan({T,scene,button:$('#yanView'),ground,walkable,
   onView:()=>{stopFollowing();dadButton.textContent='Watch Dad';}});
 }).catch(e=>{console.warn(e);const b=$('#yanView');b.hidden=false;b.disabled=true;b.textContent='Yan unavailable';});
}
if(arrivedWithDad||readingSaved||readingView||hatView||yanTest){
 dadButton.hidden=false;dadButton.disabled=true;
 dadLabel='Dad is just up the trail…';
 import('./dad/camp-reading.mjs?rev=camp-audio1').then(m=>m.campReading({scene,onStatus:label=>{dadLabel=label;}})).then(a=>{
  dad=a;dadButton.disabled=false;coffeeButton.hidden=false;
  coffeeButton.onclick=()=>{
   if(!dad.startCoffee(dadTime))return;
   void music.arm();chapter.hidden=false;sound.hidden=false;
   coffeeButton.disabled=true;coffeeButton.textContent='Evening in progress';
   followingDad=true;firstDadFrame=true;dadButton.textContent='Free view';
  };
  chapter.onchange=()=>{
   if(!chapter.value)return;
   const dest=chapter.value;chapter.value='';
   if(!dad.jump(dadTime,dest))return;
   music.sync(false,0);sndOffset=null;void music.arm();
   coffeeButton.disabled=true;coffeeButton.textContent='Evening in progress';
   followingDad=true;firstDadFrame=true;dadButton.textContent='Free view';
  };
  sound.onclick=()=>{const mute=music.toggle();sound.textContent=mute?'Guitar sound off':'Guitar sound on';sound.setAttribute('aria-pressed',String(!mute));};
  if(!arrivedWithDad){dadTime=hatView?dad.marks.hatStart-.22:dad.marks.readStart;dad.tick(dadTime);}
  dadButton.onclick=()=>{followingDad=!followingDad;firstDadFrame=true;dadButton.textContent=followingDad?'Free view':'Watch Dad';};
  if(followingDad)dadButton.textContent='Free view';
 }).catch(e=>{dadLabel='Dad’s animation did not load. Refresh to try again.';console.warn(e);});
}
const dadEye=V(),dadLook=V(),desiredEye=V(),desiredLook=V();let readingStored=false;
let sndOffset=null;
function frameDad(dt){
 if(!dad)return;
 const heard=music.playhead();
 dadTime=heard!==null&&sndOffset!==null?sndOffset+heard:dadTime+dt;
 dadVisitor.x=x;dadVisitor.z=z;
 dad.tick(dadTime,dadVisitor);
 if(dad.state.phase==='reading'&&coffeeButton.textContent==='Dad: Make coffee')coffeeButton.disabled=false;
 const evening=dad.state.phase.startsWith('evening-');
 if(evening)setLateLight(dad.state.night);
 music.sync(dad.state.musicAge>=0,dad.state.musicAge);
 if(heard===null&&music.playhead()!==null)sndOffset=dadTime-dad.state.musicAge;
 else if(music.playhead()===null)sndOffset=null;
 credit.hidden=dad.state.phase!=='evening-guitar';
 if(dad.state.phase==='evening-night'&&coffeeButton.textContent!=='Evening complete')coffeeButton.textContent='Evening complete';
 if(dadSpeech.textContent!==dad.state.subtitle){
  dadSpeech.textContent=dad.state.subtitle;dadSpeech.hidden=!dad.state.subtitle;
 }
 if(!readingStored&&dad.state.phase==='reading'&&!yanTest){
  readingStored=true;try{sessionStorage.setItem('cecil-at-fire','reading1');}catch{}
 }
 if(!followingDad)return;
 const p=dad.actor.position,a=dad.actor.rotation.y;
 const xSide=Math.cos(a),zSide=-Math.sin(a),near=dad.state.phase==='reading'||dad.state.phase==='open-book'||dad.state.phase==='sit'||['evening-read','evening-sip','evening-eat','evening-guitar','evening-night','evening-sit-guitar'].includes(dad.state.phase);
 const washing=dad.state.phase==='evening-wash',hanging=dad.state.phase==='hang-hat';
 const cooking=['coffee-setup','coffee-brew','coffee-ready','evening-pour','evening-cook'].includes(dad.state.phase);
 if(hanging)desiredEye.set(-.21,ground(-.21,4.38)+1.57,4.38);
 else if(cooking)desiredEye.set(2.91,ground(2.91,6.98)+1.70,6.98);
 else if(washing)desiredEye.set(2.40,ground(2.40,6.95)+1.32,6.95);
 else if(dad.state.phase==='coffee-fetch'||dad.state.phase==='evening-fetch-skillet'||dad.state.phase==='evening-stow-dishes'||
         ((['coffee-carry','coffee-to-tent','evening-to-tent-dinner','evening-carry-skillet','evening-to-tent-dishes','evening-carry-guitar'].includes(dad.state.phase))&&p.x<-3.52)){
  // Stay outside the open flap while Dad crosses the tent threshold.
  desiredEye.set(-2.80,ground(-2.80,4.48)+1.57,4.48);
 }else if(dad.state.phase==='coffee-carry')desiredEye.set(p.x-.05,p.y+1.55,p.z+2.23);
 else if(dad.state.phase.startsWith('evening-')&&!near)desiredEye.set(p.x+.22,p.y+1.66,p.z+2.29);
 else if(near)desiredEye.set(1.93,ground(1.93,6.85)+1.56,6.85);
 else if(dad.state.phase==='arrive'&&dadTime<7)desiredEye.set(p.x-.70,p.y+1.73,p.z-2.65);
 else desiredEye.set(p.x+xSide*2.12-Math.sin(a)*1.48,p.y+1.84,p.z+zSide*2.12-Math.cos(a)*1.48);
 desiredLook.set(p.x-(cooking?.29:0),p.y+(hanging?1.31:cooking?.78:washing?.57:near?1.03:1.05),p.z+(cooking?.13:0));
 if(firstDadFrame){dadEye.copy(desiredEye);dadLook.copy(desiredLook);firstDadFrame=false;}
 const k=1-Math.exp(-5*dt);dadEye.lerp(desiredEye,k);dadLook.lerp(desiredLook,k);
 cam.position.copy(dadEye);cam.lookAt(dadLook);
}

const home=view=>{stopFollowing();yanPlayer?.reset();dadButton.textContent='Watch Dad';({x,z,yaw,pitch}=VIEWS[view]);steer(yaw,0,0,0,false);jx=jy=0;nub.style.transform='';};
$('#overlook').onclick=()=>home('overlook');$('#camp').onclick=()=>home('camp');$('#trail').onclick=()=>home('trail');
const transfer=$('#lakeTransfer');
let leaving=false;
function warmLake(){
 if(document.querySelector('link[data-lake-prefetch]'))return;
 const lake=new URL(yanTrail);
 const start=(href,as)=>{
  const link=document.createElement('link');
  link.rel='prefetch';link.as=as;link.href=href;link.fetchPriority='low';
  link.dataset.lakePrefetch='';document.head.append(link);
 };
 start(lake.href,'document');
 for(const [path,as] of [
  ['forest-ring-v1.webp','image'],['cliff-v14.jpg','image'],
  ['overnight-photo-water.js?rev=forest1','script']
 ])start(new URL(path,lake).href,as);
}
function enterStaceyLake(){
 if(leaving)return;
 leaving=true;keys.clear();jx=jy=0;transfer.hidden=false;
 requestAnimationFrame(()=>requestAnimationFrame(()=>location.assign(yanTrail)));
}
addEventListener('pageshow',e=>{if(e.persisted){leaving=false;transfer.hidden=true;home('trail');}});
function setZoom(n){zoom=Math.max(.68,Math.min(3.3,n));cam.fov=64/zoom;cam.updateProjectionMatrix();$('#zoomReset').textContent=Math.round(zoom*100)+'%';}
$('#zoomOut').onclick=()=>setZoom(zoom/1.22);$('#zoomIn').onclick=()=>setZoom(zoom*1.22);$('#zoomReset').onclick=()=>setZoom(1);
$('#clean').onclick=()=>{const hidden=$('#hud').classList.toggle('clean');$('#clean').textContent=hidden?'Show controls':'Hide controls';$('#clean').setAttribute('aria-pressed',String(hidden));};
function stickAt(e){const r=stick.getBoundingClientRect(),cap=r.width*.32,dx=(e.clientX-r.left-r.width*.5)/cap,dy=(e.clientY-r.top-r.height*.5)/cap,n=Math.max(1,Math.hypot(dx,dy));jx=dx/n;jy=-dy/n;nub.style.transform=`translate(${jx*cap}px,${-jy*cap}px)`;}
stick.onpointerdown=e=>{stopFollowing();dadButton.textContent='Watch Dad';if(id!==null)return;id=e.pointerId;steer(yaw,0,0,0,false);stick.setPointerCapture(id);stickAt(e);};
stick.onpointermove=e=>{if(e.pointerId===id)stickAt(e);};
stick.onpointerup=stick.onpointercancel=stick.onlostpointercapture=e=>{if(e.pointerId!==id)return;id=null;jx=jy=0;steer(yaw,0,0,0,false);nub.style.transform='';};
const fingers=new Map();
canvas.onpointerdown=e=>{stopFollowing();dadButton.textContent='Watch Dad';fingers.set(e.pointerId,[e.clientX,e.clientY]);canvas.setPointerCapture(e.pointerId);};
const pinch=()=>{let[a,b]=fingers.values();return b?Math.hypot(a[0]-b[0],a[1]-b[1]):0;};
canvas.onpointermove=e=>{const old=fingers.get(e.pointerId);if(!old)return;const gap=pinch();fingers.set(e.pointerId,[e.clientX,e.clientY]);if(gap>8){setZoom(zoom*pinch()/gap);return;}yaw-=(e.clientX-old[0])*.0046;pitch=Math.max(-1.23,Math.min(1.14,pitch-(e.clientY-old[1])*.0038));};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>fingers.delete(e.pointerId);
canvas.addEventListener('wheel',e=>{e.preventDefault();setZoom(zoom*Math.exp(-e.deltaY*.0019));},{passive:false});
addEventListener('keydown',e=>{if(yanTest&&e.target?.closest?.('input,select,textarea,[contenteditable]'))return;const k=e.key.toLowerCase();keys.add(k);if(['w','a','s','d','arrowup','arrowleft','arrowdown','arrowright'].includes(k)){stopFollowing();dadButton.textContent='Watch Dad';}if(k.startsWith('arrow'))e.preventDefault();});
addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
addEventListener('blur',()=>{keys.clear();jx=jy=0;id=null;fingers.clear();steer(yaw,0,0,0,false);nub.style.transform='';});
addEventListener('resize',()=>{cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});
let last=performance.now(),frames=0,clock=0,walkPhase=0;
function frame(time){
 const dt=Math.min(.05,(time-last)*.001);last=time;
 let f=Number(keys.has('w')||keys.has('arrowup'))-Number(keys.has('s')||keys.has('arrowdown'));
 let s=Number(keys.has('d')||keys.has('arrowright'))-Number(keys.has('a')||keys.has('arrowleft'));
 const dir=steer(yaw,jx,jy,dt);if(dir){yaw=dir.yaw;f=dir.forward;s=0;}
 const v=(keys.has('shift')?2.65:1.58)*dt/Math.max(1,Math.hypot(f,s));
 const dx=(Math.cos(yaw)*s-Math.sin(yaw)*f)*v,dz=(-Math.sin(yaw)*s-Math.cos(yaw)*f)*v;
 const oldX=x,oldZ=z;
 if(walkable(x+dx,z))x+=dx;if(walkable(x,z+dz))z+=dz;
 const moved=Math.hypot(x-oldX,z-oldZ);walkPhase+=moved*7;
 if(moved>.001&&shouldPrefetchLake(x,z))warmLake();
 if(moved>.001&&crossedLakeGate(oldX,oldZ,x,z))enterStaceyLake();
 cam.position.set(x,ground(x,z)+1.65+(moved>.0005?.010*Math.sin(walkPhase):0),z);cam.rotation.order='YXZ';cam.rotation.set(pitch,yaw,0);

 frameDad(dt);
 const audioView=yanPlayer?.step({x,z,yaw,pitch,dx:x-oldX,dz:z-oldZ,dt,camera:cam,followingDad})??cam;
 campAudio.step(audioView,{night:dad?.state.night,coffeeAge:dad?.state.coffeeAge,skilletAge:dad?.state.skilletAge,music:music.playhead()!==null});flicker(time*.001,cam);renderer.render(scene,cam);
 frames++;clock+=dt;if(clock>.85){const fps=Math.round(frames/clock);$('#status').textContent=(dadLabel?dadLabel+' · ':'Joystick to turn and walk · Drag to look · ')+fps+' FPS';frames=0;clock=0;}
 requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
