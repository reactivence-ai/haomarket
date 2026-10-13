import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({nav,login,submit,fill,click,evaluate,cdp,until,sleep,fixture,output,base,setLegacy,setOnline,mark}){
 const cash=JSON.parse(fs.readFileSync(path.join(fixture,'cash-order.json'),'utf8')),headers=[],offline=[];
 mark('install legacy v5 worker');await nav('/katalog');await evaluate('navigator.serviceWorker.ready.then(()=>true)');await nav('/katalog');await until(()=>evaluate('!!navigator.serviceWorker.controller'));assert(await evaluate("caches.has('hao-public-v5')"));
 await evaluate("caches.open('unrelated-audit').then(c=>c.put('/preserve',new Response('marker')))");
 await login('customer');await nav(cash.product);await fill('[data-cart-add-form]',{variant_id:cash.vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
 const privateRoutes=['/profil','/savat','/rasmiylashtirish',cash.orderPath];
 async function visit(route){await nav(route);const header=await evaluate(`fetch(${JSON.stringify(route)}).then(r=>({status:r.status,cache:r.headers.get('Cache-Control')}))`);assert(header.cache?.includes('no-store'));headers.push({route,...header});}
 for(const route of privateRoutes)await visit(route);
 await login('superadmin');for(const route of ['/admin','/admin/products','/admin/users'])await visit(route);
 mark('upgrade real worker v5 to v6');setLegacy(false);await evaluate('navigator.serviceWorker.getRegistration().then(r=>r.update()).then(()=>true)');await until(()=>evaluate('navigator.serviceWorker.getRegistration().then(r=>!!r.waiting)'));
 await cdp('Page.navigate',{url:'about:blank'});await sleep(500);await nav('/katalog');await until(()=>evaluate("caches.has('hao-public-v5').then(v=>!v)"));assert(await evaluate("caches.has('hao-public-v6')"));assert(await evaluate("caches.has('unrelated-audit')"));
 const entries=await evaluate("caches.keys().then(async keys=>(await Promise.all(keys.filter(k=>k.startsWith('hao-')).map(async k=>(await(await caches.open(k)).keys()).map(r=>new URL(r.url).pathname)))).flat())");assert(entries.every(p=>p==='/offline.html'||p.startsWith('/assets/')));
 mark('offline gateway disconnected');setOnline(false);await cdp('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
 for(const [index,route] of [...privateRoutes,'/admin','/admin/products','/admin/users'].entries()){
  await cdp('Page.navigate',{url:base+route});await until(()=>evaluate("document.title==='HAO Market - Offline'"));
  assert(!await evaluate(`document.body.innerText.includes(${JSON.stringify(cash.orderPath.split('/').pop())})`));
  assert(!await evaluate("!!document.querySelector('form[method=post],form[method=POST]')"),'Offline fallback must not offer order submission');
  for(const width of [360,390,768,1280]){await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});assert(await evaluate('document.documentElement.scrollWidth<=innerWidth'));
   if(index===0||index===3){const snap=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,'offline-'+index+'-'+width+'.png'),Buffer.from(snap.data,'base64'));}}
  offline.push({route,status:'PASS',content:'public offline fallback only'});
 }
 setOnline(true);await cdp('Network.emulateNetworkConditions',{offline:false,latency:0,downloadThroughput:-1,uploadThroughput:-1});await nav('/katalog');
 mark('PWA installability');const manifest=await cdp('Page.getAppManifest');assert(manifest.url&&!manifest.errors.length);
 let installability,install={status:'TEKSHIRILMAGAN'};
 try{installability=await cdp('Page.getInstallabilityErrors');}catch(e){installability={unavailable:e.message};}
 try{const manifestId=base+'/';await cdp('PWA.install',{manifestId,installUrlOrBundleUrl:base+'/katalog'});const state=await cdp('PWA.getOsAppState',{manifestId});install={status:'PASS',state};await cdp('PWA.uninstall',{manifestId});install.cleanup='uninstalled isolated test app';}catch(e){install={status:'TEKSHIRILMAGAN',reason:e.message};}
 const after=await evaluate("caches.keys().then(async keys=>(await Promise.all(keys.filter(k=>k.startsWith('hao-')).map(async k=>(await(await caches.open(k)).keys()).map(r=>new URL(r.url).pathname)))).flat())");assert(after.every(p=>p==='/offline.html'||p.startsWith('/assets/')));
 return {passed:true,mode:'pwa',legacy:'hao-public-v5',current:'hao-public-v6',headers,offline,cache_entries:after,private_cache_entries:0,offline_order_submission_available:false,unrelated_cache_preserved:true,manifest:'PASS',installability,install,physical_phone:'TEKSHIRILMAGAN',proxy_only:true};
}
