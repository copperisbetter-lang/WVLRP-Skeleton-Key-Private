
/* New Lake V14: independent hosted cliff photograph; approved V13 background and real water preserved. */
export function installPhoto(T,scene,terrain,L,report,maxAnisotropy=2){
 const N=L.N,S=L.cliffStart,E=L.cliffEnd,span=E-S,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
 const mod=(x,n)=>((x%n)+n)%n;
 const trace=(u,p)=>{for(let i=1;i<p.length;i++)if(u<=p[i][0]){let a=p[i-1],b=p[i];return a[1]+(b[1]-a[1])*clamp((u-a[0])/(b[0]-a[0]),0,1)}return p.at(-1)[1]};
 const bearing=i=>{let k=mod(i-S,N);return k<=span?.035+.365*k/span:.40+.60*(k-span)/(N-span)};
 const weight=i=>i>=S&&i<=E?smooth((Math.min(i-S,E-i)-10)/7):0;
 // Traces for the NEW 1774x887 image, not the previous photo. Y is measured from the top.
 const waterline=u=>trace(u,[[0,.573],[.15,.574],[.28,.567],[.43,.554],[.60,.549],[.80,.547],[1,.557]]);
 const rocktop=u=>trace(u,[[0,.17],[.10,.17],[.20,.24],[.30,.32],[.36,.36],[.43,.45]]);
 const uniforms={lakePhoto:{value:new T.Texture()},photoReady:{value:0},photoTime:{value:0},above:{value:1}};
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
 s.vertexShader='attribute vec2 photoUV; attribute float photoWeight; varying vec2 vPhotoUV; varying float vPhotoWeight; varying vec3 vCliffPos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPhotoUV=photoUV;vPhotoWeight=photoWeight;vCliffPos=(modelMatrix*vec4(position,1.)).xyz;');
 s.fragmentShader='uniform sampler2D lakePhoto;uniform float photoReady,above;varying vec2 vPhotoUV;varying float vPhotoWeight;varying vec3 vCliffPos;\n'+s.fragmentShader.replace('#include <opaque_fragment>','float seam=vCliffPos.y*18.+vCliffPos.z*.89+vCliffPos.x*.61;\n float grainFade=1.-smoothstep(.6,2.3,fwidth(seam));\n if(photoReady*above*vPhotoWeight>0.001){\n  vec3 px=texture2D(lakePhoto,vPhotoUV).rgb;\n  // Restrained, footprint-filtered strata restore near-wall detail without\n  // replacing the photograph or stretching with the original photo pixels.\n  float bend=sin(vCliffPos.z*1.87+vCliffPos.x*.91)*1.4;\n  float detail=sin(seam+bend)*grainFade;\n  float cliffRock=smoothstep(2.0,5.0,vCliffPos.y)*(1.-smoothstep(.65,.82,vPhotoUV.y));\n  px*=1.+.055*detail*cliffRock;\n  outgoingLight=mix(outgoingLight,px,vPhotoWeight);\n }\n #include <opaque_fragment>')};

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
 let ready=false,cliffReady=false,enabled=true,submerged=false,old=null,oldRing=null,ringSource='';
 const setRingUv=(data)=>{g.attributes.uv.array.set(data);g.attributes.uv.needsUpdate=true;};
 function sync(){uniforms.photoReady.value=cliffReady&&enabled?1:0;uniforms.above.value=submerged?0:1;ring.visible=apron.visible=ready&&enabled&&!submerged}
 report.setVisible=v=>{enabled=v;sync()};report.setSubmerged=v=>{submerged=v;sync()};report.state='restoring new panorama';
 function texture(c){let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=Math.min(2,maxAnisotropy);return t}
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
  oldRing?.dispose();oldRing=texture(cut);mat.map=oldRing;mat.needsUpdate=true;setRingUv(coords);ringSource='saved 360 forest';
  report.onPhoto?.(c);ready=true;status();report.width=c.width;report.height=c.height;sync()
 }
 function status(){report.state=(ready?ringSource+' · sky cut':'loading 360 forest')+' · '+(cliffReady?'new cliff loaded':'loading new cliff')+' · real water'}
 async function loadCliff(){
  const response=await fetch(new URL('./cliff-v14.jpg',import.meta.url));if(!response.ok)throw Error('cliff image HTTP '+response.status);
  const bmp=await createImageBitmap(await response.blob());
  if(bmp.width!==1774||bmp.height!==887){bmp.close();throw Error('cliff image dimensions mismatch')}
  const c=document.createElement('canvas');c.width=bmp.width;c.height=bmp.height;c.getContext('2d').drawImage(bmp,0,0);bmp.close();
  old?.dispose();old=texture(c);old.anisotropy=Math.min(4,maxAnisotropy);uniforms.lakePhoto.value=old;cliffReady=true;report.cliffWidth=c.width;report.cliffHeight=c.height;status();sync();
 }
 loadCliff().catch(e=>{report.state='cliff load error: '+e.message;console.error(e)});
 function db(){return new Promise((resolve,reject)=>{let q=indexedDB.open('wild-new-lake-v6',1);q.onupgradeneeded=()=>{if(!q.result.objectStoreNames.contains('assets'))q.result.createObjectStore('assets')};q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)})}
 async function store(blob){let d=await db();await new Promise((resolve,reject)=>{let t=d.transaction('assets','readwrite');t.objectStore('assets').put(blob,'panorama');t.oncomplete=resolve;t.onerror=()=>reject(t.error)});d.close()}
 async function bundledForest(){
  const url=new URL('./forest-ring-v1.webp',import.meta.url);
  const t=await new T.TextureLoader().loadAsync(url.href);
  if(ready){t.dispose();return;}
  t.colorSpace=T.SRGBColorSpace;t.anisotropy=Math.min(4,maxAnisotropy);
  // Six mirrored segments make a seamless full circle. The photo's clear
  // skyline has its own alpha, so the moving sky stays visible above the trees.
  const uv=[];
  for(let i=0;i<=segments;i++){
   const phase=i*6/segments,k=Math.floor(phase),f=phase-k;
   const u=.025+.95*(k%2===0?f:1-f);
   uv.push(u,0.,u,H/59.);
  }
  setRingUv(uv);oldRing=t;mat.map=t;mat.needsUpdate=true;
  ringSource='bundled 360 forest';ready=true;report.skyRemoved=true;status();sync();
 }
 async function restore(){
  const fallback=bundledForest().catch(e=>{if(!ready)report.state='360 forest: '+e.message;});
  try{
   const d=await db();const b=await new Promise((resolve,reject)=>{let q=d.transaction('assets').objectStore('assets').get('panorama');q.onsuccess=()=>resolve(q.result);q.onerror=()=>reject(q.error)});d.close();
   if(b)await load(b);
  }catch(e){console.warn('Saved lake panorama unavailable; using bundled forest.',e);}
  await fallback;
 }
 document.getElementById('photoFile').onchange=async e=>{let b=e.target.files?.[0];if(!b)return;try{await load(b);await store(b)}catch(e){report.state='photo: '+e.message}};
 restore().catch(e=>{report.state='cache: '+e.message});
 return {uniforms,weight:()=>0,bearing,waterline,report};
}

