
/* V14 R3 isolated real planar reflection and shallow freshwater shader. */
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
 let ready=false,cliffReady=false,enabled=true,submerged=false,old=null,oldRing=null,forestSource='loading',manualVersion=0;
 function sync(){uniforms.photoReady.value=cliffReady&&enabled?1:0;uniforms.above.value=submerged?0:1;ring.visible=apron.visible=ready&&enabled&&!submerged;uniforms.forestReady.value=ring.visible?1:0}
 report.setVisible=v=>{enabled=v;sync()};report.setSubmerged=v=>{submerged=v;sync()};report.state='restoring new panorama';
 function texture(c){let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t}
 async function load(blob,source='original panorama',version=manualVersion){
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
  if(version!==manualVersion)return;forestSource=source;report.forestSource=source;oldRing?.dispose();oldRing=texture(cut);mat.map=oldRing;mat.needsUpdate=true;uniforms.forestReflection.value=oldRing;
  report.onPhoto?.(c);ready=true;status();report.width=c.width;report.height=c.height;sync()
 }
 function status(){report.state=(ready?'360 forest · '+forestSource+' · sky cut':'loading 360 forest')+' · '+(cliffReady?'new cliff loaded':'loading new cliff')+' · real water'}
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
 async function restore(){const version=manualVersion;try{let d=await db();let b=await new Promise((resolve,reject)=>{let q=d.transaction('assets').objectStore('assets').get('panorama');q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)});d.close();if(b){await load(b,'original cached panorama',version);return;}}catch(e){console.warn('Original panorama cache unavailable',e);}if(version!==manualVersion)return;const response=await fetch(new URL('./cliff-v14.jpg',import.meta.url));if(!response.ok)throw Error('Hosted forest fallback HTTP '+response.status);await load(await response.blob(),'hosted cliff-photo fallback',version);}
 document.getElementById('photoFile').onchange=async e=>{let b=e.target.files?.[0];if(!b)return;try{const version=++manualVersion;await load(b,'original selected panorama',version);try{await store(b)}catch(e){console.warn('Photo cache unavailable',e)}}catch(e){report.state='photo: '+e.message}};
 restore().catch(e=>{if(!ready)report.state='360 load error: '+e.message;console.error(e)});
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
  uniforms:{...photo.uniforms,deep:{value:new T.Color(0x304f40)},shallow:{value:new T.Color(0x827f63)},sunDir:{value:new T.Vector3(-100,160,95).normalize()},reflectionMap:{value:new T.Texture()},reflectionVP:{value:new T.Matrix4()},reflectionReady:{value:0}},
  vertexShader:`attribute float waterDepth;
  varying vec3 wp;varying float vDepth;
  void main(){wp=(modelMatrix*vec4(position,1.)).xyz;vDepth=waterDepth;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform float photoTime,above,forestReady;
  uniform sampler2D forestReflection,reflectionMap;
  uniform mat4 reflectionVP;
  uniform float reflectionReady;
  uniform vec3 deep,shallow,sunDir;
  varying vec3 wp;varying float vDepth;
  void main(){
   float t=photoTime;
   vec2 q=wp.xz;
   float d=max(0.,vDepth);
   vec3 v=normalize(cameraPosition-wp);
   // Wave slopes at several physical scales with spatially varying phase and amplitude.
   vec2 gust=vec2(sin(dot(q,vec2(.091,.137))-t*.18),sin(dot(q,vec2(-.13,.081))+t*.23));
   vec2 p=q+gust*.85;
   float footprint=max(length(dFdx(q)),length(dFdy(q)));
   float a=1.-smoothstep(.5,2.5,footprint*3.4);
   float b=1.-smoothstep(.5,2.5,footprint*9.);
   float c=1.-smoothstep(.5,2.5,footprint*21.);
   vec2 slope=a*(.055*vec2(.95,.31)*cos(dot(p,vec2(2.9,1.0))-t*2.7)+.036*vec2(.6,.8)*cos(dot(p,vec2(2.0,2.7))-t*3.1+1.6));
   slope+=b*(.045*vec2(.9,.43)*cos(dot(p,vec2(7.8,3.8))-t*4.8)+.031*vec2(.38,.92)*cos(dot(p,vec2(3.4,8.4))-t*5.2));
   slope+=c*(.027*vec2(.96,-.28)*cos(dot(p,vec2(19.,-5.5))-t*8.9)+.019*vec2(.55,.83)*cos(dot(p,vec2(11.,17.))-t*9.1));
   slope*=.65+.55*(.5+.5*gust.x*gust.y);
   slope*=mix(.35,1.,smoothstep(0.,.65,d));
   vec3 n=normalize(vec3(-slope.x,1.,-slope.y));
   float facing=clamp(abs(dot(n,v)),0.,1.);
   float fresnel=.022+.978*pow(1.-facing,5.);
   vec3 ray=reflect(-v,n);
   vec3 reflected=mix(vec3(.18,.25,.21),vec3(.39,.57,.76),smoothstep(.0,.65,ray.y));
   if(reflectionReady>.5&&above>.5){
    // Project onto the exact stored mirror-camera image. Move sampling point by
    // the local normal slope, not by a tiled ripple image.
    vec4 h=reflectionVP*vec4(wp+vec3(slope.x,0.,slope.y)*clamp(length(cameraPosition-wp)*.23,.25,8.),1.);
    vec2 uv=h.xy/max(h.w,.0001)*.5+.5;
    vec2 border=min(uv,1.-uv);
    float valid=step(.0001,h.w)*smoothstep(0.,.045,min(border.x,border.y));
    vec3 actual=texture2D(reflectionMap,clamp(uv,vec2(.002),vec2(.998))).rgb;
    reflected=mix(reflected,actual,valid);
   }
   // Beer-Lambert-style depth attenuation; clear near shore and green at depth.
   float optical=d/max(.35,facing);
   float depthMix=1.-exp(-d*.42);
   vec3 body=mix(vec3(.22,.26,.17),vec3(.035,.105,.075),depthMix);
   float reflectWeight=clamp(fresnel*.97+.095*smoothstep(.15,1.8,d),0.,.98);
   float sun=pow(max(0.,dot(ray,sunDir)),160.)*.42;
   // Moving shallow swash highlight, tapered by actual terrain depth.
   float phase=dot(q,vec2(.63,.42))-t*1.7+gust.x*.65;
   float sw=(d-(.075+.045*sin(phase)))/.046;
   float swash=exp(-sw*sw)*.028;
   float edge=smoothstep(0.,.085,d);
   vec3 col=mix(body,reflected,reflectWeight)+sun*edge+swash;
   float opacity=mix((1.-exp(-optical*.48))*.91,.97,reflectWeight)*edge;
   if(above<.5){col=mix(body,vec3(.12,.23,.18),facing*.4);opacity=mix(.15,.78,depthMix)*edge;}
   gl_FragColor=vec4(max(col,vec3(0.)),opacity);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`,extensions:{derivatives:true},transparent:true,depthWrite:false,side:T.DoubleSide
 });
 return {geometry:g,material:m};
}

