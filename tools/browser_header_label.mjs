import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({nav,evaluate,cdp,until,output}){
 const result={pages:[]};
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<640});
  await nav('/');
  await evaluate("document.documentElement.dataset.headerBeforeReload='1'");
  await cdp('Page.reload');
  await until(()=>evaluate("document.readyState==='complete'&&!document.documentElement.dataset.headerBeforeReload"));
  const state=await evaluate("(()=>{const a=document.querySelector('header a'),[logo,label]=a.querySelectorAll('span');return {url:location.href,logo:logo.innerText,label:label.textContent,visible:getComputedStyle(label).display!=='none',background:getComputedStyle(logo).backgroundColor,serviceWorkerControlled:!!navigator.serviceWorker?.controller}})()");
  assert.equal(state.logo,'HAO');assert.equal(state.label,'MARKET');assert.equal(state.visible,width>=640);
  fs.writeFileSync(path.join(output,'header-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
  result.pages.push({width,...state});
 }
 result.passed=true;return result;
}
