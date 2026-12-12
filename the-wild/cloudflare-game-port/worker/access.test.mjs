import {test} from 'node:test';
import assert from 'node:assert/strict';
import worker,{verifyAccess} from './cloudflare-entry.mjs';
const env={WILD_ACCESS_ISSUER:'https://test.cloudflareaccess.com',WILD_ACCESS_AUD:'a'.repeat(64),WILD_STAGE_OWNER:'owner@example.test'};
const now=1720000000;
const key=await crypto.subtle.generateKey({name:'RSASSA-PKCS1-v1_5',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['verify','sign']);
const jwk=await crypto.subtle.exportKey('jwk',key.publicKey);jwk.kid='first';
const b64=x=>Buffer.from(x).toString('base64url');
const issue=async(overrides={})=>{
 const head=b64(JSON.stringify({alg:'RS256',kid:'first'}));
 const claim=b64(JSON.stringify({iss:env.WILD_ACCESS_ISSUER,aud:[env.WILD_ACCESS_AUD],email:'owner@example.test',sub:'owner',exp:now+60,...overrides}));
 const sig=await crypto.subtle.sign('RSASSA-PKCS1-v1_5',key.privateKey,new TextEncoder().encode(head+'.'+claim));
 return new Request('https://example.test/',{headers:{'Cf-Access-Jwt-Assertion':[head,claim,b64(sig)].join('.')}});
};
test('verified owner identity only', async()=>{
 assert.equal(await verifyAccess(await issue(),env,async()=>[jwk],now),'owner');
 for(const change of [{email:'other@example.test'},{aud:['other']},{exp:now},{nbf:now+1}]){
  assert.equal(await verifyAccess(await issue(change),env,async()=>[jwk],now),null);
 }
});
test('staging is closed without verified identity even for assets',async()=>{
 for(const path of ['/', '/cabin/r87-a.bin','/dad-fishing/overnight.html','/camp/','/api/master/setup']){
  const out=await worker.fetch(new Request('https://example.test'+path),env,{});
  assert.equal(out.status,403);
 }
});
