import {pbkdf2,scrypt,timingSafeEqual} from 'node:crypto';
import {Buffer} from 'node:buffer';
import {wardrobe} from './wardrobe.mjs';
const enc=new TextEncoder(), DAY=86400, TTL=14*DAY, ROUNDS=600000;
const reserved=new Set(['kyresearcher','jan','jess']);
const cabinHome='https://yan-portrait-viewer.copperisbetter.chatgpt.site/cabin/';
const cabinEditors=new Set(['jan','jess']);
const editorCharacter=account=>account?.role==='editor'&&cabinEditors.has(account.id)?account.id:null;
const editorNames=['jan','jess'];
const outfits=new Set(['original','forest','evening']);
// Owner email verified against this Site's allowlist. The Site gateway
// strips client claims and supplies the signed-in visitor identity.
const verifiedOwner=req=>{
 const subject=req.headers.get('oai-authenticated-user-id');
 const email=req.headers.get('oai-authenticated-user-email');
 return subject&&email?.trim().toLowerCase()==='copperisbetter@gmail.com'?subject:null;
};
const fakeSalt='8cd39526f52e18443d9f9d455cf9ceae';
const headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'same-origin'};
const now=()=>Math.floor(Date.now()/1000);
const random=(n)=>Buffer.from(crypto.getRandomValues(new Uint8Array(n))).toString('hex');
const digest=async t=>Buffer.from(await crypto.subtle.digest('SHA-256',enc.encode(t))).toString('hex');
// Use a supported memory-hard KDF at the hosted edge. Production Workers
// cap PBKDF2 below the earlier prototype's local-only iteration setting.
const SCRYPT={N:16384,r:8,p:5,maxmem:32*1024*1024};
const keyFor=(pass,salt)=>new Promise((resolve,reject)=>scrypt(pass,Buffer.from(salt,'hex'),32,SCRYPT,(e,k)=>e?reject(e):resolve(k)));
const oldKeyFor=(pass,salt)=>new Promise((resolve,reject)=>pbkdf2(pass,Buffer.from(salt,'hex'),ROUNDS,32,'sha256',(e,k)=>e?reject(e):resolve(k)));
const json=(data,status=200,h={})=>Response.json(data,{status,headers:{...headers,...h}});
const secureUrl=u=>u.protocol==='https:';
const cookieName=u=>secureUrl(u)?'__Host-wild_session':'wild_dev_session';
const cookie=(u,token='',max=TTL)=>cookieName(u)+'='+token+'; Path=/; HttpOnly; SameSite=Lax; Max-Age='+max+(secureUrl(u)?'; Secure':'');
function sessionToken(req,u){
 const name=cookieName(u)+'=';
 const t=req.headers.get('Cookie')?.split(';').map(x=>x.trim()).find(x=>x.startsWith(name))?.slice(name.length);
 return t&&/^[a-f0-9]{64}$/.test(t)?t:null;
}
export const parseUsername=v=>typeof v==='string'&&/^[A-Za-z0-9_]{3,24}$/.test(v.trim())?v.trim():null;
const validPassword=p=>typeof p==='string'&&Array.from(p).length>=12&&enc.encode(p).length<=256;
async function readBody(req){
 if(!(req.headers.get('Content-Type')??'').toLowerCase().startsWith('application/json'))return null;
 if(Number(req.headers.get('Content-Length')??0)>4096)return null;
 const reader=req.body?.getReader();
 if(!reader)return null;
 const chunks=[];let size=0;
 try{
  for(;;){const {done,value}=await reader.read();if(done)break;size+=value.length;
   if(size>4096){void reader.cancel();return null;}chunks.push(value);}
  const o=JSON.parse(Buffer.concat(chunks,size).toString('utf8'));
  return o&&typeof o==='object'&&!Array.isArray(o)?o:null;
 }catch{return null;}
}
function expose(row){
 if(!row)return null;
 const profile={username:row.username,avatar:row.role==='master'?'yan':editorCharacter(row)??row.avatar};
 if(row.role==='master'||row.role==='editor')Object.assign(profile,{role:row.role,outfit:row.outfit??'original',canEditCharacter:true});
 return profile;
}
async function profile(req,u,db){
 const t=sessionToken(req,u);
 if(!t)return null;
 const row=await db.prepare('SELECT a.username AS id,a.display_name AS username,a.avatar,r.role,r.site_subject,c.outfit FROM wild_sessions s JOIN wild_accounts a ON a.username=s.username LEFT JOIN wild_roles r ON r.username=a.username LEFT JOIN wild_character_outfits c ON c.username=a.username WHERE s.token_hash=? AND s.expires_at>?').bind(await digest(t),now()).first();
 if(row?.role==='master'&&(!row.site_subject||row.site_subject!==verifiedOwner(req)))return null;
 return row;
}
async function accountHash(password){
 const salt=random(16);
 return {salt,hash:'s1:'+(await keyFor(password,salt)).toString('hex')};
}
async function passwordMatches(row,password){
 const legacy=!!row&&!row.password_hash.startsWith('s1:');
 const actual=await (legacy?oldKeyFor:keyFor)(password,row?.salt??fakeSalt);
 const expected=row?Buffer.from(legacy?row.password_hash:row.password_hash.slice(3),'hex'):Buffer.alloc(32);
 return actual.length===expected.length&&timingSafeEqual(actual,expected)&&!!row;
}
async function canAttempt(req,db,action){
 const t=now(),slot=Math.floor(t/900);
 const ip=req.headers.get('CF-Connecting-IP')??'local';
 const key=await digest('wild-rate:'+action+':'+slot+':'+ip);
 const row=await db.prepare('INSERT INTO wild_rate (key,hits,expires_at) VALUES (?,1,?) ON CONFLICT(key) DO UPDATE SET hits=hits+1 RETURNING hits').bind(key,(slot+1)*900).first();
 return row?.hits<=(['register','master/setup','staff/setup'].includes(action)?10:25);
}
async function establish(req,u,db,user){
 const token=random(32), old=sessionToken(req,u), t=now();
 const a=[db.prepare('INSERT INTO wild_sessions (token_hash,username,expires_at) VALUES (?,?,?)').bind(await digest(token),user,t+TTL),db.prepare('DELETE FROM wild_sessions WHERE expires_at<=?').bind(t),db.prepare('DELETE FROM wild_rate WHERE expires_at<=?').bind(t)];
 if(old)a.push(db.prepare('DELETE FROM wild_sessions WHERE token_hash=?').bind(await digest(old)));
 await db.batch(a);
 return cookie(u,token);
}
const redirect=(path)=>new Response(null,{status:302,headers:{...headers,Location:path}});
function playTarget(u,account){
 const editor=editorCharacter(account);
 if(editor){
  const destination=u.searchParams.get('destination');
  const lakeDeepLink=['spawn','view','mode','wardrobe'].some(k=>u.searchParams.has(k));
  if(destination==='cabin'||destination!=='lake'&&!lakeDeepLink){
   const start=new URL(cabinHome);start.searchParams.set('player',editor);
   if(outfits.has(account.outfit)&&account.outfit!=='original')start.searchParams.set('outfit',account.outfit);
   return start.href;
  }
 }
 if(account?.role==='master'){
  const destination=u.searchParams.get('destination');
  const lakeDeepLink=['spawn','view','mode','wardrobe'].some(k=>u.searchParams.has(k));
  if(destination==='cabin'||destination!=='lake'&&!lakeDeepLink)return cabinHome;
 }
 const next=new URL('/dad-fishing/overnight.html',u);
 const wardrobeSection=u.searchParams.get('wardrobe');
 if((account?.role==='master'||account?.role==='editor')&&['upload','stored'].includes(wardrobeSection))next.searchParams.set('wardrobe',wardrobeSection);
 for(const k of ['spawn','view','mode','rev']){
  const v=u.searchParams.get(k);if(v&&/^[a-zA-Z0-9_-]{1,48}$/.test(v))next.searchParams.set(k,v);
 }
 return next.pathname+next.search;
}
async function api(req,u,db,storage){
 const p=u.pathname;
 if(p==='/api/wardrobe'||p.startsWith('/api/wardrobe/'))return wardrobe(req,u,db,storage,await profile(req,u,db),{json,readBody,now,random,canAttempt});
 if(p==='/api/session'&&req.method==='GET')return json({profile:expose(await profile(req,u,db))});
 if(p==='/api/master/eligibility'&&req.method==='GET'){
  if(!verifiedOwner(req))return json({eligible:false});
  const row=await db.prepare("SELECT role FROM wild_roles WHERE username='kyresearcher'").first();
  return json({eligible:true,active:row?.role==='master'});
 }
 if(p==='/api/staff'&&req.method==='GET'){
  if((await profile(req,u,db))?.role!=='master')return json({error:'Master account required.'},403);
  const rows=await db.prepare("SELECT a.username,r.role FROM wild_accounts a LEFT JOIN wild_roles r ON r.username=a.username WHERE a.username IN ('jan','jess')").all();
  return json({accounts:editorNames.map(username=>{const row=rows.results?.find(r=>r.username===username);return {username,role:'editor',active:row?.role==='editor',usernameTaken:!!row&&!row.role};})});
 }
 if(!['/api/register','/api/login','/api/logout','/api/master/setup','/api/staff/setup','/api/character'].includes(p))return json({error:'Not found.'},404);
 if(req.method!=='POST')return json({error:'Method not allowed.'},405,{Allow:'POST'});
 if(req.headers.get('Origin')!==u.origin||req.headers.get('Sec-Fetch-Site')==='cross-site')return json({error:'Open The Wild directly and try again.'},403);
 if(p==='/api/logout'){
  const t=sessionToken(req,u);if(t)await db.prepare('DELETE FROM wild_sessions WHERE token_hash=?').bind(await digest(t)).run();
  return json({ok:true},200,{'Set-Cookie':cookie(u,'',0)});
 }
 if(p==='/api/character'){
  const actor=await profile(req,u,db);
  if(!actor||!['master','editor'].includes(actor.role))return json({error:'Character editing is not enabled for this account.'},403);
  const body=await readBody(req);
  if(!outfits.has(body?.outfit))return json({error:'Choose one of the listed outfits.'},400);
  await db.prepare('INSERT INTO wild_character_outfits (username,outfit,updated_at) VALUES (?,?,?) ON CONFLICT(username) DO UPDATE SET outfit=excluded.outfit,updated_at=excluded.updated_at').bind(actor.id,body.outfit,now()).run();
  return json({profile:expose({...actor,outfit:body.outfit})});
 }
 if(p==='/api/master/setup'||p==='/api/staff/setup'){
  const master=p==='/api/master/setup',subject=master?verifiedOwner(req):null;
  if(master?!subject:(await profile(req,u,db))?.role!=='master')return json({error:'The verified master account is required.'},403);
  const body=await readBody(req), password=body?.password, username=master?'kyresearcher':parseUsername(body?.username)?.toLowerCase();
  if(!validPassword(password)||(!master&&!editorNames.includes(username)))return json({error:'Choose a password of at least 12 characters for an eligible account.'},400);
  if(!await canAttempt(req,db,master?'master/setup':'staff/setup'))return json({error:'Too many attempts. Try again in a few minutes.'},429);
  const role=master?'master':'editor',avatar=master?(body?.avatar==='female'?'female':'male'):'female';
  const row=await db.prepare('SELECT a.username,a.avatar,a.salt,a.password_hash,r.role FROM wild_accounts a LEFT JOIN wild_roles r ON r.username=a.username WHERE a.username=?').bind(username).first();
  if(row?.role)return json({error:master?'This master account is already active. Sign in instead.':'This editor account is already active.'},409);
  if(row){
   if(!master||!await passwordMatches(row,password))return json({error:'That player name is already in use. No existing account was changed.'},409);
   await db.prepare('INSERT OR IGNORE INTO wild_roles(username,role,site_subject) VALUES (?,?,?)').bind(username,role,subject).run();
  }else{
   const {salt,hash}=await accountHash(password);
   // Plain INSERT makes a conflicting account abort the entire D1 batch.
   await db.batch([
    db.prepare('INSERT INTO wild_accounts (username,display_name,avatar,salt,password_hash,created_at) VALUES (?,?,?,?,?,?)').bind(username,username,avatar,salt,hash,now()),
    db.prepare('INSERT INTO wild_roles(username,role,site_subject) VALUES (?,?,?)').bind(username,role,subject)
   ]);
  }
  const value=expose({id:username,username,avatar:row?.avatar??avatar,role});
  if(master)return json({profile:value},201,{'Set-Cookie':await establish(req,u,db,username)});
  return json({profile:value},201);
 }
 const body=await readBody(req), display=parseUsername(body?.username), password=body?.password;
 if(!display||!validPassword(password))return json({error:'Use 3–24 letters, numbers or underscores for your username and at least 12 characters for your password.'},400);
 const username=display.toLowerCase(), mode=p.slice('/api/'.length);
 if(mode==='register'&&reserved.has(username))return json({error:'That username is reserved. Choose a different one.'},409);
 if(!await canAttempt(req,db,mode))return json({error:'Too many attempts. Try again in a few minutes.'},429);
 if(mode==='register'){
  const avatar=body.avatar;
  if(avatar!=='male'&&avatar!=='female')return json({error:'Choose one of the starter characters.'},400);
  const {salt,hash}=await accountHash(password);
  const result=await db.prepare('INSERT OR IGNORE INTO wild_accounts (username,display_name,avatar,salt,password_hash,created_at) VALUES (?,?,?,?,?,?)').bind(username,display,avatar,salt,hash,now()).run();
  if(result.meta.changes!==1)return json({error:'That username is unavailable. Pick a different one or sign in.'},409);
  return json({profile:{username:display,avatar}},201,{'Set-Cookie':await establish(req,u,db,username)});
 }
 const row=await db.prepare('SELECT a.username AS id,a.display_name AS username,a.avatar,a.salt,a.password_hash,r.role,r.site_subject,c.outfit FROM wild_accounts a LEFT JOIN wild_roles r ON r.username=a.username LEFT JOIN wild_character_outfits c ON c.username=a.username WHERE a.username=?').bind(username).first();
 if(!await passwordMatches(row,password)||row.role==='master'&&row.site_subject!==verifiedOwner(req))return json({error:'That username or password didn’t match.'},401);
 return json({profile:expose(row)},200,{'Set-Cookie':await establish(req,u,db,username)});
}
export default {async fetch(req,env){
 const u=new URL(req.url), path=u.pathname;
 try{
  if(path==='/api/health'&&req.method==='GET'){
   if(!env.DB?.prepare)return json({ready:false,reason:'account-storage-unavailable'},503);
   try{
    await env.DB.prepare('SELECT 1 FROM wild_accounts LIMIT 1').first();
    await env.DB.prepare('SELECT 1 FROM wild_sessions LIMIT 1').first();
    await env.DB.prepare('SELECT 1 FROM wild_rate LIMIT 1').first();
    await env.DB.prepare('SELECT 1 FROM wild_roles LIMIT 1').first();
    await env.DB.prepare('SELECT 1 FROM wild_character_outfits LIMIT 1').first();
    await env.DB.prepare('SELECT 1 FROM wild_wardrobe LIMIT 1').first();
    return json({ready:true,wardrobeReady:!!env.OUTFITS?.get});
   }catch{
    return json({ready:false,reason:'account-storage-not-ready'},503);
   }
  }
  if(path.startsWith('/api/'))return api(req,u,env.DB,env.OUTFITS).catch(e=>{
   console.error('Wild accounts:',String(e?.message??'unexpected error').slice(0,230));
   return json({error:'Sign-in is temporarily unavailable. Please try again.'},503);
  });
  if(path==='/play'){
   const account=await profile(req,u,env.DB);
   return redirect(account?playTarget(u,account):'/signin'+u.search);
  }
  if(path==='/'||path==='/index.html'||path==='/signin'){
   const account=await profile(req,u,env.DB);
   if(account)return redirect(playTarget(u,account));
   let entry=await env.ASSETS.fetch(new Request(new URL('/welcome',u),{method:'GET'}));
   if(entry.status===404)entry=await env.ASSETS.fetch(new Request(new URL('/welcome.html',u),{method:'GET'}));
   const h=new Headers(entry.headers);Object.entries(headers).forEach(([k,v])=>h.set(k,v));
   h.set('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'self'; frame-ancestors 'none'");
   return new Response(req.method==='HEAD'?null:entry.body,{status:entry.status,headers:h});
  }
  if(req.method==='GET'||req.method==='HEAD'){
   if(path.endsWith('/'))return env.ASSETS.fetch(new Request(new URL(path+'index.html'+u.search,u),req));
   if(!path.split('/').at(-1).includes('.')){
    const found=await env.ASSETS.fetch(req);
    if(found.status===404)return env.ASSETS.fetch(new Request(new URL(path+'.html'+u.search,u),req));
    return found;
   }
  }
  return env.ASSETS.fetch(req);
 }catch{return json({error:'The Wild is temporarily unavailable. Please try again.'},503);}
}};
