// Guarda la pagina y los cantones que ya se abrieron, para que el visor abra sin internet. No guarda el pronostico de lluvia ni nada de la persona
const C='visor-1',casa=new URL('./',location).href,quita=()=>new Error('sin respuesta');
async function trae(){const r=await fetch(casa,{cache:'no-cache',credentials:'omit'});if(!r.ok||r.redirected||!/text\/html/.test(r.headers.get('content-type')||''))throw quita();await(await caches.open(C)).put(casa,r.clone());return r}
addEventListener('install',e=>e.waitUntil(trae().then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('visor-')&&k!==C)await caches.delete(k);await clients.claim()})()));
// los datos llevan su huella en la direccion: si cambian, cambia la direccion, y la copia vieja de ese archivo se borra
async function dato(q){const k=await caches.open(C),g=await k.match(q.url);if(g)return g;const r=await fetch(q.url,{credentials:'omit'});if(r.ok&&!r.redirected){const n=q.url.split('?')[0];for(const v of await k.keys())if(v.url.split('?')[0]===n)await k.delete(v);await k.put(q.url,r.clone())}return r}
addEventListener('fetch',e=>{const q=e.request,u=q.url.split(/[?#]/)[0];if(q.method!=='GET')return;
  if(u.startsWith(casa+'datos/')||u.startsWith(casa+'som/')){e.respondWith(dato(q).catch(()=>Response.error()));return}
  if(q.mode!=='navigate'||(u!==casa&&u!==casa+'index.html'))return;
  // la pagina: primero internet. Si en 4 segundos no baja, abre la copia guardada y la nueva queda para la proxima
  const red=trae();e.waitUntil(red.catch(()=>{}));
  e.respondWith((async()=>{const g=await caches.match(casa,{cacheName:C});return g?Promise.race([red.catch(()=>g),new Promise(ok=>setTimeout(ok,4000,g))]):red})())});
