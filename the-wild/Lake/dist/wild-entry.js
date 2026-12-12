'use strict';
const $=id=>document.getElementById(id);
const form=$('entry-form'), username=$('username'),pw=$('password'), issue=$('account-error'),submit=$('submit');
const kept=new URLSearchParams();
for(const k of ['destination','spawn','view','mode','rev']){
 const v=new URLSearchParams(location.search).get(k);if(v&&/^[A-Za-z0-9_-]{1,48}$/.test(v))kept.set(k,v);
}
const wardrobe=new URLSearchParams(location.search).get('wardrobe');
if(wardrobe==='upload'||wardrobe==='stored')kept.set('wardrobe',wardrobe);
const query=kept.size?'?'+kept.toString():'';
$('guest').href='/dad-fishing/overnight.html'+query;
let mode='register';
function message(s){issue.textContent=s;issue.hidden=!s;}
function setMode(next){
 mode=next;
 const creating=mode==='register';
 $('choose-register').setAttribute('aria-pressed',String(creating));
 $('choose-signin').setAttribute('aria-pressed',String(!creating));
 $('characters').hidden=!creating;
 $('characters').disabled=!creating;
 $('username-help').hidden=!creating;$('password-help').hidden=!creating;
 pw.autocomplete=creating?'new-password':'current-password';
 form.action='/api/'+mode;
 submit.textContent=creating?'Create account & play':'Sign in & play';
 message('');
}
$('choose-register').onclick=()=>setMode(kept.has('wardrobe')?'login':'register');
$('choose-signin').onclick=()=>setMode('login');
$('reveal').onclick=()=>{
 const shown=pw.type==='password';
 pw.type=shown?'text':'password';$('reveal').textContent=shown?'Hide':'Show';
 $('reveal').setAttribute('aria-pressed',String(shown));
};
form.addEventListener('submit',async e=>{
 e.preventDefault();if(submit.disabled)return;
 message('');submit.disabled=true;submit.textContent='One moment…';
 try{
  const details={username:username.value.trim(),password:pw.value,avatar:form.elements.avatar?.value};
  const r=await fetch('/api/'+mode,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(details)});
  const result=await r.json();
  if(!r.ok)throw new Error(result.error??'Try again in a moment.');
  location.assign('/play'+query);
 }catch(err){message(err instanceof SyntaxError?'Sign-in is temporarily unavailable.':err.message);submit.disabled=false;submit.textContent=mode==='register'?'Create account & play':'Sign in & play';}
});
setMode(kept.has('wardrobe')?'login':'register');

fetch('/api/session',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(s=>{if(s?.profile)location.replace('/play'+query);}).catch(()=>{});

fetch('/api/master/eligibility',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(s=>{if(s?.eligible&&!s.active)document.querySelector('#master-link').hidden=false;}).catch(()=>{});
