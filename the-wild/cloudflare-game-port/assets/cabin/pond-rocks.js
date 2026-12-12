// Cabin instance adapter for Stacey Lake's fractured sandstone geometry.
export function installPondRocks(T, scene, rockTexture, pond, height, radius, camp=false){
 let seed=41891;
 const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const between=(a,b)=>a+(b-a)*rand(), body=new T.Object3D(), instances=[], rockColors=new T.Color();
 const [cx,cz,rx,rz]=pond;
 // Spawn from uneven deposits, leaving recognizable open shallows between groups.
 const bands=[[-2.92,5],[-2.24,9],[-1.35,4],[-.51,8],[.29,6],[1.16,9],[2.22,6],[2.87,5]];
 let id=0;
 for(const [arc,amount] of bands){
  for(let j=0;j<amount;j++){
   const a=arc+between(-.21,.21),d=radius(a)+between(-.018,.12);
   const x=cx+rx*Math.cos(a)*d,z=cz+rz*Math.sin(a)*d;
   const scale=j===0?between(.53,.79):between(.12,.43);
   instances.push({i:id++,x,z,a,d,s:scale,h:scale*between(.53,1.05)});
  }
 }
 if(camp){
  instances.length=0;
  for(let i=0;i<16;i++){
   const a=i/16*2*Math.PI+between(-.042,.042),d=.615+between(-.037,.034);
   instances.push({i,x:cx+d*Math.cos(a),z:cz+d*Math.sin(a),a,d,s:between(.16,.218),h:between(.16,.26)});
  }
 }
 for(let v=0;v<3;v++){
  // Compact cliff-derived slabs; four chipped rings and a closed top/bottom.
  const count=8+v,positions=[],indices=[],rings=[-.43,-.13,.18,.40],ringsR=[.65,.98,.91,.62];
  const angles=Array.from({length:count},(_,i)=>2*Math.PI*i/count+between(-.07,.07)),lobes=angles.map(()=>between(.84,.98));
  for(let j=0;j<rings.length;j++)for(let i=0;i<count;i++){const a=angles[i],r=ringsR[j]*lobes[i]*between(.94,1);positions.push(Math.cos(a)*r,rings[j]+between(-.06,.06),Math.sin(a)*r);}
  for(let j=0;j<3;j++)for(let i=0;i<count;i++){const k=(i+1)%count,a=j*count+i,b=j*count+k,c=a+count,d=b+count;indices.push(a,c,b,b,c,d);}
  for(let i=1;i<count-1;i++){const b=3*count;indices.push(0,i,i+1,b,b+i+1,b+i);}
  const indexed=new T.BufferGeometry();indexed.setAttribute('position',new T.Float32BufferAttribute(positions,3));indexed.setIndex(indices);
  const geo=indexed.toNonIndexed();indexed.dispose();geo.computeVertexNormals();
  const p=geo.getAttribute('position'),n=geo.getAttribute('normal'),uv=[];
  for(let i=0;i<p.count;i++){const a=Math.abs(n.getX(i)),b=Math.abs(n.getY(i)),c=Math.abs(n.getZ(i));const x=p.getX(i),y=p.getY(i),z=p.getZ(i);uv.push(.5+(b>a&&b>c?x:a>c?z:x)*.54,.5+(b>a&&b>c?z:y)*.71);}
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  const m=new T.MeshStandardMaterial({color:0xf3ead8,map:rockTexture(v),roughness:.97});
  const list=instances.filter(p=>p.i%3===v), mesh=new T.InstancedMesh(geo,m,list.length);
  list.forEach((o,i)=>{
   const ground=height(o.x,o.z),wet=ground<.10&&o.d<radius(o.a)+.055;
   body.position.set(o.x,camp?ground+o.h*.29:Math.max(ground,-.26)+o.h*.14-.024,o.z);body.rotation.set(between(-.19,.19),between(0,Math.PI*2),between(-.18,.18));body.scale.set(o.s,o.h,o.s*between(.63,1.22));body.updateMatrix();mesh.setMatrixAt(i,body.matrix);
   const tone=between(.5,.82)*(wet?.76:1.);rockColors.setRGB(tone,tone*between(.94,1.05),tone*between(.85,1.06));mesh.setColorAt(i,rockColors);
  });
  mesh.receiveShadow=true;mesh.castShadow=!camp;mesh.name=(camp?'Firepit sandstone ':'Photo-textured sandstone bank ')+v;mesh.computeBoundingSphere();scene.add(mesh);
 }
 return instances.length;
}
