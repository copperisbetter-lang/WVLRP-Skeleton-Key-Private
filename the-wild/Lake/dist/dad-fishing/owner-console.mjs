// Presentation adapter for authenticated owner gameplay. This module performs no
// account or server mutations; role authorization for any server calls lives on the server.
export const ownerEligible=profile=>profile?.role==='master';
const groups=[
 {name:'World views',hint:'Jump to a landmark or switch to an inspection camera.',items:[
  {key:'cabinHome',title:'Return to my cabin'},
  {key:'campAsYan',title:'Test Dad’s camp as Yan'},
  {key:'openWardrobe',title:'Outfit uploads and swaps'},
  {key:'shore',title:'Shore overlook',id:'shore'},
  {key:'aerial',title:'Aerial lake view',id:'air',hiddenOK:true,inspectFallback:true},
  {key:'cliff',title:'Cliff edge',id:'cliff'},
  {key:'beach',title:'Beach and visitors',id:'beachCastView'},
  {key:'sandcastles',title:'Sandcastles',id:'sandcastleView'},
  {key:'cave',title:'Underwater cave',id:'caveTest',hiddenOK:true},
 ]},
 {name:'Characters and encounters',hint:'The same actions as the scene controls, gathered together.',items:[
  {key:'dad',title:'Dad’s fishing spot',match:/^Dad[’']s fishing spot$/i},
  {key:'dadBite',title:'Preview a bite',match:/^Preview a bite$/i},
  {key:'dadCatch',title:'Preview a catch',match:/^Preview a catch$/i},
  {key:'dadCamp',title:'Dad: pack up for camp',match:/^Dad: pack up for camp$/i},
  {key:'jenny',title:'Jenny’s lemonade stand',id:'jennyView'},
  {key:'hearJenny',title:'Hear Jenny',selector:'.jenny-hear'},
  {key:'findGuide',title:'Find walking guide',id:'walkingGuideView'},
  {key:'followGuide',title:'Follow guide',selector:'.walk-guide-tag'},
  {key:'stopGuide',title:'Stop following',selector:'.walk-guide-stop'},
  {key:'kids',title:'Kids at play',match:/^(Replay )?kids at play$/i,liveLabel:true},
 ]},
 {name:'Camera and movement',hint:'Select a view or hold an arrow to move. Hold Dive or Surface when in the water.',items:[
  {key:'walk',title:'Return to walk controls',id:'walk'},
  {key:'camera',title:'Character / first-person view',match:/^View: (character|first person)$/i,liveLabel:true,stay:true},
  {key:'joystick',title:'Show / hide joystick',id:'joystickToggle',liveLabel:true,stay:true},
  {key:'zoomIn',title:'Zoom in'},
  {key:'zoomOut',title:'Zoom out'},
  {key:'zoomReset',title:'Reset zoom'},
  {key:'forward',title:'↑ Forward',hold:true},
  {key:'left',title:'← Left',hold:true},
  {key:'right',title:'→ Right',hold:true},
  {key:'back',title:'↓ Back',hold:true},
  {key:'submerge',title:'Dive',hold:true},
  {key:'rise',title:'Surface',hold:true},
 ]},
 {name:'Sound and graphics',hint:'Settings apply to the lake in this tab.',items:[
  {key:'lakeSound',title:'Lake sound',id:'lakeSound',liveLabel:true,stay:true},
  {key:'panorama',title:'Toggle panorama',id:'photoToggle',hiddenOK:true,stay:true},
  {key:'photo',title:'Load local panorama photo',id:'choosePhoto',hiddenOK:true,stay:true},
  {key:'credits',title:'Sound credits',id:'lakeAudioCredit',stay:true},
 ]},
];
export const ownerActions=Object.freeze(groups.flatMap(g=>g.items.map(x=>x.key)));
const styles=`
.wo-console[hidden],.wo-console [hidden]{display:none!important}
.wo-console{color:#fbf1d4;font:500 14px/1.4 system-ui,sans-serif;position:fixed;z-index:13;inset:0;pointer-events:none;isolation:isolate}
.wo-console *{box-sizing:border-box}
.wo-console button,.wo-console input,.wo-console select{font:inherit}
.wo-console button{background:#284b3e;color:inherit;border:1px solid #b4c1a176;border-radius:9px;padding:8px 11px;min-width:44px;min-height:44px;font-size:13px;cursor:pointer;touch-action:manipulation;font-weight:600}
.wo-console button:hover:not(:disabled){background:#355e4b}
.wo-console button:focus-visible,.wo-console input:focus-visible,.wo-console select:focus-visible{outline:2px solid #f8d58a;outline-offset:2px}
.wo-console button:disabled{opacity:.51;cursor:default}
.wo-console .wo-open{pointer-events:auto;position:absolute;top:calc(47px + env(safe-area-inset-top));left:calc(10px + env(safe-area-inset-left));box-shadow:0 2px 8px #0d201d5c}
body:has(.walk-guide-stop:not([hidden])) .wo-console .wo-open{top:calc(105px + env(safe-area-inset-top))}
.wo-console .wo-panel{pointer-events:auto;position:absolute;top:calc(48px + env(safe-area-inset-top));left:calc(10px + env(safe-area-inset-left));width:min(425px,calc(100vw - 20px - env(safe-area-inset-left) - env(safe-area-inset-right)));max-height:calc(100dvh - 105px - env(safe-area-inset-top) - env(safe-area-inset-bottom));overflow:auto;overscroll-behavior:contain;border:1px solid #c9d3a17a;border-radius:13px;background:#18332cf7;box-shadow:0 10px 32px #081f19a3}
.wo-console .wo-header{position:sticky;top:0;background:#18332c;z-index:1;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 12px;border-bottom:1px solid #b4c1a135}
.wo-console .wo-header h2{font:700 18px/1.15 Georgia,serif;margin:1px 0 3px}
.wo-console .wo-header p,.wo-console .wo-hint{margin:0;color:#e2e5c7;font-size:13px}
.wo-console details{border-bottom:1px solid #b4c1a135}
.wo-console details>summary{min-height:44px;cursor:pointer;padding:12px 13px;font-weight:650;touch-action:manipulation}
.wo-console .wo-section{padding:0 11px 12px}
.wo-console .wo-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;padding-top:8px}
.wo-console .wo-grid button[data-hold]{touch-action:none}
.wo-console .wo-grid button[aria-pressed=true]{border-color:#f1d99b;background:#3c604d}
.wo-console .wo-settings{margin-top:10px;display:grid;gap:9px}
.wo-console .wo-settings label{display:flex;align-items:center;justify-content:space-between;gap:9px}
.wo-console .wo-settings select{color:inherit;background:#284b3e;border:1px solid #b4c1a176;border-radius:8px;padding:6px;min-height:44px;max-width:185px}
.wo-console .wo-staff{display:grid;gap:7px;grid-template-columns:repeat(2,minmax(0,1fr));align-items:end}
.wo-console .wo-staff label{display:grid;gap:4px}
.wo-console .wo-staff input,.wo-console .wo-staff select{min-width:0;min-height:44px;color:inherit;background:#284b3e;border:1px solid #b4c1a176;border-radius:8px;padding:7px}
.wo-console .wo-staff button,.wo-console .wo-staff p{grid-column:1/-1;margin:0}
.wo-console .wo-staff p{color:#ffe6aa;margin-bottom:3px;font-size:13px}
.wo-console .wo-settings input[type=range]{width:120px;max-width:37vw;accent-color:#f5d88e;min-height:44px}
.wo-console .wo-message{min-height:22px;margin:0;padding:8px 12px;color:#ffe6aa;font-size:13px}
`;
const normalize=s=>String(s??'').replace(/\s+/g,' ').trim();
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v));
export function normalizeOwnerSettings(initial={}){
 const graphics=['auto','performance','full'].includes(initial.graphics)?initial.graphics:'auto';
 const i=Number(initial.fieldOfView);
 const fieldOfView=initial.fieldOfView!=null&&Number.isFinite(i)?clamp(Math.round(i),35,80):55;
 return {graphics,fieldOfView};
}
export function findOwnerTarget(spec,controls,doc){
 if(spec.id)return doc.getElementById(spec.id);
 if(spec.selector)return doc.querySelector(spec.selector);
 if(spec.match)return [...(controls?.querySelectorAll('button')??[])].find(x=>spec.match.test(normalize(x.textContent)))??null;
 return null;
}
const unavailable=(source,hiddenOK)=>!source||source.disabled||(!hiddenOK&&(source.hidden||source.closest('[hidden]')));
export function mountOwnerConsole({
 controls,profile,actions={},onSettings=null,initialSettings,document:doc=globalThis.document,view=doc?.defaultView,fetchStaff=globalThis.fetch?.bind(globalThis),
}={}){
 if(!ownerEligible(profile)||!doc?.body||!controls)return null;
 const previous=doc.getElementById('wildOwnerConsole');
 if(previous)return previous.ownerConsole??null;
 const el=(tag,cl,text)=>{const n=doc.createElement(tag);if(cl)n.className=cl;if(text)n.textContent=text;return n;};
 const btn=(text,cl)=>{const b=el('button',cl,text);b.type='button';return b;};
 const css=el('style',null,styles);css.setAttribute('data-owner-console-css','');doc.head.append(css);
 const root=el('div','wo-console');root.id='wildOwnerConsole';
 const opener=btn('Owner menu','wo-open');opener.id='wildOwnerMenu';opener.setAttribute('aria-expanded','false');opener.setAttribute('aria-controls','wildOwnerPanel');
 const panel=el('section','wo-panel');panel.id='wildOwnerPanel';panel.hidden=true;panel.setAttribute('role','dialog');panel.setAttribute('aria-labelledby','wildOwnerTitle');
 const title=el('div');const heading=el('h2',null,'Owner menu');heading.id='wildOwnerTitle';
 title.append(heading,el('p',null,'Stacey Lake · private controls'));
 const close=btn('Close');close.setAttribute('aria-label','Close owner menu');
 const head=el('div','wo-header');head.append(title,close);panel.append(head);
 const message=el('p','wo-message');message.setAttribute('role','status');message.setAttribute('aria-live','polite');
 const rows=new Map(),held=new Map();
 let settings=normalizeOwnerSettings(initialSettings),observer=null,focusBefore=null,statusTimer=0,dead=false;
 let clearStaffSecret=()=>{};
 const cancelStatus=()=>{if(statusTimer&&view?.clearTimeout)view.clearTimeout(statusTimer);statusTimer=0;};
 const setMessage=(s)=>{cancelStatus();message.textContent=s;if(view?.setTimeout)statusTimer=view.setTimeout(()=>{message.textContent='';statusTimer=0;},4200);};
 function release(key,pointer){
  if(!held.has(key)||pointer!=null&&held.get(key)!==pointer)return;
  held.delete(key);actions.setHeld?.(key,false);rows.get(key)?.button.setAttribute('aria-pressed','false');
 }
 function releaseAll(){for(const key of Array.from(held.keys()))release(key);}
 function update(){
  for(const {spec,button} of rows.values()){
   const source=findOwnerTarget(spec,controls,doc);
   const hasAction=typeof actions[spec.key]==='function';
   const needsHook=spec.inspectFallback&&doc.documentElement?.hasAttribute('data-visitor-walk');
   const canHold=typeof actions.setHeld==='function';
   button.disabled=spec.hold?!canHold:!hasAction&&(needsHook||!!unavailable(source,spec.hiddenOK));
   let t=spec.liveLabel&&source?normalize(source.textContent):spec.title;
   if(spec.key==='camera'&&t==='View: character')t='Use first person';
   if(spec.key==='camera'&&t==='View: first person')t='Show my character';
   if(spec.key==='joystick')t=t.charAt(0).toUpperCase()+t.slice(1).toLowerCase();
   if(button.textContent!==t)button.textContent=t;
   if(!spec.hold){
    const pressed=source?.getAttribute('aria-pressed');
    if(pressed)button.setAttribute('aria-pressed',pressed);
    else button.removeAttribute('aria-pressed');
   }
   if(!hasAction&&spec.hold&&!canHold)button.title='Not available in this game view';
   else if(button.disabled&&source?.hidden)button.title='Move close to this character to use this action';
   else if(button.disabled)button.title='Waiting for this scene action to become available';
   else button.removeAttribute('title');
  }
 }
 function setOpen(open,{restoreFocus=true}={}){
  if(dead)return;
  panel.hidden=!open;opener.hidden=open;opener.setAttribute('aria-expanded',String(open));
  if(open){focusBefore=doc.activeElement;update();close.focus({preventScroll:true});}
  else{releaseAll();clearStaffSecret();if(restoreFocus)opener.focus({preventScroll:true});else{
   // Avoid leaving keyboard input on a hidden button after a camera shortcut.
   doc.activeElement?.blur?.();
  }}
 }
 function activation(spec){
  if(dead)return;
  const f=actions[spec.key];
  let result;
  try{
   if(typeof f==='function')result=f();
   else{
    const source=findOwnerTarget(spec,controls,doc);
    if((spec.inspectFallback&&doc.documentElement?.hasAttribute('data-visitor-walk'))||unavailable(source,spec.hiddenOK)){setMessage('This action is not available right now.');update();return;}
    result=source.click();
   }
  }catch(e){setMessage(e instanceof Error?e.message:'The game could not run that action.');return;}
  if(result===false){setMessage('This action is not available in the current game view.');update();return;}
  if(result?.then)void result.then(ok=>{
   if(ok===false)setMessage('This action is not available in the current game view.');
   else if(!spec.stay)setOpen(false,{restoreFocus:false});
  }).catch(()=>setMessage('The game could not run that action.'));
  else if(!spec.stay)setOpen(false,{restoreFocus:false});
  update();
 }
 function addHold(b,spec){
  b.dataset.hold='';b.setAttribute('aria-pressed','false');
  function start(pointer){
   if(held.has(spec.key)||!actions.setHeld)return;
   held.set(spec.key,pointer);b.setAttribute('aria-pressed','true');actions.setHeld(spec.key,true);
  }
  b.addEventListener('pointerdown',e=>{
   if(e.button!==0)return;
   e.preventDefault();b.setPointerCapture?.(e.pointerId);start(e.pointerId);
  });
  for(const type of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(type,e=>release(spec.key,e.pointerId));
  b.addEventListener('keydown',e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();start('keyboard');}});
  b.addEventListener('keyup',e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();release(spec.key,'keyboard');}});
  b.addEventListener('blur',()=>release(spec.key));
 }
 for(const [i,g] of groups.entries()){
  const details=el('details');details.open=i===0;
  details.append(el('summary',null,g.name));
  const section=el('div','wo-section');section.append(el('p','wo-hint',g.hint));
  const grid=el('div','wo-grid');
  for(const spec of g.items){
   // Do not show dead debug buttons if the caller did not opt into hooks.
   if((spec.hold&&!actions.setHeld)||(!spec.hold&&!spec.id&&!spec.match&&!spec.selector&&!actions[spec.key]))continue;
   const b=btn(spec.title);b.dataset.action=spec.key;
   if(spec.hold)addHold(b,spec);else b.addEventListener('click',()=>activation(spec));
   rows.set(spec.key,{spec,button:b});grid.append(b);
  }
  section.append(grid);
  if(i===3&&typeof onSettings==='function'){
   const pref=el('div','wo-settings');
   const graphicsWrap=el('label',null,'Graphics quality');
   const graphics=el('select');graphics.setAttribute('aria-label','Graphics quality');
   for(const [val,label] of [['auto','Adaptive'],['performance','Performance'],['full','Full resolution']]){
    const option=el('option',null,label);option.value=val;graphics.append(option);
   }
   graphics.value=settings.graphics;graphicsWrap.append(graphics);pref.append(graphicsWrap);
   const fovWrap=el('label');const fovTitle=el('span',null,'Field of view · '+settings.fieldOfView+'°');
   const field=el('input');field.type='range';field.min='35';field.max='80';field.step='1';field.value=String(settings.fieldOfView);field.setAttribute('aria-label','Field of view');
   fovWrap.append(fovTitle,field);pref.append(fovWrap);
   let revision=0;
   function save(patch){
    const old=settings,next=normalizeOwnerSettings({...settings,...patch}),task=++revision;
    settings=next;fovTitle.textContent='Field of view · '+settings.fieldOfView+'°';
    const fail=()=>{if(task!==revision)return;settings=old;graphics.value=old.graphics;field.value=String(old.fieldOfView);fovTitle.textContent='Field of view · '+old.fieldOfView+'°';setMessage('Could not apply that setting.');};
    try{
     const result=onSettings({...next});
     if(result===false)fail();
     else if(result?.then)void result.then(ok=>{if(ok===false)fail();}).catch(fail);
    }catch{fail();}
   }
   graphics.addEventListener('change',()=>save({graphics:graphics.value}));
   field.addEventListener('input',()=>save({fieldOfView:field.value}));
   section.append(pref);
  }
  details.append(section);panel.append(details);
 }
 if(typeof fetchStaff==='function'){
  const details=el('details');details.append(el('summary',null,'Editor accounts'));
  const section=el('div','wo-section');
  section.append(el('p','wo-hint','Set the first password for Jan or Jess. Active accounts cannot be overwritten here.'));
  const form=el('form','wo-staff');
  const userLabel=el('label',null,'Editor');
  const user=el('select');user.name='username';user.required=true;userLabel.append(user);
  const who=['Jan','Jess'];
  for(const name of who){const option=el('option',null,name);option.value=name;user.append(option);}
  const passLabel=el('label',null,'New password');
  const password=el('input');password.name='password';password.type='password';password.minLength=12;password.maxLength=256;password.required=true;
  password.autocomplete='new-password';passLabel.append(password);
  const create=btn('Activate editor account');create.type='submit';
  const notice=el('p');notice.setAttribute('role','status');
  form.append(userLabel,passLabel,notice,create);section.append(form);details.append(section);panel.append(details);
  const active=new Map();let loaded=false,working=false,reading=false;
  clearStaffSecret=()=>{password.value='';};
  function lock(){
   const currentActive=active.get(user.value.toLowerCase())===true;
   user.disabled=reading||working;
   password.disabled=!loaded||reading||working||currentActive;
   create.disabled=password.disabled;
   if(currentActive&&!working&&!reading)notice.textContent=user.value+' already has an active editor account.';
  }
  async function refreshStaff(){
   if(reading||dead)return;
   reading=true;lock();notice.textContent='Checking editor accounts…';
   try{
    const r=await fetchStaff('/api/staff',{credentials:'same-origin',cache:'no-store',headers:{Accept:'application/json'}});
    if(!r.ok)throw new Error('unavailable');
    const {accounts}=await r.json();
    if(!Array.isArray(accounts))throw new Error('bad response');
    active.clear();
    for(const a of accounts){
     const key=typeof a?.username==='string'?a.username.toLowerCase():'';
     if(who.some(x=>x.toLowerCase()===key)&&a.active!==false&&a.active!==0)active.set(key,true);
    }
    loaded=true;
    const counts=who.map(name=>name+': '+(active.get(name.toLowerCase())?'active':'not set up'));
    notice.textContent=counts.join(' · ');
   }catch{loaded=false;notice.textContent='Could not check editor accounts. Close and reopen this section to retry.';}
   finally{reading=false;if(!dead)lock();}
  }
  details.addEventListener('toggle',()=>{if(details.open)void refreshStaff();else clearStaffSecret();});
  user.addEventListener('change',()=>{clearStaffSecret();notice.textContent='';lock();});
  form.addEventListener('submit',async e=>{
   e.preventDefault();
   if(!loaded||working||reading||active.get(user.value.toLowerCase())||!who.includes(user.value)||password.value.length<12)return;
   const username=user.value,secret=password.value;clearStaffSecret();
   working=true;lock();notice.textContent='Activating '+username+'…';
   try{
    const r=await fetchStaff('/api/staff/setup',{method:'POST',credentials:'same-origin',cache:'no-store',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({username,password:secret})});
    if(r.status===409){
     active.set(username.toLowerCase(),true);notice.textContent=username+' already has an active editor account.';return;
    }
    if(!r.ok){notice.textContent='Could not activate '+username+'. Check the password requirements and try again.';return;}
    active.set(username.toLowerCase(),true);
    notice.textContent=username+' is active and can sign in as an editor.';
   }catch{notice.textContent='Could not confirm account activation. Reopen this section to check before retrying.';loaded=false;}
   finally{working=false;if(!dead)lock();}
  });
  lock();
 }
 panel.append(message);root.append(opener,panel);doc.body.append(root);
 const onKeys=e=>{if(e.key==='Escape'&&!panel.hidden){e.preventDefault();e.stopPropagation();setOpen(false);}};
 const checkVisibility=()=>{if(doc.hidden)releaseAll();};
 const updateWhileOpen=()=>{if(!panel.hidden)update();};
 const outside=e=>{if(!panel.hidden&&!root.contains(e.target))setOpen(false,{restoreFocus:false});};
 opener.addEventListener('click',()=>setOpen(true));close.addEventListener('click',()=>setOpen(false));
 doc.addEventListener('keydown',onKeys,true);doc.addEventListener('pointerdown',outside,true);
 doc.addEventListener('visibilitychange',checkVisibility);view?.addEventListener?.('blur',releaseAll);
 const MO=view?.MutationObserver??globalThis.MutationObserver;
 if(MO){
  observer=new MO(updateWhileOpen);
  observer.observe(controls,{childList:true,characterData:true,attributes:true,attributeFilter:['disabled','hidden','aria-pressed'],subtree:true});
  for(const spec of groups.flatMap(g=>g.items)){const source=findOwnerTarget(spec,controls,doc);
   if(source&&!controls.contains(source))observer.observe(source,{childList:true,characterData:true,attributes:true,attributeFilter:['disabled','hidden','aria-pressed'],subtree:true});
  }
 }
 const api={root,open:()=>setOpen(true),close:()=>setOpen(false),refresh:update,get settings(){return {...settings};},
  destroy(){
   if(dead)return;
   if(root.contains(doc.activeElement)&&focusBefore&&!root.contains(focusBefore))focusBefore.focus?.({preventScroll:true});
   releaseAll();clearStaffSecret();dead=true;cancelStatus();observer?.disconnect();root.remove();css.remove();delete root.ownerConsole;
   doc.removeEventListener('keydown',onKeys,true);doc.removeEventListener('pointerdown',outside,true);
   doc.removeEventListener('visibilitychange',checkVisibility);view?.removeEventListener?.('blur',releaseAll);
  }
 };
 root.ownerConsole=api;update();return api;
}
