import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,fill,evaluate,cdp,until,sleep,output}){
 const result={cards:[],added:[],unavailable:[]};
 await nav('/katalog');const cards=await evaluate("[...document.querySelectorAll('.catalog-card')].map(c=>({id:Number(c.dataset.productId),name:c.querySelector('h3').textContent,route:c.querySelector('.catalog-card-link').getAttribute('href'),available:!c.querySelector('.catalog-card-form button:disabled')}))");assert.equal(cards.length,23);assert.equal(new Set(cards.map(c=>c.id)).size,23);
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<640});await nav('/katalog');
  for(const index of [0,4,8,12,16,20]){await evaluate(`document.querySelectorAll('.catalog-card')[${index}].scrollIntoView({block:'start',behavior:'instant'});scrollBy(0,-110)`);await sleep(300);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'));fs.writeFileSync(path.join(output,'catalog-'+width+'-'+index+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));}
 }
 let count=0;
 for(const card of cards){
  await nav('/katalog?q='+encodeURIComponent(card.name));await click(`[data-product-id="${card.id}"] .catalog-card-link`);await until(()=>evaluate(`location.pathname===${JSON.stringify(card.route)}`));
  const images=await evaluate("[...document.querySelectorAll('[data-slide] img')].map(i=>({src:i.getAttribute('src'),loaded:i.complete&&i.naturalWidth>0}))");
  if(images.length)await until(()=>evaluate("[...document.querySelectorAll('[data-slide] img')].every(i=>i.complete&&i.naturalWidth>0)"));
  result.cards.push({...card,images});
  if(!card.available){result.unavailable.push(card.id);continue;}
  const variant=await evaluate("[...document.querySelector('[name=variant_id]').options].find(o=>o.value&&!o.disabled)?.value");assert(variant,'Purchasable variant missing '+card.id);
  await fill('[data-cart-add-form]',{variant_id:variant,quantity:'1'});await click('[data-cart-add-submit]');count++;
  await until(()=>evaluate(`document.querySelector('[data-cart-count]').textContent.trim()==='${count}'`));result.added.push({id:card.id,variant,count});
 }
 await nav('/savat');assert.equal(await evaluate("document.querySelector('[data-cart-count]').textContent.trim()"),'22');fs.writeFileSync(path.join(output,'cart-main.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
 result.passed=true;return result;
}
