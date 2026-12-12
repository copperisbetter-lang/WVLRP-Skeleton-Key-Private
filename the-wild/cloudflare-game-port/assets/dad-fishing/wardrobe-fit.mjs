/** Geometry/renderer checks only. A permanently opaque base outfit must stay visible beneath anything installed here. */
const LIMITS=Object.freeze({meshes:24,materials:16,vertices:85000,triangles:110000,textureEdge:2048,texturePixels:8_388_608});
export const OUTFIT_RENDER_LIMITS=LIMITS;
const finite=Number.isFinite;
const invalid=message=>new Error(message);
const invalidName=/(?:^|[_.\s-])(?:avatar|face|head|eyeball|skin|hair|naked|nude|genital|anatomy|skeleton|mannequin|body)(?=$|[_.\s-])/i;
const renderedMaterial=material=>material?.isMeshStandardMaterial||material?.isMeshPhysicalMaterial||material?.isMeshBasicMaterial||material?.isMeshPhongMaterial||material?.isMeshLambertMaterial||material?.isMeshToonMaterial;
function extent(T,object,frame){
 const box=new T.Box3(), vec=new T.Vector3(), matrix=new T.Matrix4();
 object.updateWorldMatrix(true,true);
 object.traverse(node=>{
  const p=node.geometry?.getAttribute('position');
  if(!node.isMesh||!p?.count)return;
  matrix.multiplyMatrices(frame,node.matrixWorld);
  for(let i=0;i<p.count;i++){
   if(typeof node.getVertexPosition==='function')node.getVertexPosition(i,vec);
   else vec.fromBufferAttribute(p,i);
   vec.applyMatrix4(matrix);
   if([vec.x,vec.y,vec.z].every(finite))box.expandByPoint(vec);
  }
 });
 return box;
}
function readOpaqueMaterial(material,materials,textures){
 if(materials.has(material))return;
 if(!renderedMaterial(material)||
   material.transparent||material.opacity<.999||material.alphaTest>0||material.alphaMap||material.transmission>0||
   material.colorWrite===false||material.wireframe||invalidName.test(material.name??''))
  throw invalid('Use an opaque outfit material without skin, transparency, or holes made by an alpha mask.');
 materials.add(material);
 if(materials.size>LIMITS.materials)throw invalid('This outfit has too many materials for the game.');
 for(const t of Object.values(material))if(t?.isTexture){
  const image=t.image, w=image?.width??image?.videoWidth, h=image?.height??image?.videoHeight;
  if(!finite(w)||!finite(h)||w<1||h<1||w>LIMITS.textureEdge||h>LIMITS.textureEdge)
   throw invalid('Outfit textures must be loaded images no larger than 2048 pixels per side.');
  textures.set(t.source??t,w*h);
 }
}
const gap=(a,b)=>Math.hypot(
 Math.max(a.min.x-b.max.x,b.min.x-a.max.x,0),
 Math.max(a.min.y-b.max.y,b.min.y-a.max.y,0),
 Math.max(a.min.z-b.max.z,b.min.z-a.max.z,0)
);
function validateAssembly(T,scene,H){
 if(!scene?.isObject3D||scene.parent)throw invalid('Upload a standalone, unparented outfit scene.');
 const box=new T.Box3(),points=[],materials=new Set(),textures=new Map();
 const v=new T.Vector3();
 let vertices=0,triangles=0;
 scene.updateWorldMatrix(true,true);
 scene.traverse(node=>{
  if(node.visible===false||node.isBone||node.isSkinnedMesh||node.isInstancedMesh||node.isCamera||node.isLight||node.isLine||node.isPoints||node.isSprite||
    Object.keys(node.geometry?.morphAttributes??{}).some(k=>node.geometry.morphAttributes[k]?.length))
   throw invalid('Only a visible static garment is supported. Remove rigs, morphs, camera, lights, and non-mesh parts.');
  if(invalidName.test(node.name??''))throw invalid('Upload only the outfit, without an avatar, hair, or skin meshes.');
  if(!node.isMesh)return;
  if(points.length>=LIMITS.meshes)throw invalid('This outfit has too many pieces for the game.');
  const geo=node.geometry,a=geo?.getAttribute('position'),c=geo?.getAttribute('color'), index=geo?.index;
  if(!a||a.itemSize!==3||a.count<3||!Number.isSafeInteger(a.count))throw invalid('The outfit needs complete triangle geometry.');
  if(geo.getAttribute('skinIndex')||geo.getAttribute('skinWeight'))throw invalid('Export the outer outfit as a static garment, without skinning.');
  const count=index?.count??a.count;
  if(!Number.isSafeInteger(count)||count%3||count<3||geo.drawRange?.start>0||geo.drawRange?.count<count)
   throw invalid('The outfit contains an incomplete triangle mesh.');
  vertices+=a.count;triangles+=count/3;
  if(vertices>LIMITS.vertices||triangles>LIMITS.triangles)throw invalid('The outfit exceeds the game’s mesh budget.');
  const usedMaterials=Array.isArray(node.material)?node.material:[node.material];
  if(!usedMaterials.length)throw invalid("Every garment mesh needs a visible opaque material.");
  for(const m of usedMaterials)readOpaqueMaterial(m,materials,textures);
  const data=new Float32Array(a.count*3),b=new T.Box3();
  for(let i=0;i<a.count;i++){
   v.fromBufferAttribute(a,i).applyMatrix4(node.matrixWorld);
   if(![v.x,v.y,v.z].every(finite)||Math.max(Math.abs(v.x),Math.abs(v.y),Math.abs(v.z))>H*3)
    throw invalid('The outfit has invalid coordinates or is too far from its origin.');
   if(c?.itemSize===4&&(!finite(c.getW(i))||c.getW(i)<.999))throw invalid('Vertex colors cannot make the outfit transparent.');
   data.set([v.x,v.y,v.z],3*i);b.expandByPoint(v);
  }
  const ix=index?new Uint32Array(count):null;
  for(let i=0;ix&&i<count;i++){
   const k=index.getX(i);
   if(!Number.isSafeInteger(k)||k<0||k>=a.count)throw invalid('The outfit has invalid triangle indices.');
   ix[i]=k;
  }
  box.union(b);points.push({data,ix,count,b});
 });
 if(!points.length)throw invalid('No wearable garment was found.');
 if([...textures.values()].reduce((n,s)=>n+s,0)>LIMITS.texturePixels)throw invalid('The outfit’s textures are too large in total for the game.');
 const todo=new Set(points.slice(1));const active=[points[0]];
 for(let i=0;i<active.length;i++){
  for(const a of todo)if(gap(a.b,active[i].b)<=.045*H){todo.delete(a);active.push(a);}
 }
 if(todo.size)throw invalid('Keep the outfit in one connected assembly, without distant or floating pieces.');
 return {box,points,vertices,triangles,meshes:points.length};
}
function probeDepths(points,probes){
 for(const {data,ix,count} of points){
  for(let k=0;k<count;k+=3){
   const ai=3*(ix?.[k]??k),bi=3*(ix?.[k+1]??k+1),ci=3*(ix?.[k+2]??k+2);
   const x=data[ai],y=data[ai+1],z=data[ai+2];
   const bx=data[bi]-x,by=data[bi+1]-y,cx=data[ci]-x,cy=data[ci+1]-y;
   const det=bx*cy-by*cx;
   if(Math.abs(det)<1e-8)continue;
   for(const p of probes){
    if(p.x<Math.min(x,data[bi],data[ci])||p.x>Math.max(x,data[bi],data[ci])||
       p.y<Math.min(y,data[bi+1],data[ci+1])||p.y>Math.max(y,data[bi+1],data[ci+1]))continue;
    const dx=p.x-x,dy=p.y-y,u=(dx*cy-dy*cx)/det,v=(bx*dy-by*dx)/det;
    if(u<-.000001||v<-.000001||u+v>1.000001)continue;
    const h=z+u*(data[bi+2]-z)+v*(data[ci+2]-z);
    p.min=Math.min(p.min,h);p.max=Math.max(p.max,h);
   }
  }
 }
}
/**
 * Fit a detached, static full-size outer outfit to a known avatar.
 * Returns a group to install as a sibling of avatarModel. Does not alter, remove,
 * or hide the avatar or the permanently opaque coverage layer.
 * A bounds fit cannot identify the visual content of arbitrary uploaded shapes.
 */
