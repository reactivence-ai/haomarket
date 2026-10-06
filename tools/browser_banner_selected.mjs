import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({login,nav,submit,click,evaluate,cdp,sleep,until,output,listeners,widths,mark,empty}){
 const errors=[],layout=[],laps=[],links=[];listeners.push(r=>{if(r.method==='Runtime.exceptionThrown')errors.push(r.params.exceptionDetails.text);});await cdp('Runtime.enable');
 if(!empty){
  await login('operator');await nav('/admin/products?edit=238');await click('[data-product-editor] button[value=publish]');await until(()=>evaluate("document.querySelector('[data-save-status]').textContent==='Saytga chiqarildi.'"));
  await login('product_admin');await nav('/admin/categories');
  await submit('form[action="/admin/categories/banner"]',{banner_237:true,banner_238:true,position_237:'2',position_238:'1'});
  await nav('/admin/categories');assert(await evaluate("document.querySelector('[name=banner_237]').checked && document.querySelector('[name=banner_238]').checked && document.querySelector('[name=position_238]').value==='1'"));
  await widths('banner-admin','/admin/categories',true,'#home-banner');
 }
 for(const width of [320,360,390,430,768,1280]){
  mark('background layout '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});await nav('/');
  const state=await evaluate(`(()=>{const hero=document.querySelector('.hero-background'),a=hero.querySelector('.is-current a')||hero.querySelector('a'),r=a.getBoundingClientRect(),h=hero.getBoundingClientRect();return {width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,ids:[...hero.querySelectorAll('[data-product-id]')].map(e=>Number(e.dataset.productId)),controls:hero.querySelectorAll('button,.hero-controls').length,ctaFits:r.right<=h.right&&r.left>=h.left&&r.bottom<=h.bottom-55,photo:[...hero.querySelectorAll('img')].every(i=>i.naturalWidth>0&&getComputedStyle(i).objectFit==='contain'),title:hero.querySelector('h1').innerText};})()`);
  assert(!state.overflow&&state.ctaFits&&state.photo&&state.controls===0,JSON.stringify(state));assert(state.title.includes('Uslubingiz.'));assert.deepEqual(state.ids,empty?[]:[238,237]);layout.push(state);
  fs.writeFileSync(path.join(output,'background-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
 }
 if(empty)return {passed:true,empty:true,layout,errors};
 const frames=[];fs.mkdirSync(path.join(output,'frames'));listeners.push(r=>{if(r.method==='Page.screencastFrame'){const file='frames/'+String(frames.length).padStart(6,'0')+'.jpg';fs.writeFileSync(path.join(output,file),Buffer.from(r.params.data,'base64'));frames.push({file,time:r.params.metadata.timestamp});cdp('Page.screencastFrameAck',{sessionId:r.params.sessionId}).catch(()=>{});}});
 await cdp('Page.startScreencast',{format:'jpeg',quality:70,maxWidth:1280,maxHeight:950,everyNthFrame:2});
 for(const width of [1280,390]){
  mark('background two full loops '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});const samples=[0];
  for(let i=0;i<4;i++){await sleep(5100);samples.push(await evaluate("Number(document.querySelector('[data-product-hero]').dataset.index)"));}
  assert.deepEqual(samples,[0,1,0,1,0]);laps.push({width,samples});
 }
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});await nav('/');await sleep(5500);assert.equal(await evaluate("document.querySelector('[data-product-hero]').dataset.index"),'0');
 for(const pid of [238,237]){
  await nav('/');if(pid===237){await evaluate("document.querySelector('[data-product-hero]').focus()");await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39});}
  const href=await evaluate("document.querySelector('.is-current a').getAttribute('href')");assert(href.endsWith('-'+pid));await click('.is-current a');await until(()=>evaluate(`location.pathname===${JSON.stringify(href)}`));links.push({pid,href});
 }
 await cdp('Page.stopScreencast');fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames));
 await login('product_admin');await nav('/admin/categories');await submit('form[action="/admin/categories/banner"]',{banner_237:true,banner_238:true,position_237:'0',position_238:'5'});await nav('/');assert.deepEqual(await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(e=>Number(e.dataset.productId))"),[237,238]);
 await nav('/admin/categories');await submit('form[action="/admin/categories/banner"]',{banner_237:false,banner_238:true});await nav('/');assert.deepEqual(await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(e=>Number(e.dataset.productId))"),[238]);
 for(const role of ['operator','warehouse','customer']){
  await login(role);await nav('/');const status=await evaluate("(async()=>{const token=(await(await fetch('/sessiya-tokeni')).json()).csrf;return (await fetch('/admin/categories/banner',{method:'POST',body:new URLSearchParams({_token:token,banner_238:'1'})})).status;})()");assert.equal(status,403);
 }
 await login('product_admin');await nav('/admin/categories');await submit('form[action="/admin/categories/banner"]',{banner_237:true,banner_238:true,position_237:'2',position_238:'1'});
 assert.equal(errors.length,0);return {passed:true,layout,laps,links,selection_persisted:true,reorder:true,remove:true,reduced_motion:true,denials:['operator','warehouse','customer'],errors,synthetic_fixture_only:true,physical_phone:false};
}
