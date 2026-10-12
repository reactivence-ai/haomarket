import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

async function inspectOpened(targetId,port,width,route,name){
 const tabs=await (await fetch(`http://127.0.0.1:${port}/json`)).json();const target=tabs.find(t=>t.id===targetId);assert(target?.webSocketDebuggerUrl);
 const socket=new WebSocket(target.webSocketDebuggerUrl);let sequence=0;const pending=new Map();
 socket.onmessage=event=>{const reply=JSON.parse(event.data);const item=pending.get(reply.id);if(!item)return;pending.delete(reply.id);clearTimeout(item.timer);reply.error?item.reject(Error(reply.error.message)):item.resolve(reply.result);};
 await new Promise((resolve,reject)=>{socket.onopen=resolve;socket.onerror=reject;});
 const call=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence;const timer=setTimeout(()=>reject(Error('Opened-product CDP timeout')),10000);pending.set(id,{resolve,reject,timer});socket.send(JSON.stringify({id,method,params}));});
 try{
  await call('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<700});
  for(let attempt=0;attempt<100;attempt++){
   const reply=await call('Runtime.evaluate',{expression:"({ready:document.readyState,path:location.pathname,title:document.title,heading:document.querySelector('h1')?.textContent})",returnByValue:true});const page=reply.result.value;
   if(page.ready==='complete'&&page.path===route&&page.heading?.includes(name)){return page;}
   await new Promise(resolve=>setTimeout(resolve,100));
  }
  throw Error('Clicked product page did not render expected product');
 }finally{socket.close();}
}

