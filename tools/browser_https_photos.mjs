import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,fill,evaluate,cdp,until,sleep,output}){
 const result={url:'https://haomarket.uz',checks:[],physical_phone:false};
 async function shot(name){await sleep(300);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'));fs.writeFileSync(path.join(output,name+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));}
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<640});
  await nav('/');await shot('home-'+width);
  const homeIds=await evaluate("[...document.querySelectorAll('.catalog-card')].map(c=>Number(c.dataset.productId))");
  for(const id of homeIds.filter(i=>![23,225].includes(i))){await evaluate(`document.querySelector('[data-product-id="${id}"]').scrollIntoView({block:'center',behavior:'instant'})`);await until(()=>evaluate(`(()=>{const i=document.querySelector('[data-product-id="${id}"] img');return i&&i.complete&&i.naturalWidth>0&&!i.currentSrc.includes('photo-pending');})()`));}
  await evaluate("document.querySelector('.catalog-card').scrollIntoView({block:'start',behavior:'instant'});scrollBy(0,-110)");await shot('home-cards-'+width);
  result.checks.push({width,context:'home',ids:homeIds,heroSlides:await evaluate("document.querySelectorAll('[data-hero-slide]').length")});
  if(process.argv.includes('--photo-home-only'))continue;
  await nav('/katalog');const cards=await evaluate("[...document.querySelectorAll('.catalog-card')].map(c=>({id:Number(c.dataset.productId),name:c.querySelector('h3').textContent,route:c.querySelector('.catalog-card-link').getAttribute('href')}))");
  assert.deepEqual(cards.map(c=>c.id).sort((a,b)=>a-b),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,22,23,225]);
  for(const card of cards){
   await evaluate(`document.querySelector('[data-product-id="${card.id}"]').scrollIntoView({block:'center',behavior:'instant'})`);
   if(![23,225].includes(card.id))await until(()=>evaluate(`(()=>{const i=document.querySelector('[data-product-id="${card.id}"] img');return i&&i.complete&&i.naturalWidth>0&&!i.currentSrc.includes('photo-pending');})()`));
   const rendered=await evaluate(`(()=>{const i=document.querySelector('[data-product-id="${card.id}"] img');return i?{src:i.getAttribute('src'),srcset:i.getAttribute('srcset'),currentSrc:i.currentSrc,width:i.naturalWidth}:null;})()`);
   result.checks.push({width,context:'catalog',...card,rendered});
   if([1,13,17,18,23,225].includes(card.id))await shot('catalog-'+card.id+'-'+width);
  }
  for(const id of [17,18,15]){
   const card=cards.find(c=>c.id===id);await nav(card.route);
   await until(()=>evaluate("[...document.querySelectorAll('[data-slide] img')].some(i=>i.complete&&i.naturalWidth>0&&!i.currentSrc.includes('photo-pending'))"));await shot('product-'+id+'-'+width);
   result.checks.push({width,context:'product',id,images:await evaluate("[...document.querySelectorAll('[data-slide] img')].map(i=>({src:i.getAttribute('src'),currentSrc:i.currentSrc,width:i.naturalWidth}))")});
   if(width===1280){const variant=await evaluate("[...document.querySelector('[name=variant_id]').options].find(o=>o.value&&!o.disabled).value");await fill('[data-cart-add-form]',{variant_id:variant,quantity:'1'});await click('[data-cart-add-submit]');await sleep(400);}
  }
  await nav('/savat');await until(()=>evaluate("document.querySelectorAll('.cart-item img').length===3 && [...document.querySelectorAll('.cart-item img')].every(i=>i.complete&&i.naturalWidth>0&&!i.currentSrc.includes('photo-pending'))"));await shot('cart-'+width);
  result.checks.push({width,context:'cart',images:await evaluate("[...document.querySelectorAll('.cart-item img')].map(i=>({src:i.getAttribute('src'),currentSrc:i.currentSrc,width:i.naturalWidth}))")});
 }
 if(process.argv.includes('--photo-home-only')){result.passed=true;return result;}
 await nav('/katalog?collection=tests');assert(await evaluate("!!document.querySelector('[data-product-id=\"251\"]')"));
 result.test_251_only_in_collection=true;result.passed=true;return result;
}
