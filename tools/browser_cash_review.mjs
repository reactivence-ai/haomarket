import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
export async function run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,output,mark}){
 const order=JSON.parse(fs.readFileSync(path.join(fixture,'cash-order.json'),'utf8'));
 const state=JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'cash_snapshot.py'),fixture,String(order.pid)],{encoding:'utf8',windowsHide:true}));
 const checks=[];
 async function screen(label,width){await sleep(150);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth'));const s=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,label+'-'+width+'.png'),Buffer.from(s.data,'base64'));}
 await login('customer');
 for(const width of process.argv.includes('--cash-readonly')?[]:[360,390,768,1280]){
  if(width===768){mark('respect existing per-path rate limit');await sleep(30000);await sleep(31000);}
  mark('purchase controls '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<768});
  await nav('/katalog?q='+encodeURIComponent(state.product.name));await screen('mobile-catalog',width);await click('.catalog-card-link');await until(()=>evaluate("!!document.querySelector('[data-cart-add-form]')"));
  await click('[data-thumb]:nth-child(2)');await click('[data-slide]:not([hidden]) [data-gallery-open]');assert(await evaluate('document.querySelector("dialog").open'));await click('[data-close]');
  await fill('[data-cart-add-form]',{variant_id:order.vid,quantity:'1'});await screen('mobile-product',width);await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
  await nav('/savat');await click('[data-quantity-increase]');await until(()=>evaluate("document.querySelector('[data-cart-quantity]').value==='2' && document.querySelector('[data-cart-quantity-form]').getAttribute('aria-busy')==='false'"));await click('[data-quantity-decrease]');await until(()=>evaluate("document.querySelector('[data-cart-quantity]').value==='1' && document.querySelector('[data-cart-quantity-form]').getAttribute('aria-busy')==='false'"));await screen('mobile-cart',width);
  await nav('/rasmiylashtirish');const f='form[action="/rasmiylashtirish"]';await submit(f,{address_choice:'new',shipping_address:'Faqat sinov manzili 1',delivery_region:order.shipping.region,notes:'Mobil ekran qabuli — buyurtma yuborilmaydi'});await submit(f,{delivery_method:order.shipping.mid});
  const total=await evaluate("document.querySelector('[data-checkout-total]').textContent");assert(total.includes('25000'),'Unexpected quote: '+total);await screen('mobile-checkout',width);
  await nav('/savat');await submit('form:has(input[name="_method"][value="DELETE"])');checks.push({width,catalog:true,gallery:true,variant:true,cart_quantity:true,checkout_quote:25000,order_submitted:false});
 }
 await nav(order.orderPath);assert(await evaluate("document.querySelector('[data-refund-summary]').textContent.includes('50,000')&&document.body.innerText.includes('Pul qaytarilgan')"));
 const history=await evaluate("[...document.querySelectorAll('.border-l-2 b')].map(e=>e.textContent)");assert(history.indexOf('Yetkazildi')<history.indexOf('Jo‘natildi'));
 for(const width of [360,390,768,1280]){await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});await evaluate("document.querySelector('aside').scrollIntoView({block:'start',behavior:'instant'});scrollBy(0,-110)");await screen('refund-final',width);await evaluate("document.querySelector('.border-l-2').parentElement.scrollIntoView({block:'start',behavior:'instant'});scrollBy(0,-110)");await screen('history-final',width);}
 await login('operator');await nav('/admin/reports?product_id='+order.pid);
 const report=await evaluate("document.querySelector('[data-order-summary]').innerText");for(const [text,key] of [['Tasdiqlangan to‘lovlar:','paid'],['to‘lanmagan:','pending'],['amalda qaytarilgan pul:','refunds'],['sof tushumi:','net']])assert(report.includes(text+' '+(state.report[key]/100).toLocaleString('en-US')+' so‘m'),key+' report mismatch');
 for(const width of [360,390,768,1280]){await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});await evaluate("document.querySelector('[data-order-summary]').scrollIntoView({block:'start',behavior:'instant'})");await screen('cash-reconciled',width);}
 return {passed:true,checks,history,order_id:order.oid,report_db_equal:true,summary:state.report,payment:state.payments[0].status,physical_phone:false};
}
