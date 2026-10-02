import assert from 'node:assert/strict';
export async function run({login,nav,submit,fill,evaluate,mark,baseline}){
  await login('product_admin');await nav('/admin/categories');
  const cid=await evaluate(`document.querySelector('input[name="name"][value="Sport oyoq kiyimlari"]').closest('form').querySelector('input[name="id"]').value`);
  const selector=`form[action="/admin/categories/${cid}/attributes"]:not(:has(input[name="id"]))`;
  const valid={key:'brend',label:'Brend',kind:'text',scope:'product',required:true,choices:'',reason:'Mahsulot brendini ko‘rsatish'};
  mark('invalid attribute key');await submit(selector,{...valid,key:'Brend'});
  const invalid=await evaluate(`({status:performance.getEntriesByType('navigation')[0].responseStatus,inline:!!document.querySelector('form[action="/admin/categories/${cid}/attributes"]'),generic:document.body.innerText.includes('Xususiyat noto‘g‘ri')})`);
  await nav('/admin/categories');await fill(selector,valid);
  const payload=await evaluate(`Object.fromEntries([...new FormData(document.querySelector(${JSON.stringify(selector)}))].filter(([k])=>k!=='_token'))`);
  mark('valid brend attribute');await submit(selector,valid);await nav('/admin/categories');
  assert(await evaluate(`!!document.querySelector('form[action="/admin/categories/${cid}/attributes"] input[name="key"][value="brend"]')`),'brend not persisted');
  if(baseline)return {baseline:true,cid,invalid,payload,valid_persisted:true};
  assert.equal(invalid.status,422);assert(invalid.inline);assert(!invalid.generic);
  mark('duplicate attribute');await submit(selector,valid);
  assert(await evaluate(`document.body.innerText.includes('bunday kalit mavjud')&&document.querySelector(${JSON.stringify(selector)}).elements.namedItem('key').value==='brend'`));
  for(const [key,label] of [['olcham','O‘lcham'],['rang','Rang']]){
    await nav('/admin/categories');mark('variant attribute '+key);await submit(selector,{...valid,key,label,scope:'variant'});
  }
  await nav('/admin/categories');
  const persisted=await evaluate(`['brend','olcham','rang'].every(k=>!!document.querySelector('form[action="/admin/categories/${cid}/attributes"] input[name="key"][value="'+k+'"]'))`);assert(persisted);
  await login('operator');await nav('/admin/products?edit=new&form_category='+cid);
  assert(await evaluate("!!document.querySelector('input[name=\"attr:brend\"]')"));
  const name='Attribute acceptance '+Date.now();mark('operator attribute value');
  await submit('form[action="/admin/products"]',{name,'attr:brend':'Nike',unit:'dona',price:'1000',active:'0',reason:'Isolated attribute acceptance'});
  await nav('/admin/products?q='+encodeURIComponent(name));
  const edit=await evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).find(h=>/^\\/admin\\/products\\?edit=\\d+$/.test(h))");await nav(edit);
  assert(await evaluate("document.querySelector('input[name=\"attr:brend\"]').value==='Nike' && !!document.querySelector('input[name=\"attr:olcham\"]') && !!document.querySelector('input[name=\"attr:rang\"]')"));
  return {cid,invalid,payload,valid_persisted:true,variant_fields_persisted:true,operator_fields_visible:true,operator_value_persisted:true,duplicate_inline:true};
}
