const MAX_BYTES=8*1024*1024;
const JSON_BYTES=1024*1024;
const ID=/^[a-f0-9]{1,128}$/;
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const acceptedRoles=new Set(['master','editor']);
export const MAX_WARDROBE_UPLOAD_BYTES=MAX_BYTES;
export const wardrobeEligible=profile=>acceptedRoles.has(profile?.role);
const textDecoder=new TextDecoder('utf-8',{fatal:true});

export function wardrobeFilename(value){
 const input=String(value??'').split(/[\\/]/).at(-1).normalize('NFC').replace(/[\u0000-\u001f\u007f]/g,'').trim();
 if(!/\.glb$/i.test(input)||input.length<=4)throw new Error('Choose a .glb clothing file.');
 return input.slice(0,-4).slice(0,108)+'.glb';
}
const allowedRequiredExtensions=new Set([
 'KHR_materials_anisotropy','KHR_materials_clearcoat','KHR_materials_dispersion','KHR_materials_emissive_strength',
 'KHR_materials_ior','KHR_materials_iridescence','KHR_materials_sheen','KHR_materials_specular','KHR_materials_transmission',
 'KHR_materials_unlit','KHR_materials_volume','KHR_mesh_quantization','KHR_texture_transform','EXT_texture_webp',
]);
function validateStructure(json){
 if(!json||typeof json!=='object'||Array.isArray(json)||json.asset?.version!=='2.0')throw new Error('Use a garment exported as glTF 2.0 binary (.glb).');
 if(!Array.isArray(json.meshes)||!json.meshes.length||!Array.isArray(json.nodes)||!json.nodes.length||!Array.isArray(json.scenes)||!json.scenes.length){
  throw new Error('This file does not contain a clothing mesh.');
 }
 if(json.nodes.length>500||json.meshes.length>250||json.scenes.length>30)throw new Error('That clothing scene is too complex for a mobile overlay.');
 if(json.animations?.length||json.skins?.length||json.nodes.some(n=>n&&own(n,'skin')))throw new Error('Export the clothing alone as a rigid mesh without a skeleton or animation.');
 if(json.cameras?.length||json.extensions?.KHR_lights_punctual||json.nodes.some(n=>n?.extensions?.KHR_lights_punctual))throw new Error('Export only the garment, without lights or cameras.');
 const buffers=json.buffers??[],images=json.images??[];
 if(!Array.isArray(buffers)||!Array.isArray(images)||buffers.some(b=>!b||own(b,'uri'))||images.some(i=>!i||own(i,'uri')||!Number.isInteger(i.bufferView))){
  throw new Error('Embed all geometry and texture images in the .glb. Linked files are not supported.');
 }
 for(const name of (json.extensionsRequired??[]))if(!allowedRequiredExtensions.has(name))throw new Error('Remove required compression or unsupported extensions before exporting the clothing.');
 const accessors=json.accessors??[];
 let vertices=0,primitives=0;
 for(const m of json.meshes){
  if(!m||!Array.isArray(m.primitives)||!m.primitives.length)throw new Error('The clothing mesh is incomplete.');
  for(const p of m.primitives){
   const pos=p?.attributes?.POSITION;
   if(!p||!Number.isInteger(pos)||!accessors[pos]||accessors[pos].type!=='VEC3'||(p.mode!==undefined&&![4,5,6].includes(p.mode))){
    throw new Error('Use a triangle mesh for the clothing overlay.');
   }
   const count=accessors[pos].count;
   if(!Number.isInteger(count)||count<3||own(p.attributes,'JOINTS_0')||own(p.attributes,'WEIGHTS_0')||p.targets?.length){
    throw new Error('Use a fixed clothing mesh without bones or morphs.');
   }
   vertices+=count;primitives++;
  }
 }
 if(vertices>200000||primitives>300)throw new Error('Reduce the garment to 200,000 vertices or fewer for mobile.');
 // Walk every node once and reject cycles, shared children and dangling links.
 const visited=new Set(),visiting=new Set(),parents=new Set();
 function walk(i){
  if(!Number.isInteger(i)||i<0||i>=json.nodes.length||visiting.has(i))throw new Error('The clothing scene has an invalid node hierarchy.');
  if(visited.has(i))return;
  const n=json.nodes[i];if(!n||typeof n!=='object'||Array.isArray(n))throw new Error('The clothing scene has an invalid node hierarchy.');
  if(own(n,'mesh')&&(!Number.isInteger(n.mesh)||!json.meshes[n.mesh]))throw new Error('Invalid clothing mesh reference.');
  if(n.children!==undefined&&!Array.isArray(n.children))throw new Error('The clothing scene has an invalid node hierarchy.');
  visiting.add(i);
  for(const child of n.children??[]){
   if(parents.has(child))throw new Error('The clothing scene has an invalid node hierarchy.');
   parents.add(child);walk(child);
  }
  visiting.delete(i);visited.add(i);
 }
 for(let i=0;i<json.nodes.length;i++)walk(i);
 const sceneIndex=json.scene??0;
 const scene=json.scenes[sceneIndex];
 if(!Number.isInteger(sceneIndex)||!scene||!Array.isArray(scene.nodes)||!scene.nodes.length||
    scene.nodes.some(i=>!Number.isInteger(i)||!json.nodes[i]||parents.has(i))){
  throw new Error('The clothing is missing its root scene.');
 }
 const stack=[...scene.nodes];let seenMesh=false;
 while(stack.length){const n=json.nodes[stack.pop()];if(own(n,'mesh')){seenMesh=true;break;}stack.push(...n.children??[]);}
 if(!seenMesh)throw new Error('The default scene does not contain the clothing mesh.');
 return {vertices,primitives,buffers};
}
export function verifyWardrobeGlb(bytes){
 if(!(bytes instanceof ArrayBuffer)||bytes.byteLength>MAX_BYTES||bytes.byteLength<28)throw new Error('Select a valid .glb clothing file up to 8 MiB.');
 const view=new DataView(bytes);
 if(view.getUint32(0,true)!==0x46546c67||view.getUint32(4,true)!==2||view.getUint32(8,true)!==bytes.byteLength){
  throw new Error('The file is not a complete glTF 2.0 binary (.glb).');
 }
 let offset=12,json=null,binBytes=-1,chunks=0;
 while(offset<bytes.byteLength){
  if(offset+8>bytes.byteLength)throw new Error('The .glb file ends early.');
  const count=view.getUint32(offset,true),type=view.getUint32(offset+4,true),start=offset+8;
  if(count%4!==0||count>bytes.byteLength-start)throw new Error('The .glb file contains a broken chunk.');
  if(chunks===0&&type===0x4e4f534a){
   if(count>JSON_BYTES)throw new Error('The clothing file contains too much scene metadata.');
   try{json=JSON.parse(textDecoder.decode(new Uint8Array(bytes,start,count)));}
   catch{throw new Error('The .glb scene metadata is unreadable.');}
  }else if(chunks===1&&type===0x004e4942)binBytes=count;
  else throw new Error('Export a standard .glb with one scene and one embedded data chunk.');
  chunks++;offset=start+count;
 }
 const {vertices,primitives,buffers}=validateStructure(json);
 if(binBytes<0||buffers.length!==1||!Number.isInteger(buffers[0]?.byteLength)||buffers[0].byteLength<1||
    buffers[0].byteLength>binBytes||binBytes-buffers[0].byteLength>3)throw new Error('The clothing file is missing complete embedded geometry.');
 return {vertices,primitives};
}
function normalizeItem(entry){
 if(!entry||typeof entry.id!=='string'||!ID.test(entry.id)||typeof entry.name!=='string')return null;
 const size=Number(entry.size);if(!Number.isInteger(size)||size<1||size>MAX_BYTES)return null;
 return {id:entry.id,name:entry.name.slice(0,112),size,createdAt:entry.createdAt??null};
}
export function wardrobeAssetPath(id){
 if(typeof id!=='string'||!ID.test(id))throw new Error('Invalid wardrobe item.');
 return '/api/wardrobe/assets/'+id;
}
const formatBytes=n=>n>=1024*1024?(n/1024/1024).toFixed(1)+' MiB':Math.max(1,Math.round(n/1024))+' KiB';
const cssText=`
.ww-wardrobe{grid-column:1/-1;flex:1 1 100%;text-align:left;min-width:0;max-width:560px;color:#fff5dd;background:#1d372e;border:1px solid #a7b8878c;border-radius:10px;font:500 13px/1.45 system-ui;overscroll-behavior:contain}
.ww-wardrobe[hidden],.ww-wardrobe [hidden]{display:none!important}
.ww-wardrobe summary{min-height:44px;padding:11px;cursor:pointer;touch-action:manipulation;font-size:14px;font-weight:700}
.ww-wardrobe button{min-height:44px;padding:7px 10px;border-radius:7px;font:600 13px system-ui;background:#325747;color:#fff5dd;border:1px solid #c0ca9a8c;touch-action:manipulation;cursor:pointer}
.ww-wardrobe button:disabled{opacity:.53;cursor:default}
.ww-wardrobe :focus-visible{outline:2px solid #f0ce85;outline-offset:2px}
.ww-wardrobe button,.ww-wardrobe input{max-width:100%;min-width:0}
.ww-shortcuts{display:flex;flex-wrap:wrap;gap:5px;flex-basis:100%}
.ww-shortcuts button{min-height:44px;flex:1 1 auto}
.ww-wardrobe [data-active="true"]{border-color:#f0ce85}
.ww-body{display:grid;gap:7px;padding:0 10px 9px}
.ww-wardrobe p,.ww-wardrobe h3{margin:0}
.ww-wardrobe h3{font-size:14px}
.ww-wardrobe form,.ww-wardrobe label{display:grid;gap:3px;min-width:0}
.ww-wardrobe input[type=file]{font:inherit;color:inherit;width:100%;min-height:44px;padding:3px 2px;border:1px solid #fffffe60;border-radius:7px}
.ww-wardrobe input::file-selector-button{font:600 12px system-ui;color:inherit;background:#284a3e;padding:7px 5px;margin-right:5px;border:0;border-radius:5px;min-height:35px}
.ww-items{list-style:none;margin:0;padding:0;display:grid;gap:4px;max-height:210px;overflow:auto}
.ww-items li{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:6px;padding:3px 0;border-top:1px solid #ffffff21}
.ww-name{overflow-wrap:anywhere}
.ww-size{color:#d4e2c5;font-size:12px}
.ww-status{color:#ffe4a5;min-height:1.4em}
`;
function ensureCSS(doc){
 if(doc.getElementById('wildWardrobeStyles'))return;
 const sheet=doc.createElement('style');sheet.id='wildWardrobeStyles';sheet.textContent=cssText;doc.head.append(sheet);
}
async function responseMessage(r,fallback){
 try{const data=await r.json();if(typeof data?.error==='string'&&data.error.trim())return data.error.slice(0,185);}catch{}
 return fallback;
}
/**
 * Authenticated clothing library. onEquip(null) restores the original outfit;
 * onEquip({id,name,size,createdAt,url}) asks the scene to swap clothing
 * atomically after fitting, without ever removing permanent coverage.
 * Returning false/rejecting keeps the current attire and reports a failure.
 */