export function lakeSurface(T,L,photo){
 const p=[],uv=[],idx=[],N=L.N;
 for(let i=0;i<=N;i++){let k=i%N,[x,z]=L.shore[k],r=Math.hypot(x,z);for(let j=0;j<=4;j++){let f=[0,.42,.68,.86,1][j];p.push(x*f,.012,z*f);const u=photo.bearing(k);uv.push(u,r*(1-f),photo.weight(k),photo.waterline(u))}}
 for(let i=0;i<N;i++)for(let j=0;j<4;j++){let a=i*5+j,b=a+5;if(j===0)idx.push(a,b+1,a+1);else idx.push(a,b,b+1,a,b+1,a+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('waterPhotoUV',new T.Float32BufferAttribute(uv,4));g.setIndex(idx);
 const m=new T.ShaderMaterial({uniforms:{...photo.uniforms,deep:{value:new T.Color(0x285343)},shallow:{value:new T.Color(0x637e63)}},vertexShader:'attribute vec4 waterPhotoUV;varying vec3 wp;varying vec4 vPhoto;void main(){wp=position;vPhoto=waterPhotoUV;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float photoTime,photoReady,above;uniform sampler2D lakePhoto;uniform vec3 deep,shallow;varying vec3 wp;varying vec4 vPhoto;void main(){float d=vPhoto.y,t=photoTime;float swash=sin(dot(wp.xz,vec2(.192,-.127))+t*.29);\n float phaseA=dot(wp.xz,vec2(.91,1.74))+swash*1.42-t*.83;\n float phaseB=dot(wp.xz,vec2(1.48,2.61))-swash*1.73+t*1.09;\n float fadeA=1.-smoothstep(.55,2.45,fwidth(phaseA));\n float fadeB=1.-smoothstep(.55,2.45,fwidth(phaseB));\n float a=sin(phaseA)*fadeA,b=sin(phaseB)*fadeB;\n // Soft crests lift a continuous, wind-bent wave, not grid intersections.\n float crest=max(0.,a);\n float ripple=a*.008+b*.003+crest*crest*crest*.008;vec3 col=mix(deep,shallow,1.-smoothstep(0.,8.,d))+ripple;float u=vPhoto.x+.0025*sin(wp.z*.9+t*.75)+.0015*b;float v=1.-(vPhoto.w+.007+(0.97-vPhoto.w)*clamp(d/37.,0.,1.)+.002*a);float blend=photoReady*above*vPhoto.z*(1.-smoothstep(7.,37.,d));if(blend>0.001){vec3 photographed=texture2D(lakePhoto,vec2(clamp(u,.12,.88),v)).rgb;col=mix(col,photographed+ripple*.65,blend);}gl_FragColor=vec4(max(col,vec3(0.)),mix(.82,.96,blend));\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}',transparent:true,depthWrite:false,side:T.DoubleSide});
 return {geometry:g,material:m};
}
