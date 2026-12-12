'use strict';
const form=document.querySelector('#master'),status=document.querySelector('#status');
async function ready(){
 try{
  const r=await fetch('/api/master/eligibility',{cache:'no-store'});
  const data=await r.json();
  if(!r.ok)throw Error();
  if(!data.eligible){status.textContent='Open this page while signed in to the private Site as its owner.';return;}
  if(data.active){status.textContent='kyresearcher is already active. Sign in with your game password.';return;}
  status.textContent='Choose your game password here.';form.hidden=false;
 }catch{status.textContent='Couldn’t check owner access. Refresh the page to try again.';}
}
form.addEventListener('submit',async e=>{
 e.preventDefault();
 const button=form.querySelector('button'),pw=document.querySelector('#password');
 button.disabled=true;status.textContent='Setting up your account…';
 try{
  const r=await fetch('/api/master/setup',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({password:pw.value,avatar:'male'})});
  const data=await r.json();
  if(!r.ok)throw Error(data.error??'Couldn’t set up the account.');
  pw.value='';location.assign('/play');
 }catch(e){status.textContent=e.message;button.disabled=false;}
});
void ready();