export function mountWardrobeUpload({
 controls,profile,onEquip,mode='game',doc=globalThis.document,fetcher=globalThis.fetch?.bind(globalThis),
}={}){
 if(!wardrobeEligible(profile)||!controls?.append||!doc?.createElement||typeof fetcher!=='function')return null;
 const existing=controls.querySelector?.('.ww-wardrobe');
 if(existing?.wardrobe)return existing.wardrobe;
 ensureCSS(doc);
 const el=(tag,cls,value)=>{const e=doc.createElement(tag);if(cls)e.className=cls;if(value)e.textContent=value;return e;};
 const button=(label,type='button')=>{const e=el('button',null,label);e.type=type;return e;};
 const root=el('details','ww-wardrobe');root.dataset.mode=mode==='editor'?'editor':'game';
 const head=el('summary',null,'Clothing uploads'),wrap=el('div','ww-body');
 const help=el('p',null,'Upload a clothes-only .glb, up to 8 MiB. Use a fixed mesh with embedded textures, no bones or animation. Your current outfit stays on until the replacement is ready. The original outfit is always available.');
 const form=el('form'),label=el('label',null,'Clothing file (.glb)'),file=el('input');
 file.type='file';file.accept='.glb,model/gltf-binary';file.required=true;file.name='outfit';
 const upload=button('Upload & save outfit','submit');
 const status=el('p','ww-status');status.setAttribute('role','status');status.setAttribute('aria-live','polite');
 const listTitle=el('h3',null,'Stored clothing'),list=el('ul','ww-items');
 listTitle.setAttribute('tabindex','-1');
 list.setAttribute('aria-label','Stored clothing');
 const remove=button('Keep original');remove.hidden=true;
 const retry=button('Refresh wardrobe');retry.hidden=true;
 const shortcutBar=el('div','ww-shortcuts'),uploadShortcut=button('Upload outfit'),storedShortcut=button('Stored clothing');
 shortcutBar.append(uploadShortcut,storedShortcut);
 label.append(file);form.append(label,upload);
 const uploader=el('section'),stored=el('section');
 uploader.append(help,form);stored.append(listTitle,list,remove);
 wrap.append(status,uploader,stored,retry);root.append(head,wrap);controls.append(shortcutBar,root);

 let items=[],equipped=null,pending=false,loaded=false,dead=false,draw=0,mountedOutfit=undefined;
 function say(value){status.textContent=value;}
 function render(){
  if(dead)return;
  file.disabled=pending||!loaded;upload.disabled=pending||!loaded;
  remove.hidden=equipped===null;remove.disabled=pending;
  retry.hidden=loaded;retry.disabled=pending;
  list.replaceChildren();
  if(!items.length){list.append(el('li',null,loaded?'No clothing uploads yet.':'Wardrobe not loaded.'));return;}
  for(const item of items){
   const row=el('li');const meta=el('div','ww-name',item.name);
   meta.append(el('div','ww-size',formatBytes(item.size)));
   const b=button(equipped===item.id?'Equipped':'Swap outfit');
   b.setAttribute('aria-pressed',String(equipped===item.id));
   b.setAttribute('aria-label',equipped===item.id?item.name+' is equipped':'Swap to '+item.name);
   b.disabled=pending||equipped===item.id;
   b.addEventListener('click',()=>void setEquipped(item.id));
   row.append(meta,b);list.append(row);
  }
 }
 async function applyPreview(item){
  if(typeof onEquip!=='function'||dead)return true;
  const id=item?.id??null,serial=++draw;
  try{
   const result=await onEquip(item?{...item,url:wardrobeAssetPath(item.id)}:null);
   if(serial!==draw||dead)return false;
   if(result===false)throw new Error('Preview rejected');
   mountedOutfit=id;return true;
  }catch{
   if(serial!==draw||dead)return false;
   say('Saved, but that outfit couldn’t be fitted here. The current outfit stays on.');
   return false;
  }
 }
 async function refresh(){
  if(dead||pending)return;
  pending=true;say('Loading wardrobe…');render();
  try{
   const r=await fetcher('/api/wardrobe',{method:'GET',cache:'no-store',credentials:'same-origin',headers:{Accept:'application/json'}});
   if(!r.ok)throw new Error(await responseMessage(r,'The wardrobe could not load.'));
   const data=await r.json();
   if(!Array.isArray(data?.items))throw new Error('The wardrobe did not return valid clothing data.');
   if(dead)return;
   items=data.items.map(normalizeItem).filter(Boolean);
   equipped=items.some(i=>i.id===data.equipped)?data.equipped:null;
   loaded=true;
   const item=items.find(i=>i.id===equipped)??null;
   say('');
   if((item||mountedOutfit!==undefined)&&mountedOutfit!==equipped)await applyPreview(item);
  }catch(e){if(!dead){loaded=false;say(e?.message??'Could not load the wardrobe.');}}
  finally{pending=false;render();}
 }
 async function setEquipped(id){
  if(dead||pending||!loaded||id!==null&&!items.some(i=>i.id===id))return;
  pending=true;render();say(id?'Fitting the replacement outfit…':'Restoring the original outfit…');
  const prior=equipped, before=items.find(i=>i.id===prior)??null, item=items.find(i=>i.id===id)??null;
  try{
   if(!await applyPreview(item))return;
   const r=await fetcher('/api/wardrobe/equip',{method:'POST',cache:'no-store',credentials:'same-origin',
    headers:{Accept:'application/json','Content-Type':'application/json'},body:JSON.stringify({id})});
   if(!r.ok)throw new Error(await responseMessage(r,'Could not change the outfit.'));
   if(dead)return;
   equipped=id;
   say(id?'Swapped to '+item.name+'.':'The original outfit is back on.');
  }catch(e){
   if(!dead){if(!await applyPreview(before))await applyPreview(null);say(e?.message??'Could not change the outfit.');}
  }finally{pending=false;render();}
 }
 async function save(){
  if(dead||pending||!loaded)return;
  const selected=file.files?.[0];
  if(!selected){say('Choose a clothes-only .glb first.');return;}
  let filename;
  try{
   filename=wardrobeFilename(selected.name);
   if(selected.size<28||selected.size>MAX_BYTES)throw new Error('Choose a .glb clothing file up to 8 MiB.');
  }catch(e){say(e.message);file.value='';return;}
  pending=true;say('Checking clothing file…');render();
  try{
   const bytes=await selected.arrayBuffer();
   verifyWardrobeGlb(bytes);
   if(dead)return;
   say('Saving clothing…');
   const r=await fetcher('/api/wardrobe',{method:'POST',body:bytes,cache:'no-store',credentials:'same-origin',
    headers:{'Content-Type':'model/gltf-binary','X-Outfit-Name':encodeURIComponent(filename.toWellFormed?.()??filename),Accept:'application/json'}});
   if(!r.ok)throw new Error(await responseMessage(r,'Could not save the clothing.'));
   const item=normalizeItem((await r.json())?.item);
   if(!item)throw new Error('The clothing was uploaded, but its saved item could not be verified. Refresh the wardrobe before retrying.');
   if(dead)return;
   items=[item,...items.filter(i=>i.id!==item.id)];file.value='';say('Clothing saved. Choose Swap outfit to try it on.');
  }catch(e){if(!dead){file.value='';say(e?.message??'Could not save the clothing.');}}
  finally{pending=false;render();}
 }
 form.addEventListener('submit',e=>{e.preventDefault();e.stopPropagation();void save();});
 remove.addEventListener('click',()=>void setEquipped(null));retry.addEventListener('click',()=>void refresh());
 function open(which='stored',{focus=true}={}){
  const uploading=which==='upload';
  const details=controls.closest?.('details');
  if(details)details.open=true;
  root.open=true;
  uploader.hidden=!uploading;stored.hidden=uploading;
  uploadShortcut.setAttribute('aria-pressed',String(uploading));
  storedShortcut.setAttribute('aria-pressed',String(!uploading));
  if(focus){const aiming=uploading?file:listTitle;aiming.scrollIntoView?.({block:'nearest'});aiming.focus?.();}
 }
 uploadShortcut.addEventListener('click',()=>open('upload'));
 storedShortcut.addEventListener('click',()=>open('stored'));
 const api={root,open,refresh,destroy(){dead=true;draw++;file.value='';root.remove();shortcutBar.remove();delete root.wardrobe;},

  get equipped(){return equipped;},get items(){return items.map(x=>({...x}));}};
 root.wardrobe=api;render();void refresh();
 return api;
}
