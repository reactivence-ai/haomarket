import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,fill,evaluate,cdp,sleep,until,output,listeners,mark}){
 const result={checks:[],errors:[],physical_phone:false};
 await cdp('Runtime.enable');listeners.push(r=>{if(r.method==='Runtime.exceptionThrown')result.errors.push('JavaScript exception');});
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 const route='/mahsulot/mahsulot-97bc495bc886d905-238';
 const shot=async name=>fs.writeFileSync(path.join(output,name+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
 for(const width of [1280,360,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<500});
  for(const [label,url] of [['home','/'],['catalog','/katalog?q=DEMO'],['product',route],['sources','/surat-manbalari']]){
   mark(label+' '+width);await nav(url);await sleep(250);
   assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'));
   assert.equal(await evaluate("document.querySelectorAll('footer a[href=\"/surat-manbalari\"]').length"),1);
   if(label!=='sources')assert(await evaluate("!document.querySelector('.hero-sample,.sample-label,.photo-credits,.image-notice') && !/AI kompozitsiyali sinov namunasi|Sinov namunasi|Sotuvdagi tovar surati tasdiqlanmagan|WebP formatiga moslandi/.test(document.body.innerText)"));
   if(label==='home')assert.deepEqual(await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(x=>Number(x.dataset.productId))"),[242,241,240,239,238]);
   if(label==='sources'){
    assert.equal(await evaluate("document.querySelectorAll('[data-source-path]').length"),23);
    assert(await evaluate("[...document.querySelectorAll('[data-source-path]')].every(a=>a.dataset.sourcePath===a.querySelector('img').getAttribute('src')&&a.innerText.includes('Muallif:')&&a.innerText.includes('O‘zgarishlar:'))"));
   }
   await shot(label+'-'+width);
   if(label==='catalog'||label==='home'){
    const selector=label==='catalog'?'.catalog-card':'.home-product';
    await evaluate(`document.querySelector(${JSON.stringify(selector)}).scrollIntoView({block:'center',behavior:'instant'})`);await sleep(150);await shot(label+'-cards-'+width);
   }
   if(label==='product'){
    await click('[data-thumb]:nth-child(2)');assert.equal(await evaluate("document.querySelector('[data-gallery]').dataset.galleryIndex"),'1');
    await click('[data-slide]:not([hidden]) [data-gallery-open]');assert(await evaluate("document.querySelector('dialog').open"));await shot('gallery-'+width);await click('[data-close]');
    if(width<500){await evaluate("document.querySelector('[data-gallery]').scrollIntoView({block:'center'})");const b=await evaluate("(()=>{const r=document.querySelector('[data-slide]:not([hidden])').getBoundingClientRect();return{x:r.x+r.width*.75,y:Math.max(120,r.y+r.height*.5)}})()");await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[b]});await cdp('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:b.x-120,y:b.y}]});await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(200);assert.equal(await evaluate("document.querySelector('[data-gallery]').dataset.galleryIndex"),'0');}
   }
   result.checks.push({width,label,passed:true});
  }
 }
 await nav('/');await click('footer a[href="/surat-manbalari"]');assert.equal(await evaluate('location.pathname'),'/surat-manbalari');
 await nav(route);const before=Number(await evaluate("document.querySelector('[data-cart-count]').textContent.trim()"));const variant=await evaluate("document.querySelector('[name=variant_id] option:not([disabled])')?.value || document.querySelector('[name=variant_id]').value");await fill('[data-cart-add-form]',{variant_id:variant,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate(`Number(document.querySelector('[data-cart-count]').textContent.trim())===${before+1}`));await nav('/savat');await shot('cart-390');result.cart_add=true;
 assert.deepEqual(result.errors,[]);result.passed=true;return result;
}