export async function run({nav,evaluate,cdp,until,output,debugPort}){
 const root=path.resolve(import.meta.dirname,'..');const names={17:'Minimalistik bel sumkasi',18:'Klassik charm kamar',19:'Paxtali beysbolka'};
 const result={url:'https://haomarket.uz/',mode:'LIVE_TEMPORARY_DEMO',passed:false,actual_product_photo_approved:false,license_approved:false,physical_phone:false,slides:[],cycles:[],uninterruptedCycles:[]};
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<700});await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
  const ids=await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(s=>Number(s.dataset.productId))");assert.deepEqual(ids,[19,18,17]);assert.equal(new Set(ids).size,ids.length);assert(ids.length<=5);
  await evaluate("(()=>{const hero=document.querySelector('[data-product-hero]');const sample=()=>({id:Number(hero.querySelector('[data-hero-slide].is-current').dataset.productId),index:Number(hero.dataset.index),at:Date.now()});window.__demoAudit=[sample()];window.__demoObserver=new MutationObserver(()=>window.__demoAudit.push(sample()));window.__demoObserver.observe(hero,{attributes:true,attributeFilter:['data-index']});})()");
  for(let index=0;index<3;index++){
   await until(()=>evaluate(`Number(document.querySelector('[data-product-hero]').dataset.index)===${index}`));await until(()=>evaluate("document.querySelector('[data-hero-slide].is-current img').complete"));await new Promise(resolve=>setTimeout(resolve,900));
   const sample=await evaluate("(()=>{const h=document.querySelector('[data-product-hero]'),s=h.querySelector('.is-current'),i=s.querySelector('img'),p=s.querySelector('picture'),a=s.querySelector('a');const box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}};return {id:Number(s.dataset.productId),hero:box(h),picture:box(p),image:box(i),fit:getComputedStyle(i).objectFit,position:getComputedStyle(i).objectPosition,src:i.currentSrc,loaded:i.naturalWidth>0,url:a.getAttribute('href'),cta:box(a),heading:s.querySelector('h1').textContent,ctaText:a.textContent,copyTags:[...s.querySelector('.hero-background-copy').children].map(e=>e.tagName),extraControls:h.querySelectorAll('button,[data-hero-prev],[data-hero-next],[data-hero-dot]').length,overflow:document.documentElement.scrollWidth>innerWidth,active:Number(h.dataset.index)}})()");
   assert.equal(sample.id,ids[index]);assert.equal(sample.active,index);assert(sample.loaded&&!sample.overflow);assert.equal(sample.fit,'cover');assert.deepEqual(sample.copyTags,['H1','A']);assert.equal(sample.extraControls,0);assert.equal(sample.heading,'Uslubingiz.Yangi kayfiyat.');assert(sample.ctaText.startsWith('Mahsulotni ko‘rish'));
   for(const box of [sample.picture,sample.image])for(const key of ['x','y','width','height'])assert(Math.abs(box[key]-sample.hero[key])<1,'Image must cover full hero');assert.equal(sample.hero.height,width<700?350:420);assert(sample.url.endsWith('-'+sample.id));
   fs.writeFileSync(path.join(output,`hero-${width}-${sample.id}.png`),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
   const before=(await cdp('Target.getTargets')).targetInfos.map(t=>t.targetId);const point={x:sample.cta.x+sample.cta.width/2,y:sample.cta.y+sample.cta.height/2};
   assert.equal(await evaluate("Number(document.querySelector('[data-hero-slide].is-current').dataset.productId)"),sample.id);
   await cdp('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',clickCount:1,modifiers:2,...point});await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',clickCount:1,modifiers:2,...point});
   let target;await until(async()=>{target=(await cdp('Target.getTargets')).targetInfos.find(t=>!before.includes(t.targetId)&&t.url.endsWith(sample.url));return !!target;});
   sample.opened=target.url;sample.openedPage=await inspectOpened(target.targetId,debugPort,width,sample.url,names[sample.id]);await cdp('Target.closeTarget',{targetId:target.targetId});await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
   const response=await fetch(sample.src);assert.equal(response.status,200);const bytes=Buffer.from(await response.arrayBuffer());const filename=path.resolve(root,'.'+new URL(sample.src).pathname);assert(filename.startsWith(path.join(root,'assets')+path.sep));assert(bytes.equals(fs.readFileSync(filename)));sample.sha256=crypto.createHash('sha256').update(bytes).digest('hex');
   result.slides.push({width,...sample});
  }
  await until(()=>evaluate("document.querySelector('[data-product-hero]').dataset.index==='0'"));await new Promise(resolve=>setTimeout(resolve,900));
  const trace=await evaluate("window.__demoAudit");assert.deepEqual(trace.slice(0,4).map(s=>s.id),[19,18,17,19]);assert.equal(await evaluate("Number(document.querySelector('[data-hero-slide].is-current').dataset.productId)"),19);
  result.cycles.push({width,trace,automatic:true,last_to_first:true});fs.writeFileSync(path.join(output,`hero-${width}-loopback.png`),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
  // A second full loop has no CTA clicks, keyboard events or swipe/manual controls.
  await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:0,y:0});
  await evaluate("(()=>{const h=document.querySelector('[data-product-hero]');const read=()=>({id:Number(h.querySelector('.is-current').dataset.productId),at:Date.now()});window.__untouched=[read()];window.__untouchedObserver=new MutationObserver(()=>window.__untouched.push(read()));window.__untouchedObserver.observe(h,{attributes:true,attributeFilter:['data-index']});})()");
  for(const index of [1,2,0])await until(()=>evaluate(`document.querySelector('[data-product-hero]').dataset.index==='${index}'`));
  const uninterrupted=await evaluate('window.__untouched');assert.deepEqual(uninterrupted.slice(0,4).map(s=>s.id),[19,18,17,19]);
  const intervals=uninterrupted.slice(1,4).map((s,i)=>s.at-uninterrupted[i].at);assert(intervals.every(ms=>ms>=4000&&ms<7500));
  result.uninterruptedCycles.push({width,trace:uninterrupted,intervals_ms:intervals,manual_interaction:false,last_to_first:true});
  await new Promise(resolve=>setTimeout(resolve,900));fs.writeFileSync(path.join(output,`hero-${width}-automatic-loop.png`),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));

 }
 result.passed=true;return result;
}
