import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,evaluate,cdp,sleep,until,output,listeners,live,quick,mark}){
 const errors=[];listeners.push(r=>{if(r.method==='Runtime.exceptionThrown')errors.push(r.params.exceptionDetails.text);});await cdp('Runtime.enable');
 const results=[];await nav('/');
 for(const width of [320,360,390,430,768,1280]){
  mark('hero layout '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});await nav('/');await sleep(400);
  const result=await evaluate(`(()=>{const h=document.querySelector('[data-product-hero]'),s=h.querySelector('[data-hero-slide]:not([hidden])'),i=s.querySelector('img').getBoundingClientRect(),t=s.querySelector('.hero-copy').getBoundingClientRect(),c=h.querySelector('.hero-controls').getBoundingClientRect();return {width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,loaded:s.querySelector('img').naturalWidth>0,overlap:!(i.right<=t.left||t.right<=i.left||i.bottom<=t.top||t.bottom<=i.top),controlsOverlap:t.bottom>c.top,targets:[...document.querySelectorAll('.hero-controls button,.home-product-actions a,.home-product-actions button,.home-favorite,header button,header .nav-link')].filter(e=>e.getClientRects().length).map(e=>({w:e.getBoundingClientRect().width,h:e.getBoundingClientRect().height})),ids:[...document.querySelectorAll('.home-product')].map(e=>Number(e.dataset.productId))};})()`);
  assert(!result.overflow&&!result.overlap&&!result.controlsOverlap&&result.loaded,'Hero geometry '+width+' '+JSON.stringify(result));assert(result.targets.every(r=>r.w>=44&&r.h>=44),'44px targets '+width+' '+JSON.stringify(result.targets.filter(r=>r.w<44||r.h<44)));assert(!result.ids.some(id=>id>=217&&id!==224&&id!==225),'Evidence-backed test products hidden');results.push(result);
  for(const section of ['hero','cards']){
   await evaluate(section==='hero'?"scrollTo({top:0,behavior:'instant'})":"document.querySelector('#tanlangan').scrollIntoView({block:'start',behavior:'instant'})");await sleep(200);
   fs.writeFileSync(path.join(output,section+'-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
  }
  result.allSlides=await evaluate(`(()=>{const hero=document.querySelector('[data-product-hero]'),dots=[...hero.querySelectorAll('[data-hero-dot]')],rows=[];for(const dot of dots){dot.click();const slide=hero.querySelector('[data-hero-slide]:not([hidden])'),i=slide.querySelector('img').getBoundingClientRect(),t=slide.querySelector('.hero-copy').getBoundingClientRect(),c=hero.querySelector('.hero-controls').getBoundingClientRect();rows.push({id:slide.dataset.productId,overlap:!(i.right<=t.left||t.right<=i.left||i.bottom<=t.top||t.bottom<=i.top),controlsOverlap:t.bottom>c.top,overflow:document.documentElement.scrollWidth>innerWidth});}dots[0].click();return rows;})()`);assert(result.allSlides.every(s=>!s.overlap&&!s.controlsOverlap&&!s.overflow),'All slide layouts '+width);
 }
 const images=await evaluate("[...new Set([...document.querySelectorAll('[data-hero-slide] img')].map(i=>i.getAttribute('src')))]");
 assert(await evaluate(`Promise.all(${JSON.stringify(images)}.map(p=>fetch(p).then(r=>r.ok))).then(a=>a.every(Boolean))`));
 await nav('/katalog?collection=tests');assert(await evaluate("document.body.innerText.includes('FINAL synthetic')"));
 if(!live)return {passed:true,layout:results,images:images.length,errors};
 const frames=[];fs.mkdirSync(path.join(output,'frames'));
 listeners.push(r=>{if(r.method!=='Page.screencastFrame')return;const f=r.params,file='frames/'+String(frames.length).padStart(6,'0')+'.jpg';fs.writeFileSync(path.join(output,file),Buffer.from(f.data,'base64'));frames.push({file,time:f.metadata.timestamp});cdp('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{});});
 await cdp('Page.startScreencast',{format:'jpeg',quality:65,maxWidth:1280,maxHeight:950,everyNthFrame:2});
 const laps=[];const index=()=>evaluate("Number(document.querySelector('[data-product-hero]').dataset.index)");
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});
  const count=await evaluate("document.querySelectorAll('[data-hero-slide]').length"),samples=[0];
  mark('two real hero laps '+width);
  if(!quick){for(let n=0;n<count*2;n++){await sleep(5050);samples.push(await index());}
  assert(samples.filter((s,i)=>i&&s<samples[i-1]).length>=2,'Two full laps '+width);laps.push({width,count,samples});}
  fs.writeFileSync(path.join(output,'progress.json'),JSON.stringify({laps,frames:frames.length}));fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames));
  await click('[data-hero-next]');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});const after=await index();await sleep(5500);assert.notEqual(await index(),after,'Click resume');
  await click('[data-hero-prev]');await click('[data-hero-dot="0"]');assert.equal(await index(),0);
 }
 mark('hero touch and reduced motion');await cdp('Emulation.setTouchEmulationEnabled',{enabled:true});await evaluate("document.querySelector('[data-hero-slide]:not([hidden]) img').scrollIntoView({block:'center',behavior:'instant'})");
 const box=await evaluate("(()=>{const r=document.querySelector('[data-hero-slide]:not([hidden]) img').getBoundingClientRect();return {x:r.x+r.width-20,y:r.y+80};})()");const before=await index();
 await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[box]});for(let n=1;n<=5;n++){await cdp('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:box.x-25*n,y:box.y}]});await sleep(70);}await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(500);assert.notEqual(await index(),before,'Touch');const afterTouch=await index();await sleep(5500);assert.notEqual(await index(),afterTouch,'Touch resumes');
 await cdp('Emulation.setTouchEmulationEnabled',{enabled:false});await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:box.x,y:box.y});const hovered=await index();await sleep(5300);assert.equal(await index(),hovered,'Hover pauses');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await sleep(5500);assert.notEqual(await index(),hovered,'Hover resumes');
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});const quiet=await index();await sleep(5500);assert.equal(await index(),quiet);await click('[data-hero-next]');assert.notEqual(await index(),quiet);
 await evaluate("document.querySelector('[data-product-hero]').focus()");await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Home',code:'Home',windowsVirtualKeyCode:36});assert.equal(await index(),0);
 await cdp('Page.stopScreencast');fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames));assert.equal(errors.length,0);
 return {passed:true,layout:results,images:images.length,laps,click_resume:true,touch_resume:true,reduced_motion:true,keyboard:true,errors};
}
