import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
export async function run(h){
 const {login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,output,mark}=h;
 const input=JSON.parse(fs.readFileSync(path.join(fixture,'purchase-input.json'),'utf8'));
 const checks=[];
 const snapshot=()=>JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'https_purchase_snapshot.py'),fixture],{encoding:'utf8',windowsHide:true}));
 async function screen(label,width){await sleep(250);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'Overflow '+label);await evaluate('scrollTo({top:0,behavior:"instant"})');fs.writeFileSync(path.join(output,label+'-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));}
 for(const width of [1280,390]){
  mark('HTTPS login '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<640});await login('customer');
  const cookies=(await cdp('Network.getCookies',{urls:['https://haomarket.uz/']})).cookies;
  assert(cookies.some(c=>c.secure&&c.httpOnly&&c.sameSite==='Lax'),'Secure session cookie missing');
  await nav('/profil');assert(await evaluate("location.pathname==='/profil'"));
  mark('variant cart '+width);await nav('/mahsulot/yumshoq-paypoq-22');await fill('[data-cart-add-form]',{variant_id:String(input.variant),quantity:'1'});await screen('product',width);
  await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
  await nav('/savat');await click('[data-quantity-increase]');await until(()=>evaluate("document.querySelector('[data-cart-quantity]').value==='2' && document.querySelector('[data-cart-quantity-form]').getAttribute('aria-busy')==='false'"));await screen('cart',width);
  await cdp('Page.reload');await sleep(800);await until(()=>evaluate("document.readyState==='complete' && document.querySelector('[data-cart-quantity]')?.value==='2'"));
  mark('address quote '+width);await nav('/rasmiylashtirish');const f='form[action="/rasmiylashtirish"]';
  await submit(f,{address_choice:'new',customer_name:'HTTPS Sinov',customer_phone:'+998900000000',shipping_address:'FAQAT SINOV HTTPS kochasi 1',delivery_region:input.shipping.region,notes:'HTTPS browser acceptance '+width});
  await submit(f,{delivery_method:String(input.shipping.mid)});
  const expected=2*input.product.price+input.shipping.fee;
  assert(await evaluate(`document.querySelector('[data-checkout-total]').textContent.startsWith(${JSON.stringify(String(expected/100))})`));await screen('checkout',width);
  const before=snapshot();mark('confirm order '+width);await evaluate("document.documentElement.dataset.auditNavigation='old'");await click(f+' button[value="confirm"]');await until(()=>evaluate("location.pathname.startsWith('/buyurtma/') && !document.documentElement.dataset.auditNavigation"));
  const orderPath=await evaluate('location.pathname'),number=decodeURIComponent(orderPath.split('/').pop());
  const after=snapshot();assert.equal(after.orders.length,before.orders.length+1);const order=after.orders.find(o=>o.number===number);assert(order,'Browser order not in isolated DB');assert.equal(order.total,expected);assert.equal(order.address_text,input.shipping.region+', FAQAT SINOV HTTPS kochasi 1');assert.equal(order.items.length,1);assert.equal(order.items[0].quantity,2);assert.equal(order.items[0].variant_id,input.variant);assert.equal(order.items[0].unit_price,input.product.price);
  assert(await evaluate(`document.body.innerText.includes(${JSON.stringify(number)}) && document.body.innerText.includes('FAQAT SINOV HTTPS kochasi 1')`));await screen('order',width);
  await cdp('Page.reload');await sleep(800);assert.equal(snapshot().orders.length,after.orders.length);
  await nav('/profil');assert(await evaluate(`!!document.querySelector('a[href="${orderPath}"]')`));await click(`a[href="${orderPath}"]`);await until(()=>evaluate(`location.pathname===${JSON.stringify(orderPath)}`));
  mark('logout '+width);await nav('/profil');await submit('form[action="/chiqish"]');await cdp('Page.navigate',{url:'https://haomarket.uz/profil'});await until(()=>evaluate("location.pathname==='/kirish' && document.readyState==='complete'"));
  checks.push({width,order_id:order.id,order_number:number,order_path:orderPath,quantity:2,unit_price:input.product.price/100,delivery:input.shipping.fee/100,total:expected/100,secure_http_only_lax:true,cart_reload:true,profile:true,duplicate_reload:false,logout:true});
  fs.writeFileSync(path.join(output,'progress.json'),JSON.stringify(checks,null,2));
 }
 return {passed:true,utc:new Date().toISOString(),url:'https://haomarket.uz',checks,physical_phone:false};
}
