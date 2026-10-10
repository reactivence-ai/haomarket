import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
export async function run(h){
 const {login,nav,fill,click,evaluate,cdp,until,fixture,output}=h;
 await login('customer');await nav('/profil');
 assert(await evaluate("location.pathname==='/profil'"));
 await nav('/mahsulot/yumshoq-paypoq-22');
 await fill('[data-cart-add-form]',{variant_id:'43',quantity:'1'});await click('[data-cart-add-submit]');
 await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
 execFileSync('python',['-B',path.join(import.meta.dirname,'restart_durable_review.py'),fixture],{stdio:'pipe',windowsHide:true});
 await nav('/profil');assert(await evaluate("location.pathname==='/profil'"));
 await nav('/rasmiylashtirish');assert(await evaluate("location.pathname==='/rasmiylashtirish'"));
 await nav('/savat');assert(await evaluate("document.body.innerText.includes('Yumshoq paypoq')"));
 for(const width of [1280,390]){await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<640});await new Promise(r=>setTimeout(r,350));await evaluate('document.fonts.ready.then(()=>true)');fs.writeFileSync(path.join(output,'durable-cart-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));}
 return {passed:true,checks:['browser login','cart add via form','managed restart','same browser profile still authenticated','checkout accessible','cart retained'],physical_phone:false};
}
