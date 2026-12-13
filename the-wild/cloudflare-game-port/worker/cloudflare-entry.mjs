import game from './index.js';
import {publicKeySnapshot} from './cloudflare-public-keys.mjs';
import {outfitsInD1} from './staging-outfits.mjs';
const forbidden = (reason='unknown') => new Response('Private game test. Sign in through Cloudflare Access. Reference: '+reason+'.', {status:403,headers:{'cache-control':'no-store','x-robots-tag':'noindex'}});
const issuerPattern=/^https:\/\/[a-z0-9-]+\.cloudflareaccess\.com$/;
const base64url = (value) => Uint8Array.from(atob(value.replace(/-/g,'+').replace(/_/g,'/')), c=>c.charCodeAt(0));
const decode = (value) => JSON.parse(new TextDecoder().decode(base64url(value)));
const keyCache=new Map();
async function keysFor(issuer, force=false) {
 const cached=keyCache.get(issuer), ms=Date.now();
 if(cached&&cached.expires>ms&&(!force||cached.refreshAfter>ms)) return cached.keys;
 let keys;
 const controller=new AbortController();
 const timer=setTimeout(()=>controller.abort(),5000);
 try{
  const response=await fetch(issuer+'/cdn-cgi/access/certs',{redirect:'error',signal:controller.signal});
  if(!response.ok)throw new Error('Signing keys unavailable');
  ({keys}=await response.json());
  if(!Array.isArray(keys)||!keys.length)throw new Error('Invalid signature keys');
 }catch(error){
  if(issuer!==publicKeySnapshot.issuer||ms>=Date.parse(publicKeySnapshot.until))throw error;
  return publicKeySnapshot.keys;
 }finally{clearTimeout(timer);}
 keyCache.set(issuer,{keys,expires:ms+300000,refreshAfter:ms+30000});
 return keys;
}
export async function verifyAccess(request,env,loadKeys=keysFor,now=Math.floor(Date.now()/1000),trace=()=>{}) {
 const no=reason=>{trace(reason);return null;};
 const issuer=env.WILD_ACCESS_ISSUER, audience=env.WILD_ACCESS_AUD, owner=env.WILD_STAGE_OWNER;
 if(!issuerPattern.test(issuer)||!/^[a-f0-9]{64}$/.test(audience)||typeof owner!=='string'||!owner.includes('@'))return no('configuration');
 const token=request.headers.get('Cf-Access-Jwt-Assertion') ?? request.headers.get('Cookie')?.split(';').map(v=>v.trim()).find(v=>v.startsWith('CF_Authorization='))?.slice('CF_Authorization='.length);
 if(!token)return no('missing-proof');
 if(token.length>8192||!/^[-\w]+\.[-\w]+\.[-\w]+$/.test(token))return no('proof-format');
 try{
  const [h,p,s]=token.split('.');
  const header=decode(h), claim=decode(p);
  if(header.alg!=='RS256'||typeof header.kid!=='string')return no('proof-algorithm');
  if(claim.iss!==issuer)return no('proof-issuer');
  if(!Array.isArray(claim.aud)||!claim.aud.includes(audience))return no('proof-audience');
  if(!Number.isSafeInteger(claim.exp)||claim.exp<=now||(claim.nbf!==undefined&&(!Number.isSafeInteger(claim.nbf)||claim.nbf>now)))return no('proof-lifetime');
  if(typeof claim.email!=='string'||claim.email.trim().toLowerCase()!==owner.trim().toLowerCase())return no('proof-owner');
  if(typeof claim.sub!=='string'||!claim.sub)return no('proof-subject');
  const select=k=>k.kid===header.kid&&k.kty==='RSA'&&(!k.alg||k.alg==='RS256');
  trace('key-retrieval');
  const jwk=(await loadKeys(issuer)).find(select)??(await loadKeys(issuer,true)).find(select);
  if(!jwk)return no('verification-key');
  trace('key-import');
  const key=await crypto.subtle.importKey('jwk',jwk,{name:'RSASSA-PKCS1-v1_5',hash:'SHA-256'},false,['verify']);
  trace('proof-signature');
  if(!await crypto.subtle.verify('RSASSA-PKCS1-v1_5',key,base64url(s),new TextEncoder().encode(h+'.'+p)))return null;
  return claim.sub;
 }catch{return null;}
}
// Ask the same, fixed Cloudflare Access application to validate the
// browser's session when an upstream token variant has no usable user claim.
// Do not derive this URL from request headers or follow redirects.
async function verifiedSession(req,env) {
 const origin='https://the-wild-game-staging.copperisbetter.workers.dev';
 if(new URL(req.url).origin!==origin || typeof env.WILD_STAGE_OWNER!=='string')return null;
 const cookie=req.headers.get('Cookie')?.split(';').map(v=>v.trim()).find(v=>v.startsWith('CF_Authorization='))?.slice('CF_Authorization='.length);
 const value=cookie??req.headers.get('Cf-Access-Jwt-Assertion');
 if(!value||value.length>8192||!/^[-\w]+\.[-\w]+\.[-\w]+$/.test(value))return null;
 try {
  const proof=await fetch(origin+'/cdn-cgi/access/get-identity',{headers:{Cookie:'CF_Authorization='+value,'Cache-Control':'no-store'},redirect:'manual',signal:AbortSignal.timeout(5000)});
  if(!proof.ok || !proof.headers.get('content-type')?.includes('json'))return null;
  const id=await proof.json();
  if(typeof id?.email!=='string'||id.email.trim().toLowerCase()!==env.WILD_STAGE_OWNER.trim().toLowerCase())return null;
  return typeof id.user_uuid==='string'&&id.user_uuid?id.user_uuid:null;
 }catch{return null;}
}
export default {
 async fetch(req,env,ctx){
  let reason='proof-decoding';
  let subject=await verifyAccess(req,env,undefined,undefined,value=>{reason=value;});
  // Some Workers receive a provider-verified Access context instead of a forwarded assertion.
  if(!subject && ctx?.access?.aud===env.WILD_ACCESS_AUD && typeof ctx.access.getIdentity==='function' && typeof env.WILD_STAGE_OWNER==='string'){
   try{
    const identity=await ctx.access.getIdentity();
    const sub=identity?.user_uuid??identity?.id??ctx.access.sub;
    if(typeof identity?.email==='string' && identity.email.trim().toLowerCase()===env.WILD_STAGE_OWNER.trim().toLowerCase() && typeof sub==='string'&&sub)subject=sub;
   }catch{/* fail closed */}
  }
  if(!subject)subject=await verifiedSession(req,env);
  if(!subject)return forbidden(reason);
  const hdr=new Headers(req.headers);
  hdr.delete('oai-authenticated-user-id');
  hdr.delete('oai-authenticated-user-email');
  hdr.set('oai-authenticated-user-id', 'cloudflare-access:'+subject);
  hdr.set('oai-authenticated-user-email','staging-verified-owner');
  const result=await game.fetch(new Request(req,{headers:hdr}),{...env,OUTFITS:env.OUTFITS??outfitsInD1(env.DB)},ctx);
  const out=new Response(result.body,result);
  out.headers.set('Cache-Control','private, no-store');
  out.headers.set('X-Robots-Tag','noindex');
  return out;
 }
};