export function fitOuterOutfit(T,outfitScene,avatarModel){
 if(!avatarModel?.isObject3D||outfitScene===avatarModel)throw invalid('A loaded avatar is needed to fit an outfit.');
 avatarModel.parent?.updateWorldMatrix(true,false);
 const frame=avatarModel.parent?avatarModel.parent.matrixWorld.clone().invert():new T.Matrix4();
 const body=extent(T,avatarModel,frame), center=body.getCenter(new T.Vector3());
 const H=body.max.y-body.min.y;
 if(body.isEmpty()||!finite(H)||H<1||H>3)throw invalid('The avatar is not at playable human scale.');
 const a=validateAssembly(T,outfitScene,H);
 const size=a.box.getSize(new T.Vector3()), origin=a.box.getCenter(new T.Vector3());
 if(size.y<.325*H||size.y>.87*H||size.x<.205*H||size.x>.68*H||
    size.z<.105*H||size.z>.39*H||Math.abs(origin.x)>.50*H||Math.abs(origin.z)>.5*H||
    a.box.min.y<-.75*H||a.box.max.y>1.3*H)
  throw invalid('Use one human-scale outer garment covering both the torso and hips. This upload is too small, oversized, or off-center.');
 // A dress/tunic/jacket must have front and back coverage at chest, waist and hips.
 const rows=[.105,.225,.315].map(y=>[-.065,0,.065].map(x=>({
  x:origin.x+x*H,y:a.box.max.y-y*H,min:Infinity,max:-Infinity,
 })));
 probeDepths(a.points,rows.flat());
 for(const row of rows)if(row.filter(p=>p.max-p.min>=.060*H).length<2)
  throw invalid('The upload does not cover the front and back of the torso through the hips.');
 const g=new T.Group();g.name='Uploaded opaque outer outfit';
 g.position.set(center.x-origin.x,body.min.y+.846*H-a.box.max.y,center.z-origin.z);
 g.add(outfitScene);
 g.userData.wardrobeMetrics={meshes:a.meshes,triangles:a.triangles,vertices:a.vertices,avatarHeight:H,coverage:'torso through hips'};
 return g;
}
