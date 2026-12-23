const version='orbit-blast-190';
const home=new URL('index.html',self.registration.scope).href;
function isGame(response){
 return response.ok && response.type==='basic' && response.headers.get('content-type')?.includes('text/html');
}
async function refresh(cache){
 const response=await fetch(home,{cache:'no-cache'});
 if(isGame(response))await cache.put(home,response.clone());
 return response;
}
self.addEventListener('install',e=>e.waitUntil((async()=>{
 const cache=await caches.open(version);
 await refresh(cache);await self.skipWaiting();
})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==version&&/^orbit-blast-[0-9]+$/.test(k)){const cache=await caches.open(k);await cache.delete(home);if(!(await cache.keys()).length)await caches.delete(k)}await self.clients.claim()})()));
self.addEventListener('fetch',e=>{
 if(e.request.mode!=='navigate'||e.request.method!=='GET'||![home,self.registration.scope].includes(e.request.url))return;
 const task=caches.open(version).then(async cache=>{
  const cached=await cache.match(home);
  const pending=cached?Promise.resolve(cached):refresh(cache);
  return {cached,pending};
 });
 e.waitUntil(task.then(t=>t.pending).catch(()=>{}));
 e.respondWith(task.then(t=>t.cached||t.pending).catch(()=>fetch(e.request)));
});