// Low-resolution mirror camera. Only the candidate viewer calls this function.
// Render the actual above-water scene, not an invented panorama or tiled normal map.
export function installLakeReflection(T,renderer,scene,camera,water,caveWater,sky,enabled=true){
 const uniforms=water.material.uniforms;
 const mirror=new T.PerspectiveCamera(),normal=new T.Vector3(0,1,0);
 const plane=new T.Plane(normal,-.012),viewPlane=new T.Plane();
 const clip=new T.Vector4(),q=new T.Vector4(),direction=new T.Vector3(),up=new T.Vector3();
 const savedSky=new T.Vector3(),cameraPos=new T.Vector3(),look=new T.Vector3();
 const target=new T.WebGLRenderTarget(1,1,{minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:true,stencilBuffer:false});
 target.texture.generateMipmaps=false;target.texture.colorSpace=T.NoColorSpace;
 uniforms.reflectionMap.value=target.texture;
 let last=-Infinity,mode=enabled,interval=66,ema=16,failed=false;
 const stats={enabled:mode,frames:0,width:0,height:0,intervalMs:interval,error:null};
 function resize(){
  const width=Math.min(400,Math.max(128,Math.round(innerWidth*.43)));
  const height=Math.min(512,Math.max(128,Math.round(innerHeight*.43)));
  if(width!==stats.width||height!==stats.height){target.setSize(width,height);stats.width=width;stats.height=height;last=-Infinity;uniforms.reflectionReady.value=0;}
 }
 function setEnabled(v){mode=!!v&&!failed;stats.enabled=mode;last=-Infinity;uniforms.reflectionReady.value=0;}
 function render(now,dt){
  if(!mode||!sky.visible||camera.position.y<=.065){uniforms.reflectionReady.value=0;last=-Infinity;return;}
  ema=ema*.96+Math.min(100,dt*1000)*.04;
  interval=ema>28?150:ema>20?100:66;stats.intervalMs=interval;
  resize();
  if(now-last<interval)return;
  camera.updateMatrixWorld();camera.getWorldPosition(cameraPos);camera.getWorldDirection(direction);
  up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(normal);
  mirror.position.copy(cameraPos);mirror.position.y=.024-cameraPos.y;
  direction.reflect(normal);look.copy(mirror.position).add(direction);mirror.up.copy(up);mirror.lookAt(look);
  mirror.near=camera.near;mirror.far=camera.far;mirror.projectionMatrix.copy(camera.projectionMatrix);
  mirror.updateMatrixWorld();
  // Oblique near clip: retain above-water geometry, not the lake bottom.
  viewPlane.copy(plane).applyMatrix4(mirror.matrixWorldInverse);
  clip.set(viewPlane.normal.x,viewPlane.normal.y,viewPlane.normal.z,viewPlane.constant);
  const e=mirror.projectionMatrix.elements;
  q.set((Math.sign(clip.x)+e[8])/e[0],(Math.sign(clip.y)+e[9])/e[5],-1,(1+e[10])/e[14]);
  const denom=clip.dot(q);if(Math.abs(denom)<1e-5)return;
  clip.multiplyScalar(2/denom);e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1-.001;e[14]=clip.w;
  mirror.projectionMatrixInverse.copy(mirror.projectionMatrix).invert();
  const previousTarget=renderer.getRenderTarget(),previousWater=water.visible,previousCave=caveWater.visible,previousXR=renderer.xr.enabled,previousShadow=renderer.shadowMap.autoUpdate;
  savedSky.copy(sky.position);
  try{
   water.visible=false;caveWater.visible=false;sky.position.copy(mirror.position);renderer.xr.enabled=false;renderer.shadowMap.autoUpdate=false;
   renderer.setRenderTarget(target);renderer.clear();renderer.render(scene,mirror);
   uniforms.reflectionVP.value.multiplyMatrices(mirror.projectionMatrix,mirror.matrixWorldInverse);
   uniforms.reflectionReady.value=1;last=now;stats.frames++;
  }catch(error){failed=true;setEnabled(false);stats.error=String(error);console.error('R3 reflection disabled',error);}
  finally{renderer.setRenderTarget(previousTarget);renderer.xr.enabled=previousXR;renderer.shadowMap.autoUpdate=previousShadow;water.visible=previousWater;caveWater.visible=previousCave;sky.position.copy(savedSky);}
 }
 return {render,setEnabled,stats};
}
