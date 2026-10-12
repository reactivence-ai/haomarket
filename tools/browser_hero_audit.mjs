import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
export async function run({nav,evaluate,cdp,until,sleep,output}){
 const result={url:'https://haomarket.uz',hero_status:'blocked_missing_approved_photos',hero_passed:false,physical_phone:false,checks:[]};
 const root=path.resolve(import.meta.dirname,'..');
 const sample="(()=>{const h=document.querySelector('[data-product-hero]');return {slides:[...h.querySelectorAll('[data-hero-slide]')].map(s=>({id:Number(s.dataset.productId),current:s.classList.contains('is-current'),href:s.querySelector('a').getAttribute('href'),loaded:s.querySelector('img').naturalWidth>0,fit:getComputedStyle(s.querySelector('img')).objectFit})),buttons:[...h.querySelectorAll('a')].map(a=>({text:a.textContent,href:a.getAttribute('href')})),horizontalOverflow:document.documentElement.scrollWidth>innerWidth+1};})()";
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<640});await nav('/');
  const before=await evaluate(sample);assert(!before.horizontalOverflow);
  fs.writeFileSync(path.join(output,`hero-${width}-before.png`),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await sleep(7500);const after=await evaluate(sample);
  fs.writeFileSync(path.join(output,`hero-${width}-after.png`),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
  assert.equal(before.slides.length,0,'Eligibility changed; investigate approved material before marking hero PASS');
  result.checks.push({width,context:'hero',before,after,rotation:'BLOCKED: zero eligible slides',product_button:'BLOCKED: fallback /katalog, no current product'});
  await nav('/katalog');const ids=await evaluate("[...document.querySelectorAll('.catalog-card')].map(c=>Number(c.dataset.productId))");
  const photos=[];
  for(const id of ids.filter(i=>![23,225].includes(i))){
   await evaluate(`document.querySelector('[data-product-id="${id}"]').scrollIntoView({block:'center',behavior:'instant'})`);
   await until(()=>evaluate(`(()=>{const i=document.querySelector('[data-product-id="${id}"] img');return i.complete&&i.naturalWidth>0&&!i.currentSrc.includes('photo-pending');})()`));
   const photo=await evaluate(`(()=>{const i=document.querySelector('[data-product-id="${id}"] img');return {id:${id},src:i.currentSrc,naturalWidth:i.naturalWidth};})()`);
   const response=await fetch(photo.src);assert.equal(response.status,200);const bytes=Buffer.from(await response.arrayBuffer());const local=path.resolve(root,'.'+new URL(photo.src).pathname);assert(local.startsWith(path.join(root,'assets')+path.sep));assert(bytes.equals(fs.readFileSync(local)));photo.sha256=crypto.createHash('sha256').update(bytes).digest('hex');photos.push(photo);
  }
  assert.equal(photos.length,21);result.checks.push({width,context:'catalog',photos,photos_passed:true});
 }
 return result;
}
