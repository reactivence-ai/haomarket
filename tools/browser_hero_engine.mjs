// Controlled DOM fixture only: does NOT add products or make the public hero eligible.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({nav,evaluate,cdp,sleep,fixture,mark,until}){
 const config=JSON.parse(fs.readFileSync(path.join(fixture,'presentation.json'),'utf8'));
 const photos=Object.entries(config.banner_images).slice(-5).map(([id,p])=>({id,path:p.desktop}));assert.equal(photos.length,5);
 const results=[];
 for(const width of [1280,390]){
  mark('controlled hero timer '+width);await nav('/');await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:width<640});await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});
  await evaluate(`(()=>{const old=document.querySelector('[data-product-hero]');const hero=old.cloneNode(false);old.replaceWith(hero);for(const [i,p] of ${JSON.stringify(photos)}.entries()){const slide=document.createElement('article');slide.dataset.heroSlide='';slide.dataset.productId=p.id;slide.className='hero-background-slide'+(i===0?' is-current':'');const image=document.createElement('img');image.src=p.path;const a=document.createElement('a');a.href='/mahsulot/controlled-fixture-'+p.id;a.textContent='Fixture only';slide.append(image,a);hero.append(slide);}return new Promise((resolve,reject)=>{const s=document.createElement('script');s.src='/assets/product-hero.js?engine-test='+Date.now();s.onload=()=>resolve(true);s.onerror=reject;document.body.append(s);});})()`);
  await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});await until(()=>evaluate("[...document.querySelectorAll('[data-hero-slide] img')].every(i=>i.complete&&i.naturalWidth>0)"));const samples=[];
  for(let i=0;i<=10;i++){if(i)await sleep(5100);const sample=await evaluate("(()=>{const h=document.querySelector('[data-product-hero]'),s=h.querySelector('.is-current'),img=s.querySelector('img');return {index:Number(h.dataset.index),id:s.dataset.productId,image:img.currentSrc,url:s.querySelector('a').getAttribute('href'),loaded:img.complete&&img.naturalWidth>0}})()");assert.equal(sample.index,i%5);assert.equal(sample.id,photos[i%5].id);assert(sample.loaded);assert(sample.url.endsWith('-'+sample.id));samples.push(sample);}
  results.push({width,cycles:2,samples});
 }
 await nav('/');return {passed:true,scope:'Controlled DOM fixture on LAN; not public assortment acceptance',public_hero_cycles:'BLOCKED: no eligible main-assortment photographs',results};
}
