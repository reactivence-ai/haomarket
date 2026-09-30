// Additional action-level tests use the existing CDP harness and existing accounts.
import assert from 'node:assert/strict';
import path from 'node:path';
import fs from 'node:fs';
export async function remaining({login,nav,submit,evaluate,fixture,credentials,mark}){
  const previous=fs.readdirSync(fixture).filter(n=>n.startsWith('browser-')).sort().reverse().map(n=>path.join(fixture,n,'result.json')).filter(f=>fs.existsSync(f)).map(f=>JSON.parse(fs.readFileSync(f,'utf8'))).find(r=>r.passed&&r.mode==='actions');
  assert(previous);const pid=previous.product_id,edit='/admin/products?edit='+pid,done=[];
  const check=s=>{done.push(s);mark(s);};await login('product_admin');await nav(edit);
  const fresh=`form[action="/admin/products/${pid}/variants"]:has(input[name="id"][value=""])`,sku='EXTRA-'+Date.now();
  await submit(fresh,{sku,label:'Extra canvas',price:'19000',active:'1','attr:capacity':'512',reason:'Browser new variant'});check('new variant');
  const id=await evaluate(`[...document.querySelectorAll('form[action="/admin/products/${pid}/variants"]')].find(f=>f.elements.sku.value===${JSON.stringify(sku)}).elements.id.value`);
  await submit(`details:has(input[name="id"][value="${id}"]) form`,{active:'0',reason:'Variant archive'});check('variant archive');
  await nav('/admin/products');await submit('form.admin-filters',{q:sku,active:'1'});assert(await evaluate(`!!document.querySelector('a[href="${edit}"]')`));check('product filter button SKU');
  await login('superadmin');await nav('/admin/users');await submit('form.admin-filters',{q:credentials('operator').email,role:'operator'});
  const action=await evaluate(`document.querySelector('form[action^="/admin/users/"]').getAttribute('action')`);
  await submit(`form[action="${action}"]`,{role:'warehouse',reason:'Existing role test'});await nav('/admin/users?q='+encodeURIComponent(credentials('operator').email));
  await submit(`form[action="${action}"]`,{role:'operator',reason:'Restore existing role'});check('existing role change restore');
  await nav('/admin/audit');await submit('form.admin-filters',{q:'user.access'});assert(await evaluate("document.body.innerText.includes('user.access')"));check('audit filter button');
  await nav('/admin/reports');await submit('form.admin-filters',{from:'2026-09-01',to:'2026-09-30',q:sku,mode:'unsold'});assert(await evaluate(`document.body.innerText.includes(${JSON.stringify(sku)})`));check('period report filter button');
  return {actions:done,product_id:pid};
}
export async function run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,credentials,fixture,mark,productOnly=false}){
  const done=[];const check=s=>{done.push(s);mark(s);};const suffix=String(Date.now());
  await login('superadmin');await nav('/admin/categories');check('category create');
  const createCat='form[action="/admin/categories"]:has(input[name="id"][value=""])';
  await submit(createCat,{name:'Audit parent '+suffix,reason:'Browser category'});
  mark('category saved; locating new category');
  const cid=await evaluate(`[...document.querySelectorAll('form[action="/admin/categories"]')].find(f=>f.elements.name.value===${JSON.stringify('Audit parent '+suffix)}).elements.id.value`);
  mark('category located; adding material');
  await submit(`form[action="/admin/categories/${cid}/attributes"]`,{key:'material',label:'Material',kind:'choice',scope:'product',required:true,choices:'Canvas,Paper',reason:'Browser attribute'});check('required product attribute');
  await submit(`form[action="/admin/categories/${cid}/attributes"]`,{key:'capacity',label:'Capacity',kind:'number',scope:'variant',required:true,choices:'',reason:'Browser variant attribute'});check('required variant attribute');
  await submit(createCat,{name:'Audit child '+suffix,parent_id:cid,reason:'Browser child'});
  const child=await evaluate(`[...document.querySelectorAll('form[action="/admin/categories"]')].find(f=>f.elements.name.value===${JSON.stringify('Audit child '+suffix)}).elements.id.value`);
  const catForm=`form[action="/admin/categories"]:has(input[name="id"][value="${child}"])`;
  await submit(catForm,{name:'Audit renamed '+suffix,active:'0',reason:'Category archive'});await submit(catForm,{active:'1',reason:'Category restore'});check('category edit archive restore');
  await login('product_admin');await nav('/admin/products?edit=new');
  await submit('form[method="get"]:has(select[name="form_category"])',{form_category:child});
  const name='AUDIT CANVAS '+suffix,pf='form[action="/admin/products"]';
  await fill(pf,{name,category:'',brand:'Owned test',unit:'dona',source:'Synthetic owned fixture',description:'Synthetic audit canvas, not an original product',price:'22000',active:'1',reason:'Browser create'});
  assert(!await evaluate(`document.querySelector('${pf}').checkValidity()`));
  await submit(pf,{'attr:material':'Canvas'});check('product create required fields');
  await nav('/admin/products?q='+encodeURIComponent(name));
  const edit=await evaluate(`document.querySelector('a[href^="/admin/products?edit="]:not([href$="new"])')?.getAttribute('href')`);
  assert(edit);const pid=Number(edit.match(/\d+$/)[0]);await nav(edit);
  await submit(`form[action="/admin/products/${pid}"]`,{description:'Updated owned canvas',price:'24000',reason:'Browser edit'});check('product edit');await nav(edit);
  const vid=await evaluate(`([...document.querySelectorAll('form[action="/admin/products/${pid}/variants"]')].map(f=>f.elements.id.value).find(Boolean))`);
  const vf=`details:has(input[name="id"][value="${vid}"]) form`;
  await submit(vf,{sku:'AUDIT-'+suffix,label:'Canvas 256',price:'18000',active:'1','attr:capacity':'256',reason:'Browser SKU'});check('variant edit price activation');
  for(const n of [1,2]){
    await nav(edit);const doc=await cdp('DOM.getDocument');const input=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'input[type="file"]'});
    await cdp('DOM.setFileInputFiles',{nodeId:input.nodeId,files:[path.join(fixture,'owned-test-'+n+'.png')]});
    await submit(`form[action="/admin/products/${pid}/images"]`,{reason:'Owned synthetic image'});
  }
  const photos=await evaluate(`([...document.querySelectorAll('form[action^="/admin/products/${pid}/images/"]')].map(f=>f.getAttribute('action')))`);
  for(const [i,photo] of photos.entries())await submit(`form[action="${photo}"]`,{position:String(1-i),confirmed:true,primary:i===1,evidence:'Generated owned synthetic canvas; matches this synthetic test product',reason:'Synthetic evidence approval'});
  await submit(`form[action="${photos[1]}"]`,{primary:true,reason:'Replay primary'});check('photo upload evidence order primary replay');
  await submit(`form[action="${photos[0]}"]`,{confirmed:false,reason:'Revoke synthetic approval'});check('photo revoke');
  const selectedPhoto=await evaluate(`document.querySelector('form[action="${photos[1]}"]').closest('article').querySelector('img').getAttribute('src')`);
  assert(await evaluate(`document.querySelector('form[action="${photos[1]}"]').closest('article').innerText.includes('Asosiy rasm')`));
  assert(await evaluate(`document.querySelector('form[action="${photos[0]}"]').elements.evidence.value.includes('owned synthetic')`));
  await nav('/admin/import');const header='name,category_id,sku,price,brand,unit,source,description,attributes,variant_attributes\n';
  await submit('form[action="/admin/import/preview"]',{csv:header+`Import invalid,${child},I-${suffix},-1,Test,dona,Test,Test,{},{}\n`});assert(await evaluate("!!document.querySelector('[role=alert]')"));check('import validation');
  const row=[`Import ${suffix}`,child,`I-${suffix}`,'1000','Test','dona','Test','Test',JSON.stringify({material:'Canvas'}),JSON.stringify({capacity:'512'})].map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',');
  const sample=productOnly?fs.readFileSync(path.join(import.meta.dirname,'../examples/product-import.csv'),'utf8').replace('CATEGORY_ID',child).replace('SAMPLE-CANVAS-001','SAMPLE-'+suffix):header+row+'\n';
  await submit('form[action="/admin/import/preview"]',{csv:sample});await submit('form[action="/admin/import/confirm"]',{reason:'Browser import confirm'});check('import preview confirm');
  await nav(edit);await submit(`form[action="/admin/products/${pid}"]`,{active:'0',reason:'Browser archive'});await nav('/katalog?q='+encodeURIComponent(name));assert(await evaluate("document.querySelectorAll('.catalog-card').length===0"));
  await nav(edit);await submit(`form[action="/admin/products/${pid}"]`,{active:'1',reason:'Browser restore'});check('product archive restore');
  await login('warehouse');await nav('/admin?view=warehouse&q='+encodeURIComponent(name));await submit(`form[action="/admin/variants/${vid}/stock"]`,{kind:'receipt',quantity:'5',reason:'Browser receipt'});
  await nav('/admin?view=warehouse&q='+encodeURIComponent(name));await submit(`form[action="/admin/variants/${vid}/stock"]`,{kind:'adjustment',quantity:'-1',reason:'Browser correction'});check('warehouse receipt correction');
  await login('customer');await nav('/katalog?q='+encodeURIComponent(name));assert(await evaluate("document.body.innerText.includes('18,000')"));
  assert(await evaluate(`[...document.images].some(i=>i.getAttribute('src')===${JSON.stringify(selectedPhoto)})`));
  const productPath=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");await nav(productPath);assert(await evaluate("document.body.innerText.includes('Updated owned canvas')"));
  assert(await evaluate(`[...document.images].some(i=>i.getAttribute('src')===${JSON.stringify(selectedPhoto)})`));
  await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));await nav('/savat');assert(await evaluate("document.body.innerText.includes('18 000')||document.body.innerText.includes('18,000')"));check('catalog detail cart consistency');
  assert(await evaluate(`[...document.images].some(i=>i.getAttribute('src')===${JSON.stringify(selectedPhoto)})`));
  await login('superadmin');await nav('/admin/settings');
  await submit('form[action="/admin/settings"]',{catalog_notice:'Synthetic audit notice',delivery_notice:'Synthetic test only: region TEST; price TEST; duration TEST',terms:'Synthetic approved test terms',privacy:'Synthetic privacy fixture',returns:'Synthetic returns fixture',reason:'Browser settings test'});
  for(const route of ['/shartlar','/maxfiylik','/qaytarish']){await nav(route);assert(await evaluate("document.body.innerText.includes('Synthetic')"));}check('settings save public policies');
  if(productOnly){await login('customer');await nav(productPath);await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await sleep(400);await nav('/rasmiylashtirish');assert(await evaluate("document.body.innerText.includes('region TEST; price TEST; duration TEST')"));check('delivery text in checkout');return {actions:done,product_id:pid,variant_id:vid,synthetic_only:true};}
  await nav('/admin/users?q='+encodeURIComponent(credentials('operator').email));
  const uf=await evaluate(`document.querySelector('form[action^="/admin/users/"]')?.getAttribute('action')`);assert(uf);
  await submit(`form[action="${uf}"]`,{status:'blocked',reason:'Browser existing user block'});await nav('/admin/users?q='+encodeURIComponent(credentials('operator').email));await submit(`form[action="${uf}"]`,{status:'active',reason:'Restore existing user'});check('existing user block restore');
  await nav('/admin/audit?q=settings.update');assert(await evaluate("!!document.querySelector('a[href*=csv]')"));const exported=await evaluate("fetch(document.querySelector('a[href*=csv]').href).then(async r=>({status:r.status,type:r.headers.get('content-type'),body:(await r.text()).includes('settings.update')}))");assert(exported.status===200&&exported.body&&exported.type.includes('text/csv'));check('audit filter CSV');
  await nav('/admin/reports?mode=unsold');assert(await evaluate("document.querySelector('select[name=mode]').value==='unsold'"));check('report unsold filter');
  await nav('/admin/products');const next=await evaluate("[...document.querySelectorAll('.admin-pagination a')].find(a=>a.textContent==='Keyingi')?.getAttribute('href')");if(next){await click('.admin-pagination a:last-of-type');await sleep(300);assert(await evaluate("location.search.includes('page=2')"));}check('product pagination');
  await click('form[action="/chiqish"] button');await sleep(300);check('staff logout');
  return {actions:done,product_id:pid,variant_id:vid};
}
