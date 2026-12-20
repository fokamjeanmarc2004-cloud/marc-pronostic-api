importScripts('https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.sw.js');
const V='cm-v2';
self.addEventListener('install',e=>{self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;const u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
/* Donnees vivantes (scores, votes, JSON) : jamais mises en cache, le navigateur va directement sur le reseau. */
if(u.pathname.indexOf('/api/')===0||u.pathname.indexOf('/.netlify/')===0||/\.json$/.test(u.pathname))return;
const html=r.mode==='navigate'||(r.headers.get('accept')||'').includes('text/html');
if(html){e.respondWith(fetch(r).then(x=>{const c=x.clone();caches.open(V).then(h=>h.put(r,c));return x}).catch(()=>caches.match(r).then(x=>x||caches.match('/404.html'))))}
else{/* Fichiers statiques : on repond avec la copie locale (rapide) mais on la rafraichit toujours en arriere-plan. */
e.respondWith(caches.open(V).then(c=>c.match(r).then(hit=>{const net=fetch(r).then(y=>{if(y.ok)c.put(r,y.clone());return y}).catch(()=>hit);return hit||net})))}});
