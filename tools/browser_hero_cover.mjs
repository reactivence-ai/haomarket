import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({nav,evaluate,cdp,until,output}){
 const result={passed:false,slides:[],physical_phone:'TEKSHIRILMAGAN'};
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<700});await nav('/');
  await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
  for(let index=0;index<3;index++){
   await until(()=>evaluate(`Number(document.querySelector('[data-product-hero]').dataset.index)===${index}`));
   await until(()=>evaluate("document.querySelector('[data-hero-slide].is-current img').complete"));
   await new Promise(resolve=>setTimeout(resolve,900));
   const sample=await evaluate(`(()=>{const h=document.querySelector('[data-product-hero]'),s=h.querySelector('.is-current'),i=s.querySelector('img'),p=s.querySelector('picture'),a=s.querySelector('a');const box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}};return {id:Number(s.dataset.productId),hero:box(h),picture:box(p),image:box(i),fit:getComputedStyle(i).objectFit,position:getComputedStyle(i).objectPosition,src:i.currentSrc,loaded:i.naturalWidth>0,url:a.getAttribute('href'),cta:box(a),gradient:getComputedStyle(s,'::after').backgroundImage,overflow:document.documentElement.scrollWidth>innerWidth}})()`);
   assert.equal(sample.id,[19,18,17][index]);assert(sample.loaded&&!sample.overflow);assert.equal(sample.fit,'cover');
   for(const b of [sample.picture,sample.image])for(const k of ['x','y','width','height'])assert(Math.abs(b[k]-sample.hero[k])<1,'Image does not fill hero');
   assert.equal(sample.hero.height,width<700?350:420);assert(sample.src.includes('/responsive/'));assert(sample.url.endsWith('-'+sample.id));
   // Real CTA Ctrl-click, inspect the opened tab URL rather than the href alone.
   const before=(await cdp('Target.getTargets')).targetInfos.map(t=>t.targetId);
   const point={x:sample.cta.x+sample.cta.width/2,y:sample.cta.y+sample.cta.height/2};
   await cdp('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',clickCount:1,modifiers:2,...point});await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',clickCount:1,modifiers:2,...point});
   let target;await until(async()=>{target=(await cdp('Target.getTargets')).targetInfos.find(t=>!before.includes(t.targetId)&&t.url.endsWith(sample.url));return !!target;});sample.opened=target.url;await cdp('Target.closeTarget',{targetId:target.targetId});
   await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
   fs.writeFileSync(path.join(output,'hero-'+width+'-'+sample.id+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
   result.slides.push({width,...sample});
  }
  await until(()=>evaluate("document.querySelector('[data-product-hero]').dataset.index==='0'"));
 }
 await nav('/katalog');
 assert(await evaluate("!!document.querySelector('[data-product-id=\"22\"]')"));
 result.sock_still_in_catalog=true;result.passed=true;return result;
}
