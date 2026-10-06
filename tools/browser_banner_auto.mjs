import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
export async function run({nav,login,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark}){
 const mutate=action=>JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'banner_auto_fixture.py'),fixture,action],{encoding:'utf8',windowsHide:true}));
 let ids=JSON.parse(fs.readFileSync(path.join(fixture,'banner-auto-fixture.json'),'utf8')).ids;
 const read=()=>evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(e=>Number(e.dataset.productId))");
 await login('product_admin');await nav('/admin/categories');assert(!await evaluate("!!document.querySelector('form[action=\"/admin/categories/banner\"]')"));
 const changes=[];for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});await nav('/');
  if(width===1280)assert.deepEqual(await read(),ids.slice().reverse());
  ids=mutate('insert').ids;await nav('/');assert.deepEqual(await read(),ids.slice(1).reverse());
  mutate('edit');await nav('/');assert.deepEqual(await read(),ids.slice(1).reverse());
  mutate('archive');await nav('/');assert.deepEqual(await read(),ids.slice(0,5).reverse());
  mutate('restore');await nav('/');assert.deepEqual(await read(),ids.slice(1).reverse());changes.push({width,insert:true,edit_keeps_order:true,archive:true,ids:await read()});
 }
 const layouts=[];
 for(const width of [320,360,390,430,768,1280]){
  mark('automatic banner layout '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});await nav('/');
  const r=await evaluate("({width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth,controls:document.querySelectorAll('.hero-background button').length,loaded:[...document.querySelectorAll('.hero-background img')].every(i=>i.naturalWidth>0),title:document.querySelector('.is-current h1').innerText})");assert(!r.overflow&&r.controls===0&&r.loaded);layouts.push(r);
  fs.writeFileSync(path.join(output,'automatic-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
 }
 const frames=[],laps=[],links=[];fs.mkdirSync(path.join(output,'frames'));listeners.push(r=>{if(r.method==='Page.screencastFrame'){const file='frames/'+String(frames.length).padStart(6,'0')+'.jpg';fs.writeFileSync(path.join(output,file),Buffer.from(r.params.data,'base64'));frames.push({file,time:r.params.metadata.timestamp});cdp('Page.screencastFrameAck',{sessionId:r.params.sessionId}).catch(()=>{});}});
 await cdp('Page.startScreencast',{format:'jpeg',quality:70,maxWidth:1280,maxHeight:950,everyNthFrame:2});
 for(const width of [1280,390]){
  mark('automatic five slides two laps '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});const samples=[0];
  for(let i=0;i<10;i++){await sleep(5050);samples.push(await evaluate("Number(document.querySelector('[data-product-hero]').dataset.index)"));}assert.deepEqual(samples,[0,1,2,3,4,0,1,2,3,4,0]);laps.push({width,samples});
 }
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});await nav('/');await sleep(5500);assert.equal(await evaluate("document.querySelector('[data-product-hero]').dataset.index"),'0');
 for(let i=0;i<5;i++){
  await nav('/');await evaluate("document.querySelector('[data-product-hero]').focus()");for(let n=0;n<i;n++)await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39});
  const href=await evaluate("document.querySelector('.is-current a').getAttribute('href')");assert(href.endsWith('-'+ids.slice(1).reverse()[i]));await click('.is-current a');await until(()=>evaluate(`location.pathname===${JSON.stringify(href)}`));links.push(href);
 }
 await cdp('Page.stopScreencast');fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames));return {passed:true,changes,layouts,laps,links,reduced_motion:true,manual_ui_removed:true,fixture_inserts_not_operator_ui:true,physical_phone:false};
}
