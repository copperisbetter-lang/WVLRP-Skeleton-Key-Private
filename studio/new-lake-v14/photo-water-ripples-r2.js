
/* New Lake V14: independent hosted cliff photograph; approved V13 background and real water preserved. */
export function installPhoto(T,scene,terrain,L,report){
 const N=L.N,S=L.cliffStart,E=L.cliffEnd,span=E-S,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
 const mod=(x,n)=>((x%n)+n)%n;
 const trace=(u,p)=>{for(let i=1;i<p.length;i++)if(u<=p[i][0]){let a=p[i-1],b=p[i];return a[1]+(b[1]-a[1])*clamp((u-a[0])/(b[0]-a[0]),0,1)}return p.at(-1)[1]};
 const bearing=i=>{let k=mod(i-S,N);return k<=span?.035+.365*k/span:.40+.60*(k-span)/(N-span)};
 const weight=i=>i>=S&&i<=E?smooth((Math.min(i-S,E-i)-10)/7):0;
 // Traces for the NEW 1774x887 image, not the previous photo. Y is measured from the top.
 const waterline=u=>trace(u,[[0,.573],[.15,.574],[.28,.567],[.43,.554],[.60,.549],[.80,.547],[1,.557]]);
 const rocktop=u=>trace(u,[[0,.17],[.10,.17],[.20,.24],[.30,.32],[.36,.36],[.43,.45]]);
 const uniforms={lakePhoto:{value:new T.Texture()},photoReady:{value:0},photoTime:{value:0},above:{value:1},forestReflection:{value:new T.Texture()},forestReady:{value:0}};
 // V14 cliff-only texture. Use cumulative real shoreline metres and measured surface distances,
 // rather than stretching a narrow photo strip across the entire cliff.
 const arc=[0];for(let i=S+1;i<=E;i++)arc.push(arc.at(-1)+Math.hypot(L.shore[i][0]-L.shore[i-1][0],L.shore[i][1]-L.shore[i-1][1]));
 const arcLength=arc.at(-1), uv=[],weights=[];
 const toe=u=>trace(u,[[0,.725],[.15,.722],[.35,.719],[.55,.713],[.75,.711],[1,.710]]);
 const skyline=u=>trace(u,[[0,.02],[.12,.02],[.24,.09],[.36,.16],[.48,.22],[.60,.30],[.72,.30],[.84,.30],[1,.32]]);
 for(let i=0;i<N;i++){
  const r=L.rings[i],inside=i>=S&&i<=E,k=clamp(i-S,0,span),u=.015+.97*arc[k]/arcLength;
  const d=[0,0,0,0,0,0];for(let j=6;j<r.length;j++)d.push(d.at(-1)+Math.hypot(r[j][0]-r[j-1][0],r[j][1]-r[j-1][1],r[j][2]-r[j-1][2]));
  const bottom=toe(u),top=skyline(u)+.045,scale=Math.min(.014,(bottom-top)/Math.max(1,d.at(-1)));
  const w=inside?smooth(Math.min(i-S,E-i)/4):0;
  for(let j=0;j<r.length;j++){uv.push(u,1-(bottom-Math.max(0,d[j]||0)*scale));weights.push(j>=5?w:0)}
 }
 report.cliffArcMetres=arcLength;
 terrain.geometry.setAttribute('photoUV',new T.Float32BufferAttribute(uv,2));terrain.geometry.setAttribute('photoWeight',new T.Float32BufferAttribute(weights,1));
 const prev=terrain.material.onBeforeCompile;
 terrain.material.onBeforeCompile=s=>{prev?.(s);Object.assign(s.uniforms,uniforms);
 s.vertexShader='attribute vec2 photoUV; attribute float photoWeight; varying vec2 vPhotoUV; varying float vPhotoWeight;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPhotoUV=photoUV;vPhotoWeight=photoWeight;');
 s.fragmentShader='uniform sampler2D lakePhoto;uniform float photoReady,above;varying vec2 vPhotoUV;varying float vPhotoWeight;\n'+s.fragmentShader.replace('#include <opaque_fragment>','if(photoReady*above*vPhotoWeight>0.001){vec3 px=texture2D(lakePhoto,vPhotoUV).rgb;outgoingLight=mix(outgoingLight,px,vPhotoWeight);}\n#include <opaque_fragment>')};

 // Fixed circular scenery independent of the irregular terrain. Equal angular and vertical intervals.
 // The original image has incompatible left/right edges; use its forest-only band in six
 // mirrored sectors. The rock face stays on the physical cliff, not the backdrop.
 const R=220,H=110,lowY=-8,highY=lowY+H,segments=384;
 const p=[],coords=[],idx=[];
 for(let i=0;i<=segments;i++){
  const a=2*Math.PI*i/segments,phase=(i/segments)*6,k=Math.floor(phase),f=phase-k;
  const u=.455+.535*(k%2===0?f:1-f);
  for(let j=0;j<2;j++){p.push(R*Math.cos(a),j?highY:lowY,R*Math.sin(a));coords.push(u,j?1:1-.535)}
 }
 for(let i=0;i<segments;i++){let a=2*i,b=a+2;idx.push(a,b,a+1,b,b+1,a+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(coords,2));g.setIndex(idx);
 const mat=new T.MeshBasicMaterial({side:T.DoubleSide,fog:false,toneMapped:false,transparent:true,depthWrite:false,alphaTest:.012});
 mat.onBeforeCompile=s=>{
  s.vertexShader='varying float backdropY;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbackdropY=position.y;');
  s.fragmentShader='varying float backdropY;\n'+s.fragmentShader.replace('#include <opaque_fragment>','diffuseColor.a*=1.-smoothstep(77.,102.,backdropY);\n#include <opaque_fragment>');
 };
 const ring=new T.Mesh(g,mat);ring.name='V13 uniform radius forest backdrop';ring.visible=false;ring.renderOrder=0;scene.add(ring);
 // Non-playable scenery apron closes the visual gap outside the actual terrain boundary.
 const ap=[],ai=[];
 for(let i=0;i<=N;i++){let k=i%N,a=k/N*Math.PI*2,crest=L.rings[k].at(-1);
  ap.push(crest[0],crest[1]-.12,crest[2],R*Math.cos(a),-5,R*Math.sin(a));
  if(i<N){let q=2*i;ai.push(q,q+2,q+1,q+2,q+3,q+1)}
 }
 const ag=new T.BufferGeometry();ag.setAttribute('position',new T.Float32BufferAttribute(ap,3));ag.setIndex(ai);ag.computeVertexNormals();
 const apron=new T.Mesh(ag,new T.MeshStandardMaterial({color:0x405636,roughness:1,side:T.DoubleSide}));apron.name='non-colliding visual apron';apron.visible=false;scene.add(apron);
 report.backdropRadius=R;report.backdropHeight=H;report.forestSectors=6;
 let ready=false,cliffReady=false,enabled=true,submerged=false,old=null,oldRing=null;
 function sync(){uniforms.photoReady.value=cliffReady&&enabled?1:0;uniforms.above.value=submerged?0:1;ring.visible=apron.visible=ready&&enabled&&!submerged;uniforms.forestReady.value=ring.visible?1:0}
 report.setVisible=v=>{enabled=v;sync()};report.setSubmerged=v=>{submerged=v;sync()};report.state='restoring new panorama';
 function texture(c){let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t}
 async function load(blob){
  const bmp=await createImageBitmap(blob);if(bmp.width!==1774||bmp.height!==887){bmp.close();throw Error('Select new 1774 × 887 cliffside panorama, not the old photo')}
  const c=document.createElement('canvas');c.width=bmp.width;c.height=bmp.height;c.getContext('2d').drawImage(bmp,0,0);bmp.close();
  // Preserve the original cached panorama (also used by rocks). Mask a separate texture.
  const cut=document.createElement('canvas');cut.width=c.width;cut.height=c.height;
  const ctx=cut.getContext('2d',{willReadFrequently:true});ctx.drawImage(c,0,0);
  const im=ctx.getImageData(0,0,cut.width,cut.height),a=im.data,w=cut.width,h=cut.height;
  // Top-connected sky/white clouds only, never chroma-key the whole forest.
  // A sustained run of darker or green/brown pixels locates the ridgeline.
  function skyPixel(x,y){const i=4*(y*w+x),r=a[i],g=a[i+1],b=a[i+2],hi=Math.max(r,g,b),lo=Math.min(r,g,b);
    return (b>=r+8&&b>=g-2&&g>=r-5&&hi>105)||(lo>150&&hi-lo<55&&b>=r-15);
  }
  const edge=new Int16Array(w);const limit=Math.floor(h*.535);
  for(let x=0;x<w;x++){let run=0,found=limit;
    for(let y=0;y<limit;y++){if(skyPixel(x,y))run=0;else if(++run>=5){found=Math.max(0,y-4);break}}
    edge[x]=found;
  }
  // Retain fine canopy silhouette but remove isolated one-pixel edge spikes.
  const raw=edge.slice();for(let x=0;x<w;x++){const v=[raw[Math.max(0,x-1)],raw[x],raw[Math.min(w-1,x+1)]].sort((a,b)=>a-b);edge[x]=v[1]}
  for(let x=0;x<w;x++)for(let y=0;y<Math.min(h,edge[x]+2);y++){const i=4*(y*w+x);a[i+3]=Math.round(255*Math.max(0,Math.min(1,(y-edge[x]+.5)/2)));}
  ctx.putImageData(im,0,0);report.skyRemoved=true;report.skylineMin=Math.min(...edge);report.skylineMax=Math.max(...edge);
  oldRing?.dispose();oldRing=texture(cut);mat.map=oldRing;mat.needsUpdate=true;uniforms.forestReflection.value=oldRing;
  report.onPhoto?.(c);ready=true;status();report.width=c.width;report.height=c.height;sync()
 }
 function status(){report.state=(ready?'V13 forest · sky cut':'restoring V13 forest')+' · '+(cliffReady?'new cliff loaded':'loading new cliff')+' · real water'}
 async function loadCliff(){
  const response=await fetch(new URL('./cliff-v14.jpg',import.meta.url));if(!response.ok)throw Error('cliff image HTTP '+response.status);
  const bmp=await createImageBitmap(await response.blob());
  if(bmp.width!==1774||bmp.height!==887){bmp.close();throw Error('cliff image dimensions mismatch')}
  const c=document.createElement('canvas');c.width=bmp.width;c.height=bmp.height;c.getContext('2d').drawImage(bmp,0,0);bmp.close();
  old?.dispose();old=texture(c);uniforms.lakePhoto.value=old;cliffReady=true;report.cliffWidth=c.width;report.cliffHeight=c.height;status();sync();
 }
 loadCliff().catch(e=>{report.state='cliff load error: '+e.message;console.error(e)});
 function db(){return new Promise((resolve,reject)=>{let q=indexedDB.open('wild-new-lake-v6',1);q.onupgradeneeded=()=>{if(!q.result.objectStoreNames.contains('assets'))q.result.createObjectStore('assets')};q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)})}
 async function store(blob){let d=await db();await new Promise((resolve,reject)=>{let t=d.transaction('assets','readwrite');t.objectStore('assets').put(blob,'panorama');t.oncomplete=resolve;t.onerror=()=>reject(t.error)});d.close()}
 async function restore(){let d=await db();let b=await new Promise((resolve,reject)=>{let q=d.transaction('assets').objectStore('assets').get('panorama');q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)});d.close();if(b)await load(b);else report.state='no cached panorama — LOAD PHOTO'}
 document.getElementById('photoFile').onchange=async e=>{let b=e.target.files?.[0];if(!b)return;try{await load(b);await store(b)}catch(e){report.state='photo: '+e.message}};
 restore().catch(e=>{report.state='cache: '+e.message});
 return {uniforms,weight:()=>0,bearing,waterline,report};
}

