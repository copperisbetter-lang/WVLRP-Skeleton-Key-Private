const choices=Object.freeze([
 Object.freeze({code:'original',label:'Original',description:'The character’s current colors.',swatch:'#8cadb0'}),
 Object.freeze({code:'forest',label:'Forest',description:'Woodland green and muted trail colors.',swatch:'#5d7654'}),
 Object.freeze({code:'evening',label:'Evening',description:'Cool indigo and soft dusk colors.',swatch:'#64628e'}),
]);
export const CHARACTER_OUTFITS=choices;
export const CHARACTER_ANIMATIONS=Object.freeze({idle:'Idle',walk:'Walk',run:'Run'});
const codes=new Set(choices.map(o=>o.code));
const editorRoles=new Set(['master','editor']);
const garmentRoles=Object.freeze({
 'opaque cornflower-blue cotton':'primary',
 'navy canvas flat':'footwear',
 'muted blue toe stitch':'accent',
 'heather sage cotton t-shirt':'primary',
 'faded straight blue jeans':'secondary',
 'charcoal hiking sneaker upper':'footwear',
 'warm gray sneaker welt':'accent',
});
const variants=Object.freeze({
 forest:{primary:[.62,1.13,.44],secondary:[.76,.93,.69],footwear:[.70,1.04,.66],accent:[.85,1.05,.68]},
 evening:{primary:[.79,.76,1.18],secondary:[.72,.73,1.09],footwear:[.90,.77,1.15],accent:[.91,.78,1.14]},
});
const wardrobeByRoot=new WeakMap();
export function normalizeCharacterOutfit(value){return codes.has(value)?value:'original';}
export function canOpenCharacterEditor(profile){
 return !!profile&&(profile.canEditCharacter===true||profile.canEditCharacter!==false&&editorRoles.has(String(profile.role??'').toLowerCase()));
}
export function applyCharacterOutfit(model,outfit,{additionalGarments={}}={}){
 if(!model?.traverse)return 0;
 let list=wardrobeByRoot.get(model);
 if(!list){
  list=[];
  const visited=new Map();
  model.traverse(node=>{
   if(!node.isMesh||!node.material)return;
   const one=material=>{
    const name=String(material?.name??'').toLowerCase();
    const zone=Object.hasOwn(garmentRoles,name)?garmentRoles[name]:Object.hasOwn(additionalGarments,name)?additionalGarments[name]:null;
    if(!zone||!Object.hasOwn(variants.forest,zone)||material.transparent||material.opacity<.99||!material.color?.clone||!material.clone)return material;
    if(visited.has(material))return visited.get(material);
    const copy=material.clone();
    list.push({material:copy,base:copy.color.clone(),zone});
    visited.set(material,copy);
    return copy;
   };
   if(Array.isArray(node.material))node.material=node.material.map(one);
   else node.material=one(node.material);
  });
  wardrobeByRoot.set(model,list);
 }
 const palette=variants[normalizeCharacterOutfit(outfit)];
 for(const {material,base,zone} of list){
  const scale=palette?.[zone]??[1,1,1];
  material.color.setRGB(Math.min(1,base.r*scale[0]),Math.min(1,base.g*scale[1]),Math.min(1,base.b*scale[2]));
 }
 return list.length;
}
function el(tag,value,cls){
 const e=document.createElement(tag);
 if(value)e.textContent=value;
 if(cls)e.className=cls;
 return e;
}
function css(){
 if(document.getElementById('wild-character-editor-css'))return;
 const l=el('link');
 l.id='wild-character-editor-css';l.rel='stylesheet';
 l.href=new URL('./character-editor.css?v=1',import.meta.url).href;
 document.head.append(l);
}
function getClips(value){
 const input=typeof value==='function'?value():value;
 return (Array.isArray(input)?input:[]).map(v=>String(v).toLowerCase()).filter((v,i,a)=>Object.hasOwn(CHARACTER_ANIMATIONS,v)&&a.indexOf(v)===i);
}
export function mountCharacterEditor({
 controls,profile,clips=[],onOpen=()=>{},onClose=()=>{},onPreview=()=>{},onSaved=()=>{},fetcher=globalThis.fetch,
}={}){
 if(!controls||!canOpenCharacterEditor(profile))return null;
 css();
 let saved=normalizeCharacterOutfit(profile.outfit), draft=saved, animation='idle',opened=false,pending=false,destroyed=false;
 let previousFocus=null;
 const launch=el('button','Edit character','wild-character-launch');
 launch.type='button';launch.id='openCharacterEditor';launch.setAttribute('aria-expanded','false');
 const sheet=el('section',null,'wild-character-editor');
 sheet.id='wild-character-editor';sheet.hidden=true;
 sheet.setAttribute('role','region');sheet.setAttribute('aria-labelledby','wild-character-title');
 launch.setAttribute('aria-controls',sheet.id);
 const form=el('form',null,'wild-character-editor-form');
 const heading=el('header',null,'wild-character-editor-top');
 const title=el('h2','My character'); title.id='wild-character-title';
 const sub=el('p',profile.username?String(profile.username)+' · outfit and movement preview':'Outfit and movement preview','wild-character-editor-sub');
 const close=el('button','Close','wild-character-editor-close');
 close.type='button';
 const wardrobe=el('fieldset',null,'wild-character-editor-wardrobe');
 wardrobe.append(el('legend','Outfit'));
 const swatches=el('div',null,'wild-character-editor-swatches');wardrobe.append(swatches);
 const radios=choices.map(choice=>{
  const label=el('label',null,'wild-character-editor-choice');
  const input=el('input');input.type='radio';input.name='wild-character-outfit';input.value=choice.code;
  const marker=el('span',null,'wild-character-editor-dot');marker.style.setProperty('--swatch',choice.swatch);
  marker.setAttribute('aria-hidden','true');
  const name=el('span',choice.label);label.title=choice.description;
  label.append(input,marker,name);swatches.append(label);
  input.addEventListener('change',()=>{
   if(pending||!input.checked)return;
   draft=choice.code;note.textContent='';sync();preview();
  });
  return input;
 });
 const motion=el('label',null,'wild-character-editor-motion');
 const motionText=el('span','Preview movement');
 const select=el('select');select.name='wild-character-animation';
 motion.append(motionText,select);
 select.addEventListener('change',()=>{animation=select.value;preview();});
 const save=el('button','Save to game','wild-character-editor-save');save.type='submit';
 const footer=el('footer',null,'wild-character-editor-actions');
 const note=el('p',null,'wild-character-editor-status');
 note.setAttribute('role','status');note.setAttribute('aria-live','polite');
 footer.append(note,save);
 const caption=el('div');caption.append(title,sub);heading.append(caption,close);
 form.append(heading,wardrobe,motion,footer);sheet.append(form);
 controls.append(launch);document.body.append(sheet);
 function sync(){
  for(const r of radios){r.checked=r.value===draft;r.disabled=pending;}
  save.disabled=pending||draft===saved;close.disabled=pending;select.disabled=pending;
  save.textContent=pending?'Saving…':'Save to game';
  form.setAttribute('aria-busy',String(pending));
 }
 function setClips(){
  const c=getClips(clips);
  select.replaceChildren(...c.map(k=>{const o=el('option',CHARACTER_ANIMATIONS[k]);o.value=k;return o;}));
  motion.hidden=!c.length;
  animation=c.includes('idle')?'idle':c[0]??null;
  if(animation)select.value=animation;
 }
 function preview(){onPreview({outfit:draft,animation});}
 function hide({restoreFocus=true}={}){
  if(!opened||pending)return false;
  opened=false;sheet.hidden=true;launch.setAttribute('aria-expanded','false');
  draft=saved;animation=null;preview();onClose({outfit:saved});
  if(restoreFocus){
   const target=previousFocus?.isConnected&&!previousFocus.closest('details:not([open])')?previousFocus:
    launch.closest('details:not([open])')?.querySelector('summary')??launch;
   target.focus();
  }
  return true;
 }
 function show(){
  if(destroyed||opened)return;
  previousFocus=document.activeElement;opened=true;sheet.hidden=false;
  launch.setAttribute('aria-expanded','true');
  draft=saved;note.textContent='';setClips();sync();onOpen();preview();
  close.focus();
 }
 launch.addEventListener('click',show);close.addEventListener('click',()=>hide());
 const onKey=e=>{
  if(!opened||e.key!=='Escape'||pending)return;
  e.preventDefault();hide();
 };
 document.addEventListener('keydown',onKey);
 form.addEventListener('submit',async event=>{
  event.preventDefault();
  if(!opened||pending||draft===saved)return;
  pending=true;note.textContent='';sync();
  try{
   const r=await fetcher('/api/character',{
    method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({outfit:draft}),
   });
   let data;try{data=await r.json();}catch{}
   if(!r.ok)throw Error(data?.error??'Couldn’t save your outfit. Try again.');
   if(!codes.has(data?.profile?.outfit??data?.outfit))throw Error('The game did not confirm the outfit. Try again.');
   saved=data?.profile?.outfit??data.outfit;draft=saved;
   const updated={...profile,...data.profile,outfit:saved};
   onSaved(updated);
   note.textContent='Outfit saved to your game.';
  }catch(err){note.textContent=err?.message??'Couldn’t save your outfit. Try again.';}
  finally{pending=false;sync();}
 });
 return {show,hide,get outfit(){return saved;},dispose(){
  if(destroyed)return;
  destroyed=true;pending=false;hide({restoreFocus:false});
  document.removeEventListener('keydown',onKey);sheet.remove();launch.remove();
 }};
}
