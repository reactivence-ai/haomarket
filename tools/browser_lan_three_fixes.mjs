// Real server DOM only. No product, slide or image injection.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({nav,click,fill,evaluate,cdp,sleep,until,output,mark}){
 const results={scope:'Actual LAN server and current database; no DOM fixture',cycles:[],pages:[],links:[],physical_phone:'TEKSHIRILMAGAN'};
 const snapshot=()=>evaluate("(()=>{const h=document.querySelector('[data-product-hero]'),s=h.querySelector('.is-current'),img=s.querySelector('img');return {index:Number(h.dataset.index),id:Number(s.dataset.productId),image:img.currentSrc,url:s.querySelector('a').getAttribute('href'),loaded:img.complete&&img.naturalWidth>0}})()");
 async function shot(name){const s=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,name+'.png'),Buffer.from(s.data,'base64'));}
 for(const width of [1280,360]){
  mark('real LAN hero '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<640});await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});await nav('/');
  await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
  await until(()=>evaluate("[...document.querySelectorAll('[data-hero-slide] img')].every(i=>i.complete&&i.naturalWidth>0)"));
  const slides=await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(s=>({id:Number(s.dataset.productId),image:s.querySelector('img').currentSrc,url:s.querySelector('a').getAttribute('href')}))");
  assert.deepEqual(slides.map(s=>s.id),[22,20,19,18,17]);assert.equal(new Set(slides.map(s=>s.image)).size,5);
  const samples=[];
  for(let i=0;i<=10;i++){
   if(i)await sleep(5200);const sample=await snapshot();assert.equal(sample.index,i%5);assert.equal(sample.id,slides[i%5].id);assert(sample.loaded);assert(sample.url.endsWith('-'+sample.id));samples.push(sample);
   if(i<5){
    await shot('hero-'+width+'-'+sample.id);
    // Ctrl-click the genuine CTA into a background tab; verify the actual target.
    const before=(await cdp('Target.getTargets')).targetInfos.map(t=>t.targetId);
    const point=await evaluate("(()=>{const r=document.querySelector('[data-hero-slide].is-current a').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()");
    await cdp('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',clickCount:1,modifiers:2,...point});await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',clickCount:1,modifiers:2,...point});
    let target;await until(async()=>{target=(await cdp('Target.getTargets')).targetInfos.find(t=>!before.includes(t.targetId)&&t.url.endsWith(sample.url));return !!target;});
    results.links.push({width,id:sample.id,opened:target.url});await cdp('Target.closeTarget',{targetId:target.targetId});
    await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
   }
  }
  results.cycles.push({width,cycles:2,slides,samples});
  for(const [name,route] of [['home','/'],['catalog','/katalog']]){
   await nav(route);assert(!await evaluate("document.body.innerText.includes('FINAL synthetic')||document.body.innerText.includes('Acceptance category')"));assert(await evaluate("[...document.querySelectorAll('header a')].every(a=>!a.href.includes('collection=tests'))"));
   const ids=await evaluate("[...document.querySelectorAll('.catalog-card')].map(c=>Number(c.dataset.productId))");assert.equal(ids.length,new Set(ids).size);assert(ids.every(id=>id<201||[224,225].includes(id)));
   assert(await evaluate("document.documentElement.scrollWidth<=innerWidth"));await shot(name+'-'+width);await evaluate("document.querySelector('.catalog-card').scrollIntoView({block:'start',behavior:'instant'});scrollBy(0,-110)");await shot(name+'-cards-'+width);results.pages.push({width,url:route,ids});
  }
 }
 mark('explicit test URL');await nav('/katalog?collection=tests');assert(await evaluate("document.body.innerText.includes('FINAL synthetic')&&document.body.innerText.includes('Acceptance category')"));results.test_url=await evaluate('location.href');
 mark('actual card variant cart');await nav('/katalog?q='+encodeURIComponent('Yumshoq paypoq'));await click('[data-product-id="22"] .catalog-card-link');await until(()=>evaluate("location.pathname.endsWith('-22')"));
 const variant=await evaluate("[...document.querySelectorAll('[name=variant_id] option')].find(o=>o.value&&!o.disabled).value");await fill('[data-cart-add-form]',{variant_id:variant,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));await nav('/savat');assert(await evaluate("document.body.innerText.includes('Yumshoq paypoq')"));await shot('cart-360');results.cart={id:22,variant,count:1};
 results.passed=true;return results;
}
