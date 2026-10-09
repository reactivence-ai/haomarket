import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({nav,login,click,fill,submit,evaluate,cdp,until,sleep,output,mark}){
 const result={widths:[],hero:[],physical_phone:'TEKSHIRILMAGAN'};
 if(process.argv.includes('--direct-card')){
  await nav('/katalog?collection=tests&q=konstruktor');
  const before=await evaluate("Number(document.querySelector('[data-cart-count]').textContent)");
  await click('[data-product-id="201"] [data-cart-add-submit]');await until(()=>evaluate("Number(document.querySelector('[data-cart-count]').textContent)==="+(before+1)));
  await nav('/katalog?q=butsa');assert(await evaluate("document.querySelector('[data-product-id=\"225\"] .catalog-card-form button').disabled"));
  await login('operator');await nav('/admin/products?edit=22');assert(await evaluate("document.body.innerText.includes('Surat kerak:')"));
  return {passed:true,direct_cart:{product:201,scope:'Explicit test collection',counter:before+1},out_of_stock:225,admin_photo_warning:22,physical_phone:'TEKSHIRILMAGAN'};
 }
 const inspect=()=>evaluate(`(()=>{const cards=[...document.querySelectorAll('.catalog-card')];return {ids:cards.map(e=>Number(e.dataset.productId)),overflow:document.documentElement.scrollWidth>innerWidth,photos:cards.map(e=>{const p=e.querySelector('.catalog-photo,.catalog-photo-pending'),r=p.getBoundingClientRect();return {ratio:r.width/r.height,loaded:[...p.querySelectorAll('img')].every(i=>i.complete&&i.naturalWidth>0)}}),slides:[...document.querySelectorAll('[data-hero-slide]')].map(e=>({id:Number(e.dataset.productId),image:e.querySelector('img').currentSrc,url:e.querySelector('a').getAttribute('href')}))}})()`);
 for(const width of [360,390,640,768,1280]){
  mark('LAN cards '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<640});
  for(const [name,url] of (process.argv.includes('--catalog-only')?[['catalog','/katalog']]:[['home','/'],['catalog','/katalog'],['socks','/mahsulot/yumshoq-paypoq-22']])){
   await nav(url);await until(()=>evaluate("[...document.images].filter(i=>i.getBoundingClientRect().top<innerHeight).every(i=>i.complete)"));
   const r=await inspect();assert(!r.overflow);assert(await evaluate("[...document.querySelectorAll('.catalog-card>a:not(.catalog-card-link),.catalog-card-form button,.catalog-card-form a')].every(e=>e.getBoundingClientRect().height>=44)"));assert.equal(new Set(r.ids).size,r.ids.length);assert(r.ids.every(id=>id<201||[224,225].includes(id)),'Test product leaked');assert(r.photos.every(p=>Math.abs(p.ratio-.75)<.02));
   if(name==='socks')assert(await evaluate("!![...document.images].find(i=>i.src.includes('01KZWWRZXX1BRSXQ0B5BE7A57C')&&i.naturalWidth>0)"));
   if(name==='home')result.hero.push({width,slides:r.slides,cycles:r.slides.length?'not observed yet':'BLOCKED: no eligible main-assortment photographs'});
   const shot=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,name+'-'+width+'.png'),Buffer.from(shot.data,'base64'));result.widths.push({width,page:name,...r});if(name!=='socks'){await evaluate("document.querySelector('.catalog-card').scrollIntoView({block:'start',behavior:'instant'});scrollBy(0,-110)");const cards=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,name+'-cards-'+width+'.png'),Buffer.from(cards.data,'base64'));}
  }
 }
 if(process.argv.includes('--catalog-only')){result.passed=true;return result;}
 for(const q of ['FINAL synthetic','DEMO 7']){await nav('/katalog?q='+encodeURIComponent(q));assert.equal((await inspect()).ids.length,0);}
 await nav('/katalog?collection=tests');assert((await inspect()).ids.some(id=>id>=236));result.test_collection='PASS';
 await login('customer');mark('favorite add');await nav('/katalog?q='+encodeURIComponent('Yumshoq paypoq'));
 const before=await evaluate("document.querySelector('.catalog-card>form button').textContent");await submit('.catalog-card>form');
 mark('favorite list');await nav('/sevimlilar');let present=await evaluate("document.body.innerText.includes('Yumshoq paypoq')");
 if(!present){await nav('/katalog?q='+encodeURIComponent('Yumshoq paypoq'));await submit('.catalog-card>form');await nav('/sevimlilar');present=await evaluate("document.body.innerText.includes('Yumshoq paypoq')");}
 assert(present,'Favorite not persisted after toggle');result.favorite={status:'PASS',before};
 for(const width of [360,390,640,768,1280]){
 await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<640});
 mark('open socks card '+width);await nav('/katalog?q='+encodeURIComponent('Yumshoq paypoq'));await click('.catalog-card-link');await until(()=>evaluate("location.pathname.startsWith('/mahsulot/')"));
 mark('add socks cart '+width);const variant=await evaluate("[...document.querySelectorAll('[data-cart-add-form] [name=variant_id] option')].find(o=>o.value&&!o.disabled)?.value");assert(variant,'variant selection missing');
 const count=await evaluate("Number(document.querySelector('[data-cart-count]').textContent)");await fill('[data-cart-add-form]',{variant_id:variant,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("Number(document.querySelector('[data-cart-count]').textContent)==="+(count+1)));await nav('/savat');assert(await evaluate("document.body.innerText.includes('Yumshoq paypoq')"));
 const shot=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,'cart-'+width+'.png'),Buffer.from(shot.data,'base64'));
 (result.cart||=[]).push({width,variant,count:count+1,status:'PASS'});
 }
 result.passed=true;return result;
}
