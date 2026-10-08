import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import * as delivery from './browser_delivery.mjs';

export async function run(o){
 const {login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark,credentials}=o;
 const pid=250,states=[],checks=[];
 const snap=label=>{const s=JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'cash_snapshot.py'),fixture,String(pid)],{encoding:'utf8',windowsHide:true}));states.push({label,...s});return s;};
 const post=(route,data)=>evaluate(`(async()=>{const token=(await(await fetch('/sessiya-tokeni')).json()).csrf;return (await fetch(${JSON.stringify(route)},{method:'POST',body:new URLSearchParams({...${JSON.stringify(data)},_token:token})})).status})()`);
 const shipping=await delivery.configure(o);
 // Explicit artificial zero-fee method in this copied test DB, not a business tariff.
 await submit(`form[action="/admin/delivery/method"]:has(input[name=id][value="${shipping.mid}"])`,{fee:'0',reason:'Faqat test: nol tarif bilan to‘liq pul qaytarish'});
 const initial=snap('before');const vid=initial.variants[0].id,stock=initial.variants[0].stock,price=initial.variants[0].price;
 const product='/mahsulot/'+initial.product.slug+'-'+pid;
 await login('customer');await widths('cash-home','/',true);await widths('cash-catalog','/katalog?q='+encodeURIComponent(initial.product.name),true);await widths('cash-product',product,true);
 await fill('[data-cart-add-form]',{variant_id:vid,quantity:'2'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='2'"));
 await widths('cash-cart','/savat',true);await widths('cash-checkout','/rasmiylashtirish',true);await delivery.confirm(o,shipping,'Faqat nusxadagi naqd to‘lov qabuli');
 const orderPath=await evaluate('location.pathname'),ordered=snap('ordered'),oid=ordered.order.id;assert.equal(ordered.order.total,price*2);assert.equal(ordered.variants[0].reserved,2);
 await login('operator');await nav('/admin?view=operator&q='+orderPath.split('/').pop());
 const status='/admin/orders/'+oid+'/status';const warehouse=JSON.parse(fs.readFileSync(path.join(fixture,'cash-fixture.json'),'utf8')).warehouse_id;
 await submit(`form[action="${status}"]`,{status:'warehouse',warehouse_id:String(warehouse)});
 await login('warehouse');for(const next of ['packing','shipped','delivered']){await nav('/admin?view=warehouse&q='+orderPath.split('/').pop());await submit(`form[action="${status}"]`,{status:next});}
 const delivered=snap('delivered unpaid');assert.equal(delivered.payments[0].status,'cash_on_delivery');assert.equal(delivered.events.length,0);assert.equal(delivered.variants[0].stock,stock-2);
 await nav(orderPath);assert(!await evaluate("document.querySelector('form[action$=\"/cash\"]')"));assert.equal(await post('/admin/orders/'+oid+'/cash',{reason:'Denied warehouse',key:crypto.randomUUID()}),403);checks.push('warehouse cash denied');
 await login('operator');await nav(orderPath);const cash=`form[action="/admin/orders/${oid}/cash"]`;
 await fill(cash,{reason:'Sinov nusxasi: 2 dona uchun naqd pul olindi'});const cashFields=await evaluate(`Object.fromEntries(new FormData(document.querySelector('${cash}')))`);
 mark('cash real double click');await evaluate(`document.querySelector('${cash} button').scrollIntoView({block:'center',behavior:'instant'})`);
 const box=await evaluate(`(()=>{const r=document.querySelector('${cash} button').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`);
 for(let i=0;i<2;i++){await cdp('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',clickCount:1,...box});await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',clickCount:1,...box});}
 await sleep(500);await until(()=>evaluate("document.readyState==='complete'&&!document.querySelector('form[action$=\"/cash\"]')"));
 assert.equal(await post('/admin/orders/'+oid+'/cash',cashFields),200);
 assert.equal(await post('/admin/orders/'+oid+'/cash',{...cashFields,key:crypto.randomUUID()}),409);
 let s=snap('paid once');assert.equal(s.payments[0].status,'paid');assert.equal(s.events.length,1);assert.equal(s.events[0].amount,price*2);assert.equal(s.audit.filter(r=>r.action==='payment.cash').length,1);
 await widths('cash-paid',orderPath,true);checks.push('cash double pointer click and captured-form replay counted once');
 for(let n=1;n<=2;n++){
  await login('warehouse');await nav(orderPath);const ret='form[action$="/return"]';await fill(ret,{quantity:'1',restock:n===1?'1':'0',reason:n===1?'Sinov: sotuvga qaytarildi':'Sinov: yaroqsiz, karantinga qabul qilindi'});
  const retAction=await evaluate(`document.querySelector('${ret}').getAttribute('action')`),retFields=await evaluate(`Object.fromEntries(new FormData(document.querySelector('${ret}')))`);
  await submit(ret);assert.equal(await post(retAction,retFields),200);
  s=snap('physical return '+n);assert.equal(s.returns.length,n);assert.equal(s.variants[0].stock,stock-1);assert.equal(s.events.filter(e=>e.new_status==='refunded').length,n-1);
  const refundAction='/admin/returns/'+s.returns.at(-1).id+'/refund';assert.equal(await post(refundAction,{key:crypto.randomUUID(),reason:'Denied warehouse refund'}),403);
  await login('operator');await nav(orderPath);const rf=`form[action="${refundAction}"]`;await fill(rf,{reason:'Sinov nusxasi: 1 dona uchun naqd pul qaytarildi'});const fields=await evaluate(`Object.fromEntries(new FormData(document.querySelector('${rf}')))`);
  await submit(rf);assert.equal(await post(refundAction,fields),200);assert.equal(await post(refundAction,{...fields,key:crypto.randomUUID()}),409);
  s=snap('cash refund '+n);assert.equal(s.payments[0].status,n===1?'paid':'refunded');assert.equal(s.events.filter(e=>e.new_status==='refunded').reduce((a,e)=>a+e.amount,0),price*n);assert.equal(s.audit.filter(r=>r.action==='payment.refund').length,n);
  await widths('cash-refund-'+n,orderPath,true);await widths('cash-report-'+n,'/admin/reports?product_id='+pid,true,'[data-order-summary]');
  await nav(orderPath);assert(await evaluate("!!document.querySelector('[data-refund-summary]')"));if(n===1)assert(await evaluate("document.body.innerText.includes('Qisman pul qaytarilgan')"));
  assert.equal(s.report.net,price*(2-n));checks.push(n===1?'partial return/refund':'full goods refund with quarantine');
 }
 await login('customer');await widths('cash-customer-refunded',orderPath,true);
 await login('superadmin');await widths('cash-audit','/admin/audit?q=payment.',true);
 fs.writeFileSync(path.join(fixture,'cash-order.json'),JSON.stringify({oid,orderPath,pid,vid,product,shipping},null,2));
 return {passed:true,checks,order_id:oid,order_path:orderPath,states,real_money:false};
}
