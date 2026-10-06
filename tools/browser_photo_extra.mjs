import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark}){
 const errors=[];await cdp('Runtime.enable');listeners.push(r=>{if(r.method==='Runtime.exceptionThrown')errors.push('JavaScript exception');});
 const result={http:[],links:[],errors,physical_phone:false};
 const state=JSON.parse(fs.readFileSync(path.join(fixture,'photo-flow.json'),'utf8'));
 await nav('/');for(const c of state.checks.filter(x=>x.path)){const r=await evaluate(`fetch(${JSON.stringify(c.path)}).then(r=>({status:r.status,type:r.headers.get('content-type')}))`);assert.equal(r.status,200);assert.equal(r.type,'image/webp');result.http.push({path:c.path,...r});}
 if(process.argv.includes('--photo-smoke')){assert.deepEqual(await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(e=>Number(e.dataset.productId))"),[242,241,240,239,238]);assert.deepEqual(errors,[]);return {...result,passed:true,scope:'post-restart image and banner eligibility smoke'};}
 await cdp('Emulation.setDeviceMetricsOverride',{width:360,height:900,deviceScaleFactor:1,mobile:true});await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});mark('360px two full banner laps');const samples=[0];for(let i=0;i<10;i++){await sleep(5050);samples.push(await evaluate("Number(document.querySelector('[data-product-hero]').dataset.index)"));}assert.deepEqual(samples,[0,1,2,3,4,0,1,2,3,4,0]);result.laps360=samples;
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 for(const width of [1280,360,390]){await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<500});for(const [i,id] of [242,241,240,239,238].entries()){mark('banner CTA '+width+' '+id);await nav('/');await evaluate("document.querySelector('[data-product-hero]').focus()");for(let n=0;n<i;n++)await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39});const href=await evaluate("document.querySelector('.is-current a').getAttribute('href')");assert(href.endsWith('-'+id));await click('.is-current a');await until(()=>evaluate(`location.pathname===${JSON.stringify(href)}`));result.links.push({width,id,href});}}
 for(const width of [1280,360,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<500});
  for(const [label,route] of [['home','/'],['catalog','/katalog?q=DEMO'],['product-238','/mahsulot/mahsulot-97bc495bc886d905-238'],['product-240','/mahsulot/mahsulot-7972af8e90fc96f3-240']]){
   await nav(route);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'));
   if(label.startsWith('product')){
    assert(!await evaluate("!!document.querySelector('[data-gallery] [data-zoom],[data-gallery] [data-next],[data-gallery] [data-prev],[data-gallery] [data-play]')"));
    assert(await evaluate("[...document.querySelectorAll('[data-gallery] button')].every(b=>!b.textContent.trim()||['×','‹','›'].includes(b.textContent.trim()))"));
   }
   await sleep(200);fs.writeFileSync(path.join(output,label+'-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
  }
 }
 const manifestFile=path.join(fixture,'presentation.json'),original=fs.readFileSync(manifestFile,'utf8');
 try{
  const config=JSON.parse(original);config.demo_preview_ids=[238,239];fs.writeFileSync(manifestFile,JSON.stringify(config));await nav('/');
  assert.deepEqual(await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(e=>Number(e.dataset.productId))"),[239,238]);
  await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await sleep(5300);
  assert.equal(await evaluate("document.querySelector('[data-product-hero]').dataset.index"),'1');result.fewer_than_five={ids:[239,238],autoplay:true};
 }finally{fs.writeFileSync(manifestFile,original);await nav('/');}
 assert.deepEqual(errors,[]);result.legacy_controls_absent=true;result.passed=true;return result;
}
