
/* V15: upright cliff shoulder projection; V14 core and V13 background preserved. */
export function installPhoto(T,scene,terrain,L,report){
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
  const w=inside?smooth((Math.min(i-S,E-i)-11)/9):0;
  for(let j=0;j<r.length;j++){uv.push(u,1-(bottom-Math.max(0,d[j]||0)*scale));weights.push(j>=5?w:0)}
 }
 report.cliffArcMetres=arcLength;
 terrain.geometry.setAttribute('photoUV',new T.Float32BufferAttribute(uv,2));terrain.geometry.setAttribute('photoWeight',new T.Float32BufferAttribute(weights,1));
 const prev=terrain.material.onBeforeCompile;
 terrain.material.onBeforeCompile=s=>{prev?.(s);Object.assign(s.uniforms,uniforms);
 s.vertexShader='attribute vec2 photoUV; attribute float photoWeight; varying vec2 vPhotoUV; varying float vPhotoWeight;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPhotoUV=photoUV;vPhotoWeight=photoWeight;');
 s.fragmentShader='uniform sampler2D lakePhoto;uniform float photoReady,above;varying vec2 vPhotoUV;varying float vPhotoWeight;\n'+s.fragmentShader.replace('#include <opaque_fragment>','if(photoReady*above*vPhotoWeight>0.001){vec3 px=texture2D(lakePhoto,vPhotoUV).rgb;outgoingLight=mix(outgoingLight,px,vPhotoWeight);}\n#include <opaque_fragment>')};


 // Upright sections of the SAME cliff photograph, not individual trees or a second forest.
 // Only the two shoulders use these faces. The centre keeps V14's physical rock texture.
 // Constant vertical scale prevents the photo from being dragged along shallow ground.
 const shoulderP=[],shoulderUV=[],shoulderA=[],shoulderIndices=[];
 const shoulderRows=2, maxH=43;
 for(let k=0;k<=span;k++){
  const i=S+k,u=.015+.97*arc[k]/arcLength,[sx,sz]=L.shore[i],rr=Math.hypot(sx,sz),a=i/N*Math.PI*2;
  const edge=Math.min(k,span-k),alpha=smooth(edge/4)*(1-smooth((edge-14)/10));
  const radius=rr+2.4;
  for(let j=0;j<2;j++){let y=j?maxH:.025;shoulderP.push(radius*Math.cos(a),y,radius*Math.sin(a));shoulderUV.push(u,1-(toe(u)-y*.0158));shoulderA.push(alpha)}
  if(k<span){let q=2*k;shoulderIndices.push(q,q+2,q+1,q+2,q+3,q+1)}
 }
 const sg=new T.BufferGeometry();sg.setAttribute('position',new T.Float32BufferAttribute(shoulderP,3));sg.setAttribute('uv',new T.Float32BufferAttribute(shoulderUV,2));sg.setAttribute('shoulderAlpha',new T.Float32BufferAttribute(shoulderA,1));sg.setIndex(shoulderIndices);
 const sm=new T.MeshBasicMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,alphaTest:.015,toneMapped:false,fog:true});
 sm.onBeforeCompile=s=>{
  s.vertexShader='attribute float shoulderAlpha;varying float vShoulderAlpha;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvShoulderAlpha=shoulderAlpha;');
  s.fragmentShader='varying float vShoulderAlpha;\n'+s.fragmentShader.replace('#include <alphatest_fragment>','diffuseColor.a*=vShoulderAlpha;\n#include <alphatest_fragment>');
 };
 const shoulders=new T.Mesh(sg,sm);shoulders.name='V15 upright wooded cliff shoulders (same cliff photo)';shoulders.visible=false;shoulders.renderOrder=1;scene.add(shoulders);
 report.shoulderHeight=maxH;report.shoulderTriangles=shoulderIndices.length/3;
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
 const mat=new T.MeshBasicMaterial({side:T.DoubleSide,fog:false,toneMapped:false,transparent:true,depthWrite:false});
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
 let ready=false,cliffReady=false,enabled=true,submerged=false,old=null,oldRing=null,oldShoulders=null;
 function sync(){uniforms.photoReady.value=cliffReady&&enabled?1:0;uniforms.above.value=submerged?0:1;ring.visible=apron.visible=ready&&enabled&&!submerged;shoulders.visible=cliffReady&&enabled&&!submerged}
 report.setVisible=v=>{enabled=v;sync()};report.setSubmerged=v=>{submerged=v;sync()};report.state='restoring new panorama';
 function texture(c){let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t}
 async function load(blob){
  const bmp=await createImageBitmap(blob);if(bmp.width!==1774||bmp.height!==887){bmp.close();throw Error('Select new 1774 × 887 cliffside panorama, not the old photo')}
  const c=document.createElement('canvas');c.width=bmp.width;c.height=bmp.height;c.getContext('2d').drawImage(bmp,0,0);bmp.close();
  oldRing?.dispose();oldRing=texture(c);mat.map=oldRing;mat.needsUpdate=true;
  report.onPhoto?.(c);ready=true;status();report.width=c.width;report.height=c.height;sync()
 }
 function status(){report.state=(ready?'V13 forest loaded':'restoring V13 forest')+' · '+(cliffReady?'upright cliff shoulders loaded':'loading new cliff')+' · real water'}
 async function loadCliff(){
  const response=await fetch(new URL('./cliff-v14.jpg',import.meta.url));if(!response.ok)throw Error('cliff image HTTP '+response.status);
  const bmp=await createImageBitmap(await response.blob());
  if(bmp.width!==1774||bmp.height!==887){bmp.close();throw Error('cliff image dimensions mismatch')}
  const c=document.createElement('canvas');c.width=bmp.width;c.height=bmp.height;c.getContext('2d').drawImage(bmp,0,0);bmp.close();
  old?.dispose();old=texture(c);uniforms.lakePhoto.value=old;
  // Alpha-cut skyline and lower water out of the shoulder material. Preserve original pixels.
  const mask=document.createElement('canvas');mask.width=c.width;mask.height=c.height;const mctx=mask.getContext('2d');mctx.drawImage(c,0,0);
  const pixels=mctx.getImageData(0,0,mask.width,mask.height),d=pixels.data;
  const outline=[[0,0],[.06,0],[.12,.018],[.18,.045],[.25,.095],[.32,.14],[.40,.17],[.49,.22],[.58,.30],[.68,.32],[.78,.32],[.88,.32],[1,.32]];
  for(let x=0;x<mask.width;x++){const u=x/(mask.width-1),top=trace(u,outline),bottom=toe(u);
   for(let y=0;y<mask.height;y++){const v=y/(mask.height-1),p=(y*mask.width+x)*4;d[p+3]=Math.round(255*smooth((v-top)/.025)*smooth((bottom-v)/.008))}
  }
  mctx.putImageData(pixels,0,0);oldShoulders?.dispose();oldShoulders=texture(mask);sm.map=oldShoulders;sm.needsUpdate=true;cliffReady=true;report.cliffWidth=c.width;report.cliffHeight=c.height;status();sync();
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
 const p=[],uv=[],idx=[],N=L.N;
 for(let i=0;i<=N;i++){let k=i%N,[x,z]=L.shore[k],r=Math.hypot(x,z);for(let j=0;j<=4;j++){let f=[0,.42,.68,.86,1][j];p.push(x*f,.012,z*f);const u=photo.bearing(k);uv.push(u,r*(1-f),photo.weight(k),photo.waterline(u))}}
 for(let i=0;i<N;i++)for(let j=0;j<4;j++){let a=i*5+j,b=a+5;if(j===0)idx.push(a,b+1,a+1);else idx.push(a,b,b+1,a,b+1,a+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('waterPhotoUV',new T.Float32BufferAttribute(uv,4));g.setIndex(idx);
 const m=new T.ShaderMaterial({uniforms:{...photo.uniforms,deep:{value:new T.Color(0x285343)},shallow:{value:new T.Color(0x637e63)}},vertexShader:'attribute vec4 waterPhotoUV;varying vec3 wp;varying vec4 vPhoto;void main(){wp=position;vPhoto=waterPhotoUV;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float photoTime,photoReady,above;uniform sampler2D lakePhoto;uniform vec3 deep,shallow;varying vec3 wp;varying vec4 vPhoto;void main(){float d=vPhoto.y,t=photoTime;float a=sin(wp.x*1.7+wp.z*2.1+t*1.2),b=sin(wp.x*3.9-wp.z*1.1-t*.8),c=sin(wp.z*7.2+wp.x*.6+t*2.0);float ripple=a*.007+b*.004+c*.002+pow(max(0.,a*.4+b*.35+c*.25),12.)*.025;vec3 col=mix(deep,shallow,1.-smoothstep(0.,8.,d))+ripple;float u=vPhoto.x+.0025*sin(wp.z*.9+t*.75)+.0015*b;float v=1.-(vPhoto.w+.007+(0.97-vPhoto.w)*clamp(d/37.,0.,1.)+.002*a);float blend=photoReady*above*vPhoto.z*(1.-smoothstep(7.,37.,d));if(blend>0.001){vec3 photographed=texture2D(lakePhoto,vec2(clamp(u,.12,.88),v)).rgb;col=mix(col,photographed+ripple*.65,blend);}gl_FragColor=vec4(max(col,vec3(0.)),mix(.82,.96,blend));\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}',transparent:true,depthWrite:false,side:T.DoubleSide});
 return {geometry:g,material:m};
}
