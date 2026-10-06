import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,evaluate,cdp,sleep,until,output,listeners,diagnose,mark}){
  const errors=[],responses=[];
  listeners.push(r=>{
    if(r.method==='Runtime.exceptionThrown')errors.push(r.params.exceptionDetails.text);
    if(r.method==='Runtime.consoleAPICalled'&&r.params.type==='error')errors.push('console.error');
    if(r.method==='Network.responseReceived'&&r.params.response.url.includes('home-restored.js')){const q=r.params.response;responses.push({url:q.url,status:q.status,headers:q.headers,disk:!!q.fromDiskCache,worker:!!q.fromServiceWorker});}
  });
  await cdp('Runtime.enable');
  const state=()=>evaluate(`(()=>{const c=document.querySelector('[data-home-carousel]'),t=c.querySelector('[data-category-carousel-track]'),a=t.children[0];return {left:t.scrollLeft,step:t.children[1].offsetLeft-a.offsetLeft,scrollWidth:t.scrollWidth,clientWidth:t.clientWidth,children:t.children.length,hover:c.matches(':hover'),focus:document.activeElement.outerHTML.slice(0,180),reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,hidden:document.hidden,controller:navigator.serviceWorker.controller?.scriptURL,build:c.dataset.carouselVersion};})()`);
  await cdp('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});
  if(diagnose){
    mark('reproduce persistent button focus');const first=await state();await sleep(5500);const automatic=await state();await click('[data-category-carousel-next]');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await sleep(800);const before=await state();await sleep(10500);const after=await state();
    await nav('/');await sleep(300);
    return {mode:'diagnose',first,automatic,before,after,persistent_focus_freeze:before.left===after.left,errors,responses};
  }
  assert.equal((await state()).build,'2');
  // Reuse the old cached profile, including its registered worker. Ordinary reload only.
  await cdp('Page.reload');await sleep(1200);assert.equal((await state()).build,'2');
  const cacheState=await evaluate("({controlled:!!navigator.serviceWorker.controller,caches:[]})");
  cacheState.caches=await evaluate("caches.keys().then(async keys=>Promise.all(keys.map(async k=>({name:k,keys:(await (await caches.open(k)).keys()).map(r=>new URL(r.url).pathname)}))))");
  assert(!cacheState.caches.some(c=>c.keys.includes('/assets/home-restored.js')));
  const frames=[];fs.mkdirSync(path.join(output,'frames'));
  listeners.push(r=>{if(r.method!=='Page.screencastFrame')return;const f=r.params,file='frames/'+String(frames.length).padStart(6,'0')+'.jpg';fs.writeFileSync(path.join(output,file),Buffer.from(f.data,'base64'));frames.push({file,time:f.metadata.timestamp});cdp('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{});});
  await cdp('Page.startScreencast',{format:'jpeg',quality:65,maxWidth:1280,maxHeight:900,everyNthFrame:2});
  const laps=[],checks=[];
  for(const width of [1280,390]){
    mark('two live laps '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});await nav('/');
    await evaluate("document.querySelector('[data-home-carousel]').scrollIntoView({block:'center',behavior:'instant'})");
    await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});
    const samples=[await state()];
    for(let n=0;n<10;n++){await sleep(5150);samples.push(await state());}
    assert(samples.filter((s,i)=>i&&s.left<samples[i-1].left-100).length>=2,'Two observed wraps '+width);
    assert(samples.every((s,i)=>!i||Math.abs(s.left-samples[i-1].left)>100),'Every interval moves '+width);
    laps.push({width,samples});
    const screenshot=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,'carousel-'+width+'.png'),Buffer.from(screenshot.data,'base64'));
    mark('button and hover resume '+width);
    await click('[data-category-carousel-next]');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await sleep(800);const b=await state();await sleep(5100);const a=await state();assert.notEqual(a.left,b.left,'Resume after focused click '+width);
    await click('[data-category-carousel-previous]');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await sleep(800);const prev=await state();await sleep(5100);assert.notEqual((await state()).left,prev.left,'Resume after previous '+width);
    const box=await evaluate("(()=>{const r=document.querySelector('[data-home-carousel]').getBoundingClientRect();return {x:r.x+80,y:r.y+80};})()");
    await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',...box});await sleep(800);const h=await state();await sleep(5300);assert.equal((await state()).left,h.left,'Hover pauses');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await sleep(5700);assert.notEqual((await state()).left,h.left,'Hover exit resumes');
    checks.push({width,button_resume:true,previous_resume:true,hover_pause_resume:true});
  }
  mark('touch release and resume');await cdp('Emulation.setTouchEmulationEnabled',{enabled:true});
  const box=await evaluate("(()=>{const r=document.querySelector('[data-category-carousel-track]').getBoundingClientRect();return {x:r.x+250,y:r.y+80};})()");
  const touchBefore=await state();await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[box]});
  for(let n=1;n<=5;n++){await cdp('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:box.x-35*n,y:box.y}]});await sleep(80);}await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(800);
  const released=await state();assert.notEqual(released.left,touchBefore.left,'Actual touch moves');await sleep(5300);assert.notEqual((await state()).left,released.left,'Touch release resumes');
  mark('reduced motion');await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});await sleep(800);const reduced=await state();await sleep(5300);assert.equal((await state()).left,reduced.left,'Reduced motion disables autoplay');
  await click('[data-category-carousel-next]');await sleep(500);assert.notEqual((await state()).left,reduced.left,'Reduced motion keeps manual control');
  await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await cdp('Emulation.setEmulatedMedia',{features:[]});const restored=await state();await sleep(5700);assert.notEqual((await state()).left,restored.left,'Motion setting change resumes');
  await cdp('Page.stopScreencast');fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames));
  assert.equal(errors.length,0,'Browser console/runtime errors');
  assert(responses.some(r=>r.url.includes('?v=')&&!r.disk&&!r.worker&&r.headers['Cache-Control']==='no-cache'));
  return {passed:true,mode:'carousel-accept',laps,checks,touch_resume:true,reduced_motion:true,errors,responses,cacheState,frames:frames.length,physical_phone:false};
}
