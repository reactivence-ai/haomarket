import assert from 'node:assert/strict';
import {run as core} from './browser_final.mjs';
import * as delivery from './browser_delivery.mjs';

export async function run(o){
 const {nav,login,submit,fill,click,evaluate,cdp,until,sleep,widths,mark,credentials}=o;
 const evidence={};let operatorCookies,operatorToken,checkoutFields;
 const post=async(route,data)=>evaluate(`(async()=>{const token=(await(await fetch('/sessiya-tokeni')).json()).csrf;const r=await fetch(${JSON.stringify(route)},{method:'POST',body:new URLSearchParams({_token:token,...${JSON.stringify(data)}})});return {status:r.status,path:new URL(r.url).pathname,text:await r.text()};})()`);
 const extras={
  async category({cid,name}){
   mark('duplicate attribute error');
   const af=`form[action="/admin/categories/${cid}/attributes"]:not(:has(input[name="id"]))`;
   await submit(af,{label:'Brend',key:'brend',kind:'text',scope:'product',required:true});
   assert(await evaluate("!!document.querySelector('[role=alert]') && document.title!=='Error response'"));
   assert.equal(await evaluate(`document.querySelector(${JSON.stringify(af)}).elements.label.value`),'Brend');
   mark('subcategory inheritance and edit');
   await submit('form[action="/admin/categories"]:has(input[name="id"][value=""])',{name:name+' sub',parent_id:cid});
   const sub=await evaluate(`document.querySelector('input[name="name"][value="${name} sub"]').closest('form').elements.id.value`);
   await submit(`form[action="/admin/categories"]:has(input[name="id"][value="${sub}"])`,{name:name+' ichki'});
   await submit(`form[action="/admin/categories"]:has(input[name="id"][value="${cid}"])`,{name:name+' asosiy'});
   await nav('/admin/categories');assert(await evaluate(`document.querySelector('input[name="name"][value="${name} ichki"]').closest('form').elements.parent_id.value===${JSON.stringify(cid)}`));
   evidence.category={parent:Number(cid),child:Number(sub),duplicate_error_preserves_fields:true};return sub;
  },
  async product({edit,base,vid,snapshot}){
   await nav(base);assert(await evaluate("!!document.querySelector('[name=\"attr:brend\"]') && !!document.querySelector('[name=\"attr:olcham\"]') && !!document.querySelector('[name=\"attr:rang\"]')"));
   assert.equal(await evaluate("document.querySelector('[name=mxik]').value"),'');
   mark('edit and required publication validation');
   const editor='[data-product-editor]';await fill(editor,{'attr:brend':'',description:'Sinov uchun tavsif tahrirlandi. Haqiqiy savdo taklifi emas.'});
   await click(editor+' button[value=publish]');await sleep(700);
   assert(await evaluate("document.querySelector('[data-save-status]').textContent!=='Saytga chiqarildi.'"));
   await fill(editor,{'attr:brend':'TEST'});let rev=await evaluate("document.querySelector('[name=revision]').value");await click(editor+' button[value=publish]');await until(()=>evaluate(`document.querySelector('[name=revision]').value!==${JSON.stringify(rev)}`));
   await nav(base);assert(await evaluate("document.querySelector('[name=description]').value.includes('tahrirlandi')"));
   operatorCookies=(await cdp('Network.getAllCookies')).cookies;operatorToken=await evaluate("fetch('/sessiya-tokeni').then(r=>r.json()).then(r=>r.csrf)");
   const s=snapshot('edited required fields',edit);assert.equal(s.mxik,'');evidence.product_edit=true;
  },
  async registration(){
   if(process.argv.includes('--safe-stage-demo')){evidence.registration='Existing customer reused; no account created';return;}
   mark('public registration mail boundary');await cdp('Network.clearBrowserCookies');await nav('/registratsiya');
   const suffix=String(Date.now()),password='Test9-'+crypto.randomUUID();
   await submit('form[action="/registratsiya"]',{name:'Sinov xaridori',email:'acceptance-'+suffix+'@example.invalid',phone:'+99890'+suffix.slice(-7),password,password_confirmation:password,terms:true});
   assert(await evaluate("document.body.innerText.includes('Profil yaratildi') && document.body.innerText.includes('tasdiqlash xatini')"));
   evidence.registration='Customer created only in isolated DB; email confirmation blocked because SMTP is disabled. Existing verified customer used below.';
  },
  async cart({edit,vid,snapshot}){
   mark('cart quantity controls');await click('[data-quantity-increase]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='2'"));
   await nav('/savat');assert(await evaluate("document.querySelector('[data-cart-quantity]').value==='2' && document.body.innerText.includes('50 000')"));
   const over=await post('/savat/'+edit,{variant_id:vid,quantity:'5',_method:'PATCH'});assert.equal(over.status,409);
   await click('[data-quantity-decrease]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
   evidence.cart={quantity_change:true,overstock_status:over.status};assert.equal(snapshot('cart no reservation',edit).variants[0].reserved,0);
  },
  async checkout({shipping,edit,snapshot}){
   mark('checkout missing address and forged total');const form='form[action="/rasmiylashtirish"]';
   let bad=await post('/rasmiylashtirish',{address_choice:'new',shipping_address:'',payment_method:'cash',checkout_action:'confirm'});assert.equal(bad.status,422);assert.equal(snapshot('missing address no order',edit).order,null);
   await submit(form,{address_choice:'new',shipping_address:'Sinov manzili 1',delivery_region:shipping.region,notes:'Faqat nusxadagi qabul sinovi'});
   await submit(form,{delivery_method:shipping.mid});
   checkoutFields=await evaluate(`Object.fromEntries(new FormData(document.querySelector('${form}')))`);checkoutFields.checkout_action='confirm';checkoutFields.total='1';checkoutFields.delivery_fee='1';
   await evaluate(`(()=>{const f=document.querySelector('${form}');for(const k of ['total','delivery_fee']){const e=document.createElement('input');e.name=k;e.value='1';f.append(e);}})()`);
   await click(form+' button[value="confirm"]');await until(()=>evaluate("location.pathname.startsWith('/buyurtma/')"));
   const route=await evaluate('location.pathname');const before=snapshot('first order',edit);
   const replay=await post('/rasmiylashtirish',checkoutFields);const after=snapshot('repeated checkout',edit);assert.equal(after.order.id,before.order.id);assert.equal(after.variants[0].reserved,1);assert.equal(after.order.total,4200000);
   evidence.checkout={missing_address_status:bad.status,repeat_final_path:replay.path,forged_sum_ignored:true};await nav(route);
  },
  async status({next,order,statusForm}){
   mark('status replay '+next);const r=await post(statusForm,{status:next});assert.equal(r.status,409);
   await login('customer');await widths('customer-'+next,'/profil',true);
   const label={packing:'Qadoqlandi',shipped:'Jo‘natildi',delivered:'Yetkazildi'}[next];
   assert(await evaluate(`document.querySelector('a[href="${order}"]').innerText.includes(${JSON.stringify(label)})`));
   await login('warehouse');
  },
  async finish({edit,vid,order,number,statusForm,shipping,product,snapshot}){
   mark('delivered unpaid return');const delivered=snapshot('delivered before return',edit);const deliveredId=delivered.order.id;
   await login('warehouse');await nav(order);const returnForm=await evaluate("document.querySelector('form[action$=\"/return\"]').getAttribute('action')");
   const returnFields=await evaluate(`Object.fromEntries(new FormData(document.querySelector('form[action="${returnForm}"]')))`);
   await submit('form[action$="/return"]',{quantity:'1',restock:'1',reason:'Sinov: sifatli tovar qaytarildi'});
   const returned=snapshot('return restores stock',edit);assert.equal(returned.variants[0].stock,4);assert.equal(returned.order.payments[0].status,'cash_on_delivery');
   const retry=await post(returnForm,{...returnFields,quantity:'1',restock:'1',reason:'Sinov: sifatli tovar qaytarildi'});assert.equal(retry.status,200);assert.equal(snapshot('return replay',edit).variants[0].stock,4);
   await widths('returned-order',order,true);
   mark('cancel releases reservation');await login('customer');await nav(product);await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
   await nav('/rasmiylashtirish');await delivery.confirm({submit,click,evaluate,until},shipping,'Sinov: bekor qilish');
   const cancelledRoute=await evaluate('location.pathname');assert.equal(snapshot('second reserved',edit).variants[0].reserved,1);
   // Public cancellation has a confirmation dialog; accepting it is part of this test.
   o.listeners?.push(r=>{if(r.method==='Page.javascriptDialogOpening')cdp('Page.handleJavaScriptDialog',{accept:true});});
   await submit('form[action$="/bekor-qilish"]');
   const cancelled=snapshot('cancelled restores reservation',edit);assert.equal(cancelled.variants[0].stock,4);assert.equal(cancelled.variants[0].reserved,0);assert.equal(cancelled.order.status,'cancelled');await widths('cancelled-order',cancelledRoute,true);
   mark('revoke role and deny old session');await login('superadmin');await nav('/admin/users');
   const route=await evaluate(`[...document.querySelectorAll('form[action^="/admin/users/"]')].find(f=>f.elements.role.value==='operator'&&f.closest('section').querySelector('p').textContent.trim()===${JSON.stringify(credentials('operator').email)}).getAttribute('action')`);
   await submit(`form[action="${route}"]`,{role:'warehouse',status:'active',reason:'Sinov: mahsulot huquqini vaqtincha olish'});
   const superCookies=(await cdp('Network.getAllCookies')).cookies;
   try{await cdp('Network.clearBrowserCookies');await cdp('Network.setCookies',{cookies:operatorCookies});const denied=await post('/admin/products/'+edit,{_token:operatorToken,active:'0'});assert.equal(denied.status,403);evidence.old_session_denied=403;}
   finally{await cdp('Network.clearBrowserCookies');await cdp('Network.setCookies',{cookies:superCookies});await nav('/admin/users');await submit(`form[action="${route}"]`,{role:'operator',status:'active',reason:'Sinov: mavjud operator huquqini tiklash'});}
   await widths('audit-order','/admin/audit?q='+deliveredId,true);assert(await evaluate("document.body.innerText.includes('warehouse.handoff')"));
   await widths('audit-rights','/admin/audit?q='+route.split('/').pop(),true);assert(await evaluate("document.body.innerText.includes('user.access')"));
   return {extended:evidence,order_id:deliveredId,order_path:order,cancelled_order_id:cancelled.order.id,cancelled_order_path:cancelledRoute};
  }
 };
 return core({...o,extras});
}
