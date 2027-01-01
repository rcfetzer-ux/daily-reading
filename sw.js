// Keeps the whole app, including the year's text, available offline.
const C='daily-v4',F=['./','literata.woff2','manifest.json','icon-180.png','icon-512.png',...Array.from({length:53},(_,i)=>'w/'+String(i).padStart(2,'0')+'.json')];
addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(C).then(async c=>{ // refresh the page itself; fetch only the readings not yet saved
    await c.add(new Request('./',{cache:'reload'}));const have=await Promise.all(F.map(f=>c.match(f)));await c.addAll(F.filter((f,i)=>!have[i]))}))});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!=C).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!='GET'||u.origin!=location.origin)return;
  if(e.request.mode=='navigate')e.respondWith(caches.match('./').then(saved=>{ // newest page when the network answers quickly, else the saved one
    const home=new URL('./',location).pathname==u.pathname,live=home?fetch(u.href,{cache:'no-cache'}):fetch(e.request); // always ask for the newest page
    // keep the newest page for offline use, even when it arrives too late to show now
    if(home)e.waitUntil(live.then(r=>{if(r.ok){const copy=r.clone();return caches.open(C).then(c=>c.put('./',copy))}}).catch(()=>{}));
    if(!saved)return live;
    return Promise.race([live.then(r=>r.ok?r:saved),new Promise(r=>setTimeout(r,2000,saved))]).catch(()=>saved)}));
  else e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)))});
