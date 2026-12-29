// Guarda la pagina para que el tablero abra sin internet. No toca la lluvia ni el pronostico, que siempre se piden de nuevo, ni guarda nada de la persona
const C='ado-1',casa=new URL('./',location).href;
async function trae(){const r=await fetch(casa,{cache:'no-cache',credentials:'omit'});if(!r.ok||r.redirected||!/text\/html/.test(r.headers.get('content-type')||''))throw Error(r.status);await(await caches.open(C)).put(casa,r.clone());return r}
addEventListener('install',e=>e.waitUntil(trae().then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('ado-')&&k!==C)await caches.delete(k);await clients.claim()})()));
// primero internet, para tener siempre la ultima version. Si en 4 segundos no baja, abre la copia guardada y la nueva queda para la proxima
addEventListener('fetch',e=>{const u=e.request.url.split(/[?#]/)[0];if(e.request.mode!=='navigate'||(u!==casa&&u!==casa+'index.html'))return;
  const red=trae();e.waitUntil(red.catch(()=>{}));
  e.respondWith((async()=>{const g=await caches.match(casa);return g?Promise.race([red.catch(()=>g),new Promise(ok=>setTimeout(ok,4000,g))]):red})())});
