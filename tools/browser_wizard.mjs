import assert from 'node:assert/strict';
import path from 'node:path';
export async function run({login,nav,submit,fill,click,evaluate,cdp,until,fixture,mark}){
  const shipping=await (await import('./browser_delivery.mjs')).configure({login,nav,submit,evaluate});
  const name='Wizard browser '+Date.now();await login('product_admin');await nav('/admin/categories');
  await submit('form[action="/admin/categories"]',{name});
  const cid=await evaluate(`document.querySelector('input[name="name"][value="${name}"]').closest('form').querySelector('input[name="id"]').value`);
  const af=`form[action="/admin/categories/${cid}/attributes"]:not(:has(input[name="id"]))`;
  for(const preset of ['Brend','O‘lcham','Rang']){
    await nav('/admin/categories');mark('preset '+preset);
    await evaluate(`(()=>{const f=document.querySelector(${JSON.stringify(af)});const s=f.querySelector('[data-attribute-preset]');s.value=${JSON.stringify(preset)};s.dispatchEvent(new Event('change',{bubbles:true}));})()`);
    assert(await evaluate(`document.querySelector(${JSON.stringify(af)}).querySelector('[data-attribute-choices]').hidden`));
    await submit(af,{required:true});
  }
  await login('operator');mark('wizard category');await nav('/admin/products?edit=new');
  await evaluate(`(()=>{const s=document.querySelector('[name="form_category"]');s.value=${JSON.stringify(cid)};s.dispatchEvent(new Event('change',{bubbles:true}));})()`);
  await until(()=>evaluate("!!document.querySelector('[name=\"attr:brend\"]')"));
  await submit('form[action="/admin/products"]',{name,description:'Synthetic browser product for workflow verification',unit:'dona','attr:brend':'Nike'});
  const edit=await evaluate('new URL(location.href).searchParams.get("edit")');const base='/admin/products?edit='+edit;
  assert(await evaluate("new URL(location.href).searchParams.get('step')==='3'"));mark('wizard upload');
  const doc=await cdp('DOM.getDocument');const input=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'input[type="file"]'});
  await cdp('DOM.setFileInputFiles',{nodeId:input.nodeId,files:[path.join(fixture,'wizard-test.png')]});
  await submit(`form[action="/admin/products/${edit}/images"]`);
  await submit('form[action*="/images/"]',{confirmed:true,primary:true,evidence:'Synthetic test image generated locally for this synthetic product'});
  await click('a[href$="step=4"]');await until(()=>evaluate("!!document.querySelector('form[action$=\"/variants\"]')"));
  const vf=`form[action="/admin/products/${edit}/variants"]`;const vid=await evaluate(`document.querySelector(${JSON.stringify(vf)}).elements.namedItem('id').value`);
  await submit(vf,{sku:'WIZ-'+edit,'attr:olcham':'42','attr:rang':'qora',price:'25000',active:'1'});
  await nav(base+'&step=5');assert(await evaluate("document.body.innerText.includes('qora')"));await submit(`form[action="/admin/products/${edit}"]`);
  await login('warehouse');await nav('/admin?view=warehouse&q='+encodeURIComponent(name));await submit(`form[action="/admin/variants/${vid}/stock"]`,{quantity:'4',reason:'Synthetic browser receipt'});
  await login('customer');await nav('/katalog?q='+encodeURIComponent(name));const product=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");await nav(product);
  assert(await evaluate("document.body.innerText.includes('qora') && document.body.innerText.includes('42')"));
  await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
  await nav('/savat');assert(await evaluate("document.body.innerText.includes('qora')"));await nav('/rasmiylashtirish');await (await import('./browser_delivery.mjs')).confirm({submit,click,evaluate,until},shipping,'Synthetic wizard checkout');
  const order=await evaluate('location.pathname');const number=order.split('/').pop();
  await login('operator');await nav('/admin?view=operator&q='+number);const statusForm=await evaluate("document.querySelector('form[action$=\"/status\"]').getAttribute('action')");await submit(`form[action="${statusForm}"]`,{status:'warehouse'});
  await login('warehouse');await nav('/admin?view=warehouse&q='+number);assert(await evaluate(`document.body.innerText.includes('WIZ-${edit}')&&document.body.innerText.includes('qora')`));await submit('form[action$="/claim"]');
  await nav('/admin?view=warehouse&q='+number);await submit(`form[action="${statusForm}"]`,{status:'packing'});
  await login('customer');await nav(order);assert(await evaluate("document.body.innerText.includes('Qadoqlandi')"));
  return {steps:5,presets:3,product_id:edit,variant_id:vid,flow:'category preset -> product draft -> photo -> variant/price -> publish -> stock -> customer variant/cart/order -> handoff -> packing',passed:true};
}
