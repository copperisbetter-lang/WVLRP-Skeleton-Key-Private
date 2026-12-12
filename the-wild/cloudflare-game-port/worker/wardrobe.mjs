export const MAX_OUTFIT_BYTES=8*1024*1024;
const ID=/^[a-f0-9]{32}$/;
const safeName=/^[\p{L}\p{N}][\p{L}\p{N} .,()_–-]{0,74}\.glb$/iu;
const fail=()=>{throw Error('Choose an opaque, outfit-only GLB exported at character scale. No avatar, armature, animation, or linked files.');};
const width={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4};
const axes={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
const list=(v,max)=>{if(v===undefined)return [];if(!Array.isArray(v)||v.length>max)fail();return v;};
const int=(n,min,max)=>Number.isInteger(n)&&n>=min&&n<=max;
const finite=(n,m)=>Number.isFinite(n)&&Math.abs(n)<=m;
function validateImage(data,mime){
 let w,h;
 const v=new DataView(data.buffer,data.byteOffset,data.byteLength);
 if(mime==='image/png'){
  if(data.length<30||v.getUint32(0)!==0x89504e47||v.getUint32(4)!==0x0d0a1a0a||v.getUint32(12)!==0x49484452)fail();
  w=v.getUint32(16);h=v.getUint32(20);
 }else if(mime==='image/jpeg'){
  if(data.length<16||v.getUint16(0)!==0xffd8)fail();
  let p=2;
  while(p+8<data.length){
   if(data[p++]!==0xff)fail();let code=data[p++];while(code===0xff&&p<data.length)code=data[p++];
   if(p+2>data.length||code===0xda||code===0xd9)break;
   const n=v.getUint16(p);
   if(n<2||p+n>data.length)fail();
   if([0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf].includes(code)){
    if(n<7)fail();h=v.getUint16(p+3);w=v.getUint16(p+5);break;
   }
   p+=n;
  }
 }else fail();
 if(!int(w,1,2048)||!int(h,1,2048)||w*h>4194304)fail();
}
export function inspectWardrobeGLB(bytes){
 if(!(bytes instanceof Uint8Array)||bytes.length>MAX_OUTFIT_BYTES||bytes.length<32)fail();
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2||v.getUint32(8,true)!==bytes.length)fail();
 const n=v.getUint32(12,true),binary=20+n;
 if(n%4||!int(n,8,262144)||binary+8>bytes.length||v.getUint32(16,true)!==0x4e4f534a||v.getUint32(binary+4,true)!==0x004e4942||v.getUint32(binary,true)!==bytes.length-binary-8)fail();
 let j;
 try{j=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes.subarray(20,binary)));}catch{fail();}
 if(!j||j.asset?.version!=='2.0'||j.extensionsUsed?.length||j.extensionsRequired?.length||j.extensions||j.animations?.length||j.skins?.length||j.cameras?.length)fail();
 const buf=list(j.buffers,1),bv=list(j.bufferViews,120),acc=list(j.accessors,140),mats=list(j.materials,24),meshes=list(j.meshes,24),nodes=list(j.nodes,84),scenes=list(j.scenes,1),imgs=list(j.images,5);
 if(buf.length!==1||buf[0]?.uri!==undefined||!int(buf[0].byteLength,4,bytes.length-binary-8)||!meshes.length||!nodes.length||scenes.length!==1||j.scene!==undefined&&j.scene!==0)fail();
 for(const x of bv){
  if(x?.buffer!==0||!int(x.byteOffset??0,0,buf[0].byteLength)||!int(x.byteLength,1,buf[0].byteLength-(x.byteOffset??0))||x.byteStride!==undefined&&!int(x.byteStride,4,252))fail();
 }
 for(const a of acc){
  const b=bv[a?.bufferView],e=width[a?.componentType]*axes[a?.type];
  if(!b||a.sparse||!e||!int(a.count,1,420000)||!int(a.byteOffset??0,0,b.byteLength))fail();
  const stride=b.byteStride??e;
  if(stride<e||(a.byteOffset??0)+(a.count-1)*stride+e>b.byteLength)fail();
 }
 for(const m of mats){
  if(!m||m.extensions||m.alphaMode&&m.alphaMode!=='OPAQUE'||m.pbrMetallicRoughness?.baseColorFactor?.[3]!==undefined&&m.pbrMetallicRoughness.baseColorFactor[3]!==1)fail();
 }
 for(const i of imgs){
  const b=bv[i?.bufferView];if(!b||i.uri!==undefined||b.byteLength>6*1024*1024)fail();
  const at=binary+8+(b.byteOffset??0);
  validateImage(bytes.subarray(at,at+b.byteLength),i.mimeType);
 }
 for(const t of list(j.textures,8))if(!int(t?.source,0,imgs.length-1)||t.extensions)fail();
 const sceneNodes=list(scenes[0]?.nodes,32);
 if(!sceneNodes.length)fail();
 let verts=0,faces=0,prims=0;
 for(const mesh of meshes){
  if(mesh?.weights!==undefined||mesh?.extensions)fail();
  for(const p of list(mesh.primitives,24)){
   if(++prims>32||p?.mode!==undefined&&p.mode!==4||p?.targets||p?.extensions||!p?.attributes||p.attributes.JOINTS_0!==undefined||p.attributes.WEIGHTS_0!==undefined)fail();
   const point=acc[p.attributes.POSITION];
   if(!point||point.componentType!==5126||point.type!=='VEC3'||point.normalized||p.material!==undefined&&!int(p.material,0,mats.length-1))fail();
   if(p.attributes.COLOR_0!==undefined&&acc[p.attributes.COLOR_0]?.type!=='VEC3')fail();
   for(const raw of Object.values(p.attributes))if(!int(raw,0,acc.length-1)||acc[raw].count!==point.count)fail();
   const b=bv[point.bufferView],at=binary+8+(b.byteOffset??0)+(point.byteOffset??0),step=b.byteStride??12;
   for(let i=0;i<point.count;i++)for(let a=0;a<3;a++)if(!finite(v.getFloat32(at+i*step+a*4,true),12))fail();
   verts+=point.count;
   if(p.indices!==undefined){
    const ind=acc[p.indices];if(!ind||ind.type!=='SCALAR'||![5121,5123,5125].includes(ind.componentType)||ind.count%3)fail();
    const b=bv[ind.bufferView],w=width[ind.componentType],at=binary+8+(b.byteOffset??0)+(ind.byteOffset??0),step=b.byteStride??w;
    for(let i=0;i<ind.count;i++){const p0=at+i*step;const k=w===1?v.getUint8(p0):w===2?v.getUint16(p0,true):v.getUint32(p0,true);if(k>=point.count)fail();}
    faces+=ind.count/3;
   }else{if(point.count%3)fail();faces+=point.count/3;}
   if(verts>110000||faces>160000)fail();
  }
 }
 if(!verts||!faces)fail();
 const seen=new Set();
 const visit=(n,depth)=>{
  if(!int(n,0,nodes.length-1)||depth>20||seen.has(n))fail();seen.add(n);
  const o=nodes[n];if(!o||o.skin!==undefined||o.camera!==undefined||o.weights||o.extensions||o.mesh!==undefined&&!int(o.mesh,0,meshes.length-1))fail();
  for(const [name,w,m] of [['matrix',16,8],['translation',3,5],['rotation',4,1.05],['scale',3,5]]){
   const a=o[name];if(a!==undefined&&(!Array.isArray(a)||a.length!==w||a.some(n=>!finite(n,m))))fail();
  }
  for(const c of list(o.children,32))visit(c,depth+1);
 };
 for(const root of sceneNodes)visit(root,0);
 if(seen.size!==nodes.length)fail();
 return {vertices:verts,faces};
}
async function readUpload(req){
 if(req.headers.get('Content-Type')!=='model/gltf-binary')return null;
 const len=Number(req.headers.get('Content-Length')??0);
 if(!int(len,0,MAX_OUTFIT_BYTES))return null;
 const reader=req.body?.getReader();
 if(!reader)return null;
 const slices=[];let bytes=0;
 for(;;){
  const {value,done}=await reader.read();if(done)break;
  if((bytes+=value.length)>MAX_OUTFIT_BYTES){void reader.cancel();return null;}
  slices.push(value);
 }
 const result=new Uint8Array(bytes);let pos=0;
 for(const s of slices){result.set(s,pos);pos+=s.length;}
 return result;
}
export async function wardrobe(req,u,db,bucket,actor,{json,readBody,now,random,canAttempt}){
 if(!actor||!['master','editor'].includes(actor.role))return json({error:'Wardrobe upload is only enabled for these editor accounts.'},403);
 if(!bucket)return json({error:'Private wardrobe storage is temporarily unavailable.'},503);
 const p=u.pathname,key=id=>'wardrobe/'+actor.id+'/'+id+'.glb';
 if(req.method==='GET'){
  if(p==='/api/wardrobe'){
   const r=await db.prepare('SELECT id,name,bytes AS size,created_at AS createdAt FROM wild_wardrobe WHERE username=? ORDER BY created_at DESC,id LIMIT 6').bind(actor.id).all();
   const s=await db.prepare('SELECT item_id FROM wild_wardrobe_active WHERE username=?').bind(actor.id).first();
   return json({items:r.results??[],equipped:s?.item_id??null});
  }
  const id=p.slice('/api/wardrobe/assets/'.length);
  if(!p.startsWith('/api/wardrobe/assets/')||!ID.test(id))return json({error:'Outfit not found.'},404);
  const row=await db.prepare('SELECT bytes FROM wild_wardrobe WHERE username=? AND id=?').bind(actor.id,id).first();
  if(!row)return json({error:'Outfit not found.'},404);
  const obj=await bucket.get(key(id));
  if(!obj)return json({error:'Outfit not found.'},404);
  return new Response(obj.body,{headers:{'Content-Type':'model/gltf-binary','Content-Disposition':'inline','Cache-Control':'private, no-store','Content-Length':String(row.bytes),'X-Content-Type-Options':'nosniff','Cross-Origin-Resource-Policy':'same-origin'}});
 }
 if(req.method!=='POST')return json({error:'Method not allowed.'},405);
 if(req.headers.get('Origin')!==u.origin||req.headers.get('Sec-Fetch-Site')==='cross-site')return json({error:'Open your wardrobe directly and try again.'},403);
 if(p==='/api/wardrobe/equip'){
  const body=await readBody(req);if(!body||!(body.id===null||typeof body.id==='string'&&ID.test(body.id)))return json({error:'Choose a saved outfit or keep original.'},400);
  if(body.id===null){
   await db.prepare('DELETE FROM wild_wardrobe_active WHERE username=?').bind(actor.id).run();
   return json({equipped:null});
  }
  const own=await db.prepare('SELECT id FROM wild_wardrobe WHERE username=? AND id=?').bind(actor.id,body.id).first();
  if(!own)return json({error:'Outfit not found.'},404);
  await db.prepare('INSERT INTO wild_wardrobe_active (username,item_id) VALUES (?,?) ON CONFLICT(username) DO UPDATE SET item_id=excluded.item_id').bind(actor.id,body.id).run();
  return json({equipped:body.id});
 }
 if(p!=='/api/wardrobe')return json({error:'Not found.'},404);
 if(!await canAttempt(req,db,'wardrobe-upload'))return json({error:'Too many uploads. Try again later.'},429);
 let name;
 try{name=decodeURIComponent(req.headers.get('X-Outfit-Name')??'').trim();}catch{}
 if(!name||!safeName.test(name))return json({error:'Use a short outfit filename ending in .glb.'},400);
 const count=await db.prepare('SELECT COUNT(*) AS count FROM wild_wardrobe WHERE username=?').bind(actor.id).first();
 if((count?.count??0)>=6)return json({error:'This wardrobe already has six outfits.'},409);
 const bytes=await readUpload(req);
 if(!bytes?.length)return json({error:'Select one GLB file, up to 8 MiB.'},400);
 try{inspectWardrobeGLB(bytes);}catch{return json({error:'Use an opaque, outfit-only GLB at character scale, without a rig, animations, or linked files.'},400);}
 const id=random(16),createdAt=now(),object=key(id);
 await bucket.put(object,bytes,{httpMetadata:{contentType:'model/gltf-binary'}});
 let saved=false;
 try{
  const r=await db.prepare('INSERT INTO wild_wardrobe (id,username,name,bytes,created_at) SELECT ?,?,?,?,? WHERE (SELECT COUNT(*) FROM wild_wardrobe WHERE username=?)<6').bind(id,actor.id,name,bytes.length,createdAt,actor.id).run();
  saved=r.meta.changes===1;if(!saved)return json({error:'This wardrobe already has six outfits.'},409);
  return json({item:{id,name,size:bytes.length,createdAt}},201);
 }finally{if(!saved)await bucket.delete(object).catch(()=>{});}
}
