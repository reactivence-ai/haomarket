// Actual LAN DOM and image resource timing; no injected cards or slides.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({nav,click,fill,evaluate,cdp,sleep,until,output,mark}){
 const result={pages:[],network:[],physical_phone:'TEKSHIRILMAGAN'};
 const shot=async name=>{const s=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,name+'.png'),Buffer.from(s.data,'base64'));};
 await cdp('Network.setCacheDisabled',{cacheDisabled:true});
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 for(const width of [360,390,640,1280,1920]){
  mark('responsive actual LAN '+width);
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<700});
  for(const [name,route] of [['home','/'],['catalog','/katalog'],['product','/mahsulot/yumshoq-paypoq-22']]){
   await cdp('Network.clearBrowserCache');await nav(route);
   await until(()=>evaluate("[...document.querySelectorAll('[data-hero-slide] img,[data-slide]:not([hidden]) img,.catalog-card:first-child img')].every(i=>i.complete&&i.naturalWidth>0)"));
   const data=await evaluate(`(()=>{const h=document.querySelector('[data-product-hero]');const imgs=[...document.querySelectorAll('[data-hero-slide] img,.catalog-card:first-child img,[data-slide]:not([hidden]) img')];return {width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,hero:h?.getBoundingClientRect().height,images:imgs.map(i=>{const r=i.getBoundingClientRect(),p=performance.getEntriesByName(i.currentSrc).at(-1);return {src:i.getAttribute('src'),currentSrc:i.currentSrc,srcset:i.srcset,sizes:i.sizes,renderWidth:r.width,renderHeight:r.height,heroImage:!!i.closest('[data-hero-slide]'),fit:getComputedStyle(i).objectFit,bytes:p?.transferSize,initiator:p?.initiatorType}}),cards:[...document.querySelectorAll('.catalog-photo,.catalog-photo-pending')].map(c=>{const r=c.getBoundingClientRect();return {width:r.width,height:r.height}})}})()`);
   assert(!data.overflow,name+' overflow '+width);
   if(data.hero)assert(data.hero>=320&&data.hero<=460);
   assert(data.images.every(i=>i.currentSrc.includes('/responsive/')&&i.fit===(i.heroImage?'cover':'contain')));
   assert(data.images.every(i=>i.bytes>0&&i.initiator==='img'),'Network resource timing missing');
   assert(data.cards.every(c=>Math.abs(c.width/c.height-.8)<.01));
   result.pages.push({name,...data});await shot(name+'-'+width);
   if(name!=='product'){
    await evaluate("document.querySelector('.catalog-card').scrollIntoView({block:'start',behavior:'instant'});scrollBy(0,-110)");await sleep(200);await shot(name+'-cards-'+width);
   }else{
    await click('[data-gallery-open]');await until(()=>evaluate("document.querySelector('dialog img').complete&&document.querySelector('dialog img').naturalWidth>0"));
    const modal=await evaluate("({open:document.querySelector('dialog').open,src:document.querySelector('dialog img').currentSrc,sizes:document.querySelector('dialog img').sizes})");assert(modal.open&&modal.src.includes('/responsive/'));result.pages.at(-1).modal=modal;await shot('gallery-'+width);await click('[data-close]');
   }
  }
 }
 for(const dpr of [1,2]){
  await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:dpr,mobile:true});await cdp('Network.clearBrowserCache');await nav('/');
  await until(()=>evaluate("document.querySelector('.catalog-card img').complete"));
  result.network.push(await evaluate("(()=>{const i=document.querySelector('.catalog-card img'),p=performance.getEntriesByName(i.currentSrc).at(-1);return {dpr:devicePixelRatio,renderWidth:i.clientWidth,currentSrc:i.currentSrc,bytes:p?.transferSize}})()"));
 }
 assert.notEqual(result.network[0].currentSrc,result.network[1].currentSrc,'DPR should choose different candidates');
 result.passed=true;return result;
}
