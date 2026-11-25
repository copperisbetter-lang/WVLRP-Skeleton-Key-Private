
/* New Lake V12: panorama registration in metres; no photograph on water or non-cliff terrain. */
export function installPhoto(T,scene,terrain,L,report){
 const N=L.N,S=L.cliffStart,E=L.cliffEnd,span=E-S,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};
 const mod=(x,n)=>((x%n)+n)%n;
 const trace=(u,p)=>{for(let i=1;i<p.length;i++)if(u<=p[i][0]){let a=p[i-1],b=p[i];return a[1]+(b[1]-a[1])*clamp((u-a[0])/(b[0]-a[0]),0,1)}return p.at(-1)[1]};
 const bearing=i=>{let k=mod(i-S,N);return k<=span?.43*k/span:.43+.57*(k-span)/(N-span)};
 const weight=i=>i>=S&&i<=E?smooth(Math.min(i-S,E-i)/8):0;
 // Traces for the NEW 1774x887 image, not the previous photo. Y is measured from the top.
 const waterline=u=>trace(u,[[0,.573],[.15,.574],[.28,.567],[.43,.554],[.60,.549],[.80,.547],[1,.557]]);
 const rocktop=u=>trace(u,[[0,.17],[.10,.17],[.20,.24],[.30,.32],[.36,.36],[.43,.45]]);
 const uniforms={lakePhoto:{value:new T.Texture()},photoReady:{value:0},photoTime:{value:0},above:{value:1}};
 const uv=[],weights=[];
 for(let i=0;i<N;i++){let ring=L.rings[i],h=Math.max(1,ring.at(-1)[1]),u=bearing(i);
  for(let j=0;j<ring.length;j++){let y=clamp(ring[j][1]/h,0,1);uv.push(u,1-(waterline(u)+(rocktop(u)-waterline(u))*y));weights.push(j>=5?weight(i):0)}
 }
 terrain.geometry.setAttribute('photoUV',new T.Float32BufferAttribute(uv,2));terrain.geometry.setAttribute('photoWeight',new T.Float32BufferAttribute(weights,1));
 const prev=terrain.material.onBeforeCompile;
 terrain.material.onBeforeCompile=s=>{prev?.(s);Object.assign(s.uniforms,uniforms);
 s.vertexShader='attribute vec2 photoUV; attribute float photoWeight; varying vec2 vPhotoUV; varying float vPhotoWeight;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPhotoUV=photoUV;vPhotoWeight=photoWeight;');
 s.fragmentShader='uniform sampler2D lakePhoto;uniform float photoReady,above;varying vec2 vPhotoUV;varying float vPhotoWeight;\n'+s.fragmentShader.replace('#include <opaque_fragment>','if(photoReady*above*vPhotoWeight>0.001){vec3 px=texture2D(lakePhoto,vPhotoUV).rgb;outgoingLight=mix(outgoingLight,px,vPhotoWeight);}\n#include <opaque_fragment>')};
 // Boundary anchored backdrop. Forest band is approximately 22 m tall, mountains rise behind it.
 // On the cliff sector the background begins at the photographed rock crest, never at lake water.
 const p=[],coords=[],idx=[],rows=6;
 for(let step=0;step<=N;step++){const i=mod(S+step,N),a=i/N*Math.PI*2,u=step===N?1:bearing(i),crest=L.rings[i].at(-1),w=weight(i);
  const rr=Math.hypot(crest[0],crest[2])+12+30*(1-w);
  const bottom=crest[1]-2,src=waterline(u)-.014;
  const base=src+(rocktop(u)-src)*w;
  const ys=[bottom,bottom+20-7*w,bottom+40-15*w,bottom+72,bottom+130,bottom+245];
  const vs=[base,Math.max(.015,base-.13*(1-w)-.09*w),Math.max(.012,base-.24*(1-w)-.15*w),Math.max(.007,base-.34),.004,0];
  for(let j=0;j<rows;j++){p.push(Math.cos(a)*rr,ys[j],Math.sin(a)*rr);coords.push(u,1-vs[j])}
 }
 for(let i=0;i<N;i++)for(let j=0;j<rows-1;j++){let a=i*rows+j,b=a+rows;idx.push(a,b,a+1,b,b+1,a+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(coords,2));g.setIndex(idx);
 const mat=new T.MeshBasicMaterial({side:T.DoubleSide,fog:false,toneMapped:false});
 const ring=new T.Mesh(g,mat);ring.name='V12 measured panorama boundary';ring.visible=false;scene.add(ring);
 let ready=false,enabled=true,submerged=false,old=null,oldRing=null;
 function sync(){uniforms.photoReady.value=ready&&enabled?1:0;uniforms.above.value=submerged?0:1;ring.visible=ready&&enabled&&!submerged}
 report.setVisible=v=>{enabled=v;sync()};report.setSubmerged=v=>{submerged=v;sync()};report.state='restoring new panorama';
 function texture(c){let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t}
 async function load(blob){
  const bmp=await createImageBitmap(blob);if(bmp.width!==1774||bmp.height!==887){bmp.close();throw Error('Select new 1774 × 887 cliffside panorama, not the old photo')}
  const c=document.createElement('canvas');c.width=bmp.width;c.height=bmp.height;c.getContext('2d').drawImage(bmp,0,0);bmp.close();
  // Feather the unmatched image edges across the last 5% of the backdrop only.
  const seam=document.createElement('canvas');seam.width=c.width;seam.height=c.height;const ctx=seam.getContext('2d');ctx.drawImage(c,0,0);
  const d=ctx.getImageData(0,0,c.width,c.height),n=Math.round(c.width*.05),a=d.data;
  for(let y=0;y<c.height;y++)for(let k=0;k<n;k++){let f=smooth(k/(n-1)),dst=(y*c.width+c.width-n+k)*4,src=(y*c.width+Math.round((n-1-k)*.5))*4;for(let ch=0;ch<3;ch++)a[dst+ch]=Math.round(a[dst+ch]*(1-f)+a[src+ch]*f)}
  ctx.putImageData(d,0,0);old?.dispose();oldRing?.dispose();old=texture(c);oldRing=texture(seam);uniforms.lakePhoto.value=old;mat.map=oldRing;mat.needsUpdate=true;
  report.onPhoto?.(c);ready=true;report.state='new 360 loaded · real water';report.width=c.width;report.height=c.height;sync()
 }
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
