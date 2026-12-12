import {fitOuterOutfit} from './wardrobe-fit.mjs?v=1';
const GARMENTS={
 yan:['yan slate linen tunic','yan dark indigo denim trousers'],
 jan:['opaque cornflower-blue cotton'],
 jess:['bev approved swimwear opaque navy liner','bev approved usa swimwear blue straps','bev approved swimwear opaque red trim'],
};
const ASSET_PATH=/^\/api\/wardrobe\/assets\/[a-f0-9]{32}$/;
export function createWardrobeSwapper({T,root,model,loader,avatar}){
 const names=new Set(GARMENTS[avatar]??[]);
 let sequence=0,active=null,cover=null,outer=null;
 const bones=new Map();
 model.traverse(o=>{if(o.isBone)bones.set(o.name.toLowerCase(),o);});
 const bone=(...names)=>names.map(s=>bones.get(s)).find(Boolean);
 const pelvis=bone('mixamorighips','daz_g9_pelvis','daz_g9_hip');
 const chest=bone('mixamorigspine2','daz_g9_spine4','daz_g9_spine3');
 function outerMaterials(){
  const m=new Map();
  model.traverse(o=>{
   if(!o.isMesh)return;
   for(const n of [o.material].flat().filter(Boolean))if(names.has(String(n.name??'').toLowerCase()))m.set(n,n.visible);
  });
  return m;
 }
 function coverage(){
  if(cover)return cover;
  if(!pelvis||!chest)throw Error('This character does not support wardrobe swaps yet.');
  const frame=root.matrixWorld.clone().invert(),box=new T.Box3().setFromObject(model,true).applyMatrix4(frame),H=box.max.y-box.min.y;
  if(!Number.isFinite(H)||H<1||H>2.6)throw Error('This outfit cannot be fitted in the current pose.');
  const material=new T.MeshStandardMaterial({color:0x263632,roughness:.92,metalness:0});
  const g=new T.SphereGeometry(1,20,14),p=new T.Vector3(),parts=[];
  const base=(limb,y,sx,sy,sz,dx=0)=>{
   limb.getWorldPosition(p);root.worldToLocal(p);
   const part=new T.Mesh(g,material);part.name='Permanent opaque base layer';root.add(part);
   part.position.set(p.x+dx*H,box.min.y+y*H,p.z);
   part.scale.set(sx*H,sy*H,sz*H);
   limb.attach(part);part.visible=false;parts.push(part);
  };
  base(chest,.698,.139,.143,.108);
  base(pelvis,.530,.143,.098,.108);
  base(pelvis,.474,.088,.093,.087,-.065);base(pelvis,.474,.088,.093,.087,.065);
  return cover=parts;
 }
 function restore(){
  active?.removeFromParent();active=null;
  for(const p of cover??[])p.visible=false;
  for(const [m,v] of outer??[])m.visible=v;
 }
 return async function equip(item){
  const request=++sequence;
  if(!item){restore();return true;}
  const path=String(item.url??'');
  if(!ASSET_PATH.test(path)||!names.size)return false;
  let replacement;
  try{
   const response=await fetch(path,{credentials:'same-origin',cache:'no-store',redirect:'error'});
   if(!response.ok||response.headers.get('Content-Type')!=='model/gltf-binary')return false;
   const bytes=await response.arrayBuffer();
   if(bytes.byteLength<32||bytes.byteLength>8*1024*1024)return false;
   const gltf=await loader.parseAsync(bytes,location.origin);
   if(request!==sequence||gltf.animations.length)return false;
   root.updateWorldMatrix(true,true);
   replacement=fitOuterOutfit(T,gltf.scene,model);
   const clothing=outer??outerMaterials();
   if(!clothing.size)return false;
   const base=coverage();
   if(request!==sequence)return false;
   root.add(replacement);
   chest.attach(replacement);
   // Both safe layers are ready before the visual swap. No intermediate frame
   // can hide the current outfit without the opaque base and replacement.
   for(const p of base)p.visible=true;
   for(const m of clothing.keys())m.visible=false;
   active?.removeFromParent();
   active=replacement;outer=clothing;return true;
  }catch{
   replacement?.removeFromParent();return false;
  }
 };
}
