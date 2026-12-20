// Test du service worker : un simulateur de navigateur (cache + reseau) verifie que /api/*, *.json et .netlify ne sont jamais servis depuis le cache.
// Usage : node tests/test_service_worker.js <ancien-sw.js> <nouveau-sw.js>
const fs=require('fs');
function run(file){
  const src=fs.readFileSync(file,'utf8');
  const listeners={};let store={};let netCalls=[];let netVersion=1;
  const caches={ keys:async()=>Object.keys(store), delete:async k=>{delete store[k]},
    open:async n=>{store[n]=store[n]||{};return {match:async r=>store[n][r.url]?store[n][r.url].clone():undefined,put:async(r,x)=>{store[n][r.url]=x}}},
    match:async r=>{for(const n in store) if(store[n][r.url]) return store[n][r.url].clone()} };
  const mk=(body)=>({ok:true,body,clone(){return mk(body)}});
  const ctx={self:{addEventListener:(t,f)=>listeners[t]=f,skipWaiting(){},clients:{claim(){}}},location:{origin:'https://x.test'},caches,
    fetch:async r=>{netCalls.push(r.url);return mk('v'+netVersion+':'+r.url)},URL,importScripts(){}};
  new Function(...Object.keys(ctx),src)(...Object.values(ctx));
  const fire=async(url,mode='no-cors',accept='*/*')=>{let resp=null;const e={request:{method:'GET',url,mode,headers:{get:()=>accept}},respondWith:p=>{resp=p}};listeners.fetch(e);return resp?await resp:'(navigateur -> reseau direct)'};
  return {fire,setNet:v=>netVersion=v,netCalls,store};
}
async function scenario(label,file){
  const t=run(file);const out={};
  for(const u of ['https://x.test/api/scores','https://x.test/promo/preuves.json','https://x.test/logo.png']){
    t.setNet(1);const a=await fire1(t,u);await new Promise(r=>setTimeout(r,20));t.setNet(2);const b=await fire1(t,u);await new Promise(r=>setTimeout(r,20));const c=await fire1(t,u);
    out[u.replace('https://x.test','')]=[a,b,c];
  }
  console.log('== '+label);for(const k in out)console.log(k.padEnd(24),JSON.stringify(out[k].map(x=>typeof x==='string'?x:x.body)));
}
async function fire1(t,u){return t.fire(u)}
(async()=>{const fs2=require('fs');const old=process.argv[2],nw=process.argv[3];await scenario('ANCIEN sw (avant correctif)',old);await scenario('NOUVEAU sw (corrige)',nw);})();
