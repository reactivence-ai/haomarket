import assert from 'node:assert/strict';
import path from 'node:path';
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
export async function run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark,extras={}}){
 const actions=[],checkpoints=[],denials=[];const check=s=>{actions.push(s);mark(s);};
 const safe=process.argv.includes('--safe-stage-demo'),configPath=path.join(fixture,'presentation.json');
 const demoConfig=()=>JSON.parse(fs.readFileSync(configPath,'utf8'));
 const saveDemo=config=>fs.writeFileSync(configPath,JSON.stringify(config,null,2));
 const snapshot=(label,pid)=>{const state=JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'acceptance_snapshot.py'),fixture,String(pid)],{encoding:'utf8',windowsHide:true}));checkpoints.push({label,...state});return state;};
 async function deny(role,route,data,expected=403){
  const status=await evaluate(`(async()=>{const token=(await(await fetch('/sessiya-tokeni')).json()).csrf;return (await fetch(${JSON.stringify(route)},{method:'POST',body:new URLSearchParams({_token:token,...${JSON.stringify(data)}})})).status;})()`);
  assert.equal(status,expected,role+' server permission');denials.push({role,route,status});
 }
 const shipping=await (await import('./browser_delivery.mjs')).configure({login,nav,submit,evaluate});
 const name='FINAL synthetic '+Date.now();await login('product_admin');await nav('/admin/categories');
 await submit('form[action="/admin/categories"]',{name});
 mark('new category lookup');
 let cid=await evaluate(`document.querySelector('input[name="name"][value="${name}"]').closest('form').querySelector('input[name="id"]').value`);
 const af=`form[action="/admin/categories/${cid}/attributes"]:not(:has(input[name="id"]))`;
 for(const preset of ['Brend','O‘lcham','Rang']){
  mark('category preset '+preset);
  await evaluate(`(()=>{const s=document.querySelector(${JSON.stringify(af)}).querySelector('[data-attribute-preset]');s.value=${JSON.stringify(preset)};s.dispatchEvent(new Event('change',{bubbles:true}));})()`);
  await submit(af,{required:true});
 }
 mark('attribute edit saved');
 const brandForm=await evaluate(`document.querySelector('form[action="/admin/categories/${cid}/attributes"]:has(input[name="key"][value="brend"]):has(input[name="id"])').getAttribute('action')`);
 await submit(`form[action="${brandForm}"]:has(input[name="key"][value="brend"]):has(input[name="id"])`,{label:'Mahsulot brendi'});
 await nav('/admin/categories');assert(await evaluate(`!!document.querySelector('input[name="label"][value="Mahsulot brendi"]')`));
 await deny('product_admin','/admin/products',{name:'Denied'});
 check('category presets');await widths('category-admin','/admin/categories',true);
 if(extras.category)cid=await extras.category({cid,name});
 await login('operator');await nav('/admin/products?edit=new&form_category='+cid);
 const editor='[data-product-editor]';
 await fill(editor,{name});await evaluate(`document.querySelector('${editor} [name=name]').dispatchEvent(new Event('input',{bubbles:true}))`);
 await until(()=>evaluate("Number(document.querySelector('[name=revision]').value)>0"));
 const edit=await evaluate('new URL(location.href).searchParams.get("edit")');assert(edit);const base='/admin/products?edit='+edit;
 assert.equal(snapshot('draft',edit).active,0);
 if(safe){const config=demoConfig();config.demo_preview_ids.push(Number(edit));saveDemo(config);}
 await deny('operator','/admin/categories',{name:'Denied'});
 check('partial autosave');await nav(base);
 await fill(editor,{description:'Sinov uchun litsenziyali namuna fotosuratli karnay. Haqiqiy savdo taklifi emas.',unit:'dona','attr:brend':'TEST',trade_state:safe?'review':'allowed',trade_evidence:'Synthetic only; not approved for real commerce'});
 let revision=await evaluate("document.querySelector('[name=revision]').value");
 await click(editor+' button[value=draft]');await until(()=>evaluate(`document.querySelector('[name=revision]').value!==${JSON.stringify(revision)}`));
 for(let i=0;i<2;i++){
  mark('photo '+i);const doc=await cdp('DOM.getDocument');const input=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector:`form[action="/admin/products/${edit}/images"] input[type="file"]`});
  await cdp('DOM.setFileInputFiles',{nodeId:input.nodeId,files:[path.join(fixture,safe?'stage-photo-'+i+'.webp':'final-test-'+i+'.png')]});await submit(`form[action="/admin/products/${edit}/images"]`);
  const photos=await evaluate("[...document.querySelectorAll('form[action*=\"/images/\"][enctype]')].map(f=>f.getAttribute('action'))");
  await submit(`form[action="${photos.at(-1)}"][enctype]`,{confirmed:!safe,primary:i===0,evidence:safe?'DEMO licensed photograph; reference photo, not verified inventory; see photo sources':'Locally generated synthetic image; use only with this synthetic test product'});
  if(safe){const config=demoConfig(),state=snapshot('photo provenance',edit),credits=JSON.parse(fs.readFileSync(path.join(fixture,'stage-photo-sources.json'),'utf8'));config.photo_sources[state.images.find(x=>x.id===Number(photos.at(-1).split('/').pop())).path]=credits[i];saveDemo(config);}
 }
 const vf=`form[action="/admin/products/${edit}/variants"]`;const vid=await evaluate(`document.querySelector(${JSON.stringify(vf)}).elements.namedItem('id').value`);
 assert(await evaluate(`document.querySelector('[name=mxik]')!==null && document.querySelector(${JSON.stringify(vf)}+' [name=barcode]')!==null && document.body.innerText.includes('SKU — shu variantning ichki kodi')`));
 await submit(vf,{sku:'FINAL-'+edit,barcode:safe?'':'TEST-'+edit,'attr:olcham':'42','attr:rang':'qora',price:'25000',active:'1'});
 await click(editor+' button[value=publish]');await until(()=>evaluate("document.querySelector('[data-save-status]').textContent==='Saytga chiqarildi.'"));
 let state=snapshot('published',edit);assert.equal(state.active,1);assert.equal(state.images.length,2);assert(state.images.every(i=>(safe?!i.confirmed:i.confirmed)&&i.has_evidence));assert.equal(state.variants[0].stock,0);assert.equal(state.variants[0].price,2500000);
 await deny('operator',`/admin/variants/${vid}/stock`,{quantity:'9',kind:'receipt',reason:'Denied'});
 check('photo variant publication');await widths('operator-editor',base,true);await widths('operator-photos',base,true,'#photos');await widths('operator-variants',base,true,'#variants');await widths('operator-codes',base,true,'.code-fields');await widths('operator-orders','/admin?view=operator',true);
 if(extras.product)await extras.product({edit,base,vid,snapshot});
 await login('warehouse');await nav('/admin?view=warehouse&q='+encodeURIComponent(name));await submit(`form[action="/admin/variants/${vid}/stock"]`,{quantity:'4',reason:'Synthetic receipt'});
 state=snapshot('receipt',edit);assert.equal(state.variants[0].stock,4);assert.equal(state.variants[0].reserved,0);
 await deny('warehouse',`/admin/products/${edit}`,{active:'0'});
 if(extras.registration)await extras.registration();
 await login('customer');await widths('home','/',true);
 assert(await evaluate("document.querySelector('[data-home-carousel]')!==null && document.querySelector('main img').naturalWidth>0"));
 await click('[data-category-carousel-next]');await sleep(500);
 assert(await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft>0"));
 check('restored home banner and category carousel');
 await widths('catalog','/katalog?q='+encodeURIComponent(name),true);
 const product=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");await widths('product',product,true);
 await click('[data-thumb]:nth-child(2)');assert(await evaluate("document.querySelector('[data-position]').textContent==='2 / 2'"));await click('[data-slide]:not([hidden]) [data-gallery-open]');assert(await evaluate("document.querySelector('dialog').open"));await click('[data-close]');
 await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:1,mobile:true});
 await evaluate("document.querySelector('[data-gallery]').scrollIntoView({block:'center',behavior:'instant'})");
 const box=await evaluate("(()=>{const r=document.querySelector('[data-gallery]').getBoundingClientRect();return {x:r.x+200,y:Math.max(100,r.y+60)};})()");
 await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[box]});await cdp('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:box.x-100,y:box.y}]});await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 await until(()=>evaluate("document.querySelector('[data-position]').textContent==='1 / 2'"));check('gallery next zoom touch');
 await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
 await widths('cart','/savat',true);
 if(extras.cart)await extras.cart({edit,vid,product,snapshot});
 assert(await evaluate("[...document.querySelectorAll('.cart-item img')].every(i=>i.getBoundingClientRect().width<=96&&i.getBoundingClientRect().height<=96)"));
 await deny('customer',`/admin/products/${edit}`,{active:'0'});
 await widths('checkout','/rasmiylashtirish',true);
 if(extras.checkout)await extras.checkout({shipping,edit,vid,snapshot});
 else await (await import('./browser_delivery.mjs')).confirm({submit,click,evaluate,until},shipping,'Synthetic final checkout');
 const order=await evaluate('location.pathname'),number=order.split('/').pop();
 state=snapshot('checkout',edit);assert.equal(state.variants[0].reserved,1);assert.equal(state.variants[0].stock,4);assert.equal(state.order.total,4200000);assert.equal(state.order.delivery_fee,1700000);assert.deepEqual(state.order.history,['new']);assert.equal(state.order.items[0].variant_id,Number(vid));
 await login('operator');await nav('/admin?view=operator&q='+number);const statusForm=await evaluate("document.querySelector('form[action$=\"/status\"]').getAttribute('action')");
 const warehouse=JSON.parse(fs.readFileSync(path.join(fixture,'final-fixture.json'),'utf8')).warehouse_id;
 await submit(`form[action="${statusForm}"]`,{status:'warehouse',warehouse_id:String(warehouse)});
 state=snapshot('handoff',edit);assert.equal(state.order.tasks.length,1);assert.equal(state.order.tasks[0].assigned_to,warehouse);assert.deepEqual(state.order.history,['new','warehouse']);assert.equal(state.variants[0].reserved,1);
 await deny('operator',statusForm,{status:'packing'},422);
 await login('customer');await widths('customer-picking','/profil',true);assert(await evaluate(`document.querySelector('a[href="${order}"]').innerText.includes('Yig‘ilyapti')`));check('handoff customer profile status');
 await login('warehouse');await widths('warehouse','/admin?view=warehouse&q='+number,true);
 for(const next of ['packing','shipped','delivered']){await nav('/admin?view=warehouse&q='+number);await submit(`form[action="${statusForm}"]`,{status:next});state=snapshot(next,edit);assert.equal(state.order.status,next);assert.equal(state.variants[0].stock,next==='packing'?4:3);assert.equal(state.variants[0].reserved,next==='packing'?1:0);assert.equal(state.order.total,4200000);if(extras.status)await extras.status({next,order,number,statusForm});}
 assert.deepEqual(state.order.history,['new','warehouse','packing','shipped','delivered']);assert.equal(state.order.payments.length,1);assert.equal(state.order.payments[0].status,'cash_on_delivery');
 await login('customer');await widths('customer-delivered','/profil',true);assert(await evaluate(`document.querySelector('a[href="${order}"]').innerText.includes('Yetkazildi')`));await nav(order);assert(await evaluate("document.body.innerText.includes('Yetkazildi') && document.body.innerText.includes('Naqd to‘lov kutilmoqda')"));check('warehouse delivered payment separate');
 await login('operator');await nav('/admin/products?q='+encodeURIComponent(name));
 await submit('form[action="/admin/products/bulk/preview"]',{['product_'+edit]:true});
 await submit('form[action="/admin/products/bulk/confirm"]',{reason:'Archive synthetic acceptance product; keep order history'});
 state=snapshot('archived',edit);assert.equal(state.active,0);assert.equal(state.variants[0].stock,3);assert.equal(state.order.status,'delivered');assert.equal(state.images.length,2);
 await nav('/katalog?q='+encodeURIComponent(name));assert(!await evaluate('!!document.querySelector(".catalog-card-link")'));
 await nav(base);await click(editor+' button[value=publish]');await until(()=>evaluate("document.querySelector('[data-save-status]').textContent==='Saytga chiqarildi.'"));
 state=snapshot('restored',edit);assert.equal(state.active,1);assert.equal(state.order.total,4200000);assert.equal(state.variants[0].reserved,0);check('archive restore preserves history and photos');
 await login('superadmin');await widths('superadmin-audit','/admin/audit',true);await widths('superadmin-rights','/admin/users',true);await widths('reports','/admin/reports',true);
 const additional=extras.finish?await extras.finish({edit,vid,order,number,statusForm,shipping,product,snapshot}):{};
 return {actions,checkpoints,denials,...additional,real_product_photo:'awaiting verified owner-supplied photo; synthetic fixtures only',product_id:edit,variant_id:vid,flow:'category -> autosave -> media -> variant -> publish -> stock -> checkout -> assigned warehouse -> delivered'};
}