export function lakeSurface(T,L,photo){
 // Use the actual terrain cross-section: depth is sampled at matching ring vertices,
 // with no new scene objects or extra reflection render pass.
 const p=[],depth=[],idx=[],N=L.N,M=6;
 for(let i=0;i<=N;i++){
  const ring=L.rings[i%N];
  for(let j=0;j<M;j++){const q=ring[j];p.push(q[0],.012,q[2]);depth.push(Math.max(0,-q[1]));}
 }
 for(let i=0;i<N;i++)for(let j=0;j<M-1;j++){
  const a=i*M+j,b=a+M;
  if(j===0)idx.push(a,b+1,a+1);else idx.push(a,b,b+1,a,b+1,a+1);
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));
 g.setAttribute('waterDepth',new T.Float32BufferAttribute(depth,1));g.setIndex(idx);
 const m=new T.ShaderMaterial({
  uniforms:{...photo.uniforms,deep:{value:new T.Color(0x304f40)},shallow:{value:new T.Color(0x827f63)},sunDir:{value:new T.Vector3(-100,160,95).normalize()}},
  vertexShader:`attribute float waterDepth;
  varying vec3 wp;varying float vDepth;
  void main(){wp=(modelMatrix*vec4(position,1.)).xyz;vDepth=waterDepth;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform float photoTime,above,forestReady;
  uniform sampler2D forestReflection;
  uniform vec3 deep,shallow,sunDir;
  varying vec3 wp;varying float vDepth;
  void main(){
   float t=photoTime;
   vec2 q=wp.xz;
   // World-space waves with slow spatial changes in wind direction and strength.
   vec2 gust=vec2(sin(dot(q,vec2(.083,.127))-t*.21),sin(dot(q,vec2(-.143,.071))+t*.17));
   vec2 p=q+gust*.53+vec2(sin(dot(q,vec2(.39,-.28))+t*.36),sin(dot(q,vec2(.21,.47))-t*.29))*.10;
   // Suppress wavelengths smaller than the pixel footprint.
   float footprint=max(length(dFdx(q)),length(dFdy(q)));
   float f0=1.-smoothstep(.45,1.6,footprint*8.);
   float f1=1.-smoothstep(.45,1.6,footprint*18.);
   float f2=1.-smoothstep(.45,1.6,footprint*34.);
   vec2 slope=f0*(.030*vec2(.94,.34)*cos(dot(p,vec2(7.5,2.7))-t*4.6)+.022*vec2(.42,.91)*cos(dot(p,vec2(3.7,8.0))-t*5.1+1.8));
   slope+=f1*(.042*vec2(.86,.51)*cos(dot(p,vec2(15.3,9.1))-t*7.4)+.026*vec2(.99,-.15)*cos(dot(p,vec2(19.2,-2.9))-t*8.1+2.3));
   slope+=f2*(.025*vec2(.65,.76)*cos(dot(p,vec2(20.5,24.0))-t*10.5+3.2)+.021*vec2(.25,.97)*cos(dot(p,vec2(8.6,33.4))-t*11.2));
   slope*=.55+.65*(.5+.5*gust.x*gust.y);
   vec3 n=normalize(vec3(-slope.x,1.,-slope.y));
   vec3 v=normalize(cameraPosition-wp);
   float d=max(0.,vDepth);
   float depthMix=1.-exp(-d*.48);
   vec3 body=mix(shallow,deep,depthMix);
   float facing=clamp(abs(dot(n,v)),0.,1.);
   float fresnel=.022+.978*pow(1.-facing,5.);
   vec3 r=reflect(-v,n);
   // Analytic sky/wooded horizon approximation, not a second scene render.
   vec3 horizon=vec3(.18,.24,.19),sky=vec3(.37,.55,.72);
   vec3 reflected=mix(horizon,sky,smoothstep(.02,.48,r.y));
   // Sample the existing photo ring along the reflected ray; no additional render pass.
   if(forestReady>.5&&r.y>-.035&&r.y<.60){
    vec2 h=r.xz;
    float A=max(dot(h,h),.0001),B=dot(q,h),C=dot(q,q)-220.*220.;
    float travel=(-B+sqrt(max(0.,B*B-A*C)))/A;
    vec2 hit=q+travel*h;
    float y=wp.y+travel*r.y;
    float sector=fract(atan(hit.y,hit.x)/6.28318530718)*6.;
    float u=.455+.535*(1.-abs(mod(sector,2.)-1.));
    float vTex=.465+.535*clamp((y+8.)/110.,0.,1.);
    vec4 forest=texture2D(forestReflection,vec2(u,vTex));
    float mask=forest.a*(1.-smoothstep(77.,102.,y))*smoothstep(-8.,-5.,y);
    reflected=mix(reflected,forest.rgb,mask*.85);
   }
   float spec=pow(max(0.,dot(r,sunDir)),80.)*.12;
   float nearEdge=smoothstep(0.,.22,d);
   vec3 col=mix(body,reflected,fresnel*.96)+spec*nearEdge;
   float opacity=(1.-exp(-d*.85))*0.82;
   opacity=mix(opacity,.91,fresnel*.82)*nearEdge;
   if(above<.5){col=mix(body,vec3(.17,.25,.24),facing*.42);opacity=mix(.22,.79,depthMix)*nearEdge;}
   gl_FragColor=vec4(max(col,vec3(0.)),opacity);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`,extensions:{derivatives:true},transparent:true,depthWrite:false,side:T.DoubleSide
 });
 return {geometry:g,material:m};
}
