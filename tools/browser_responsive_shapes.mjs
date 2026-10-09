import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,evaluate,cdp,until,output}){
 const results=[];
 for(const width of [360,1280]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<700});
  for(const [id,slug,index,shape] of [[236,'mahsulot-7f25161bf3e3f305',0,'portrait'],[237,'mahsulot-d2cde943db238c8a',0,'landscape'],[238,'mahsulot-97bc495bc886d905',1,'square']]){
   await nav('/mahsulot/'+slug+'-'+id);
   if(index)await click('[data-thumb]:nth-child(2)');
   await until(()=>evaluate("document.querySelector('[data-slide]:not([hidden]) img').complete&&document.querySelector('[data-slide]:not([hidden]) img').naturalWidth>0"));
   const image=await evaluate("(()=>{const i=document.querySelector('[data-slide]:not([hidden]) img');return {src:i.currentSrc,width:Number(i.getAttribute('width')),height:Number(i.getAttribute('height')),fit:getComputedStyle(i).objectFit,overflow:document.documentElement.scrollWidth>innerWidth}})()");
   assert(image.src.includes('/responsive/')&&image.fit==='contain'&&!image.overflow);
   assert(shape==='square'?image.width===image.height:shape==='portrait'?image.width<image.height:image.width>image.height);
   await evaluate("document.querySelector('[data-gallery]').scrollIntoView({block:'center',behavior:'instant'})");
   fs.writeFileSync(path.join(output,shape+'-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
   results.push({id,viewport:width,shape,...image});
  }
 }
 const short=[];
 for(const width of [360,1280]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:450,deviceScaleFactor:1,mobile:width<700});await nav('/');
  const geometry=await evaluate("(()=>{const hero=document.querySelector('[data-product-hero]').getBoundingClientRect(),s=document.querySelector('[data-hero-slide].is-current'),cta=s.querySelector('a').getBoundingClientRect(),title=s.querySelector('h1').getBoundingClientRect();return {hero:hero.height,ctaBottom:cta.bottom-hero.top,titleTop:title.top-hero.top}})()");
  assert(geometry.titleTop>=0&&geometry.ctaBottom<geometry.hero-80);short.push({width,...geometry});
 }
 return {passed:true,scope:'Existing test collection photos on actual LAN product pages; no new records or synthetic DOM',results,short};
}
