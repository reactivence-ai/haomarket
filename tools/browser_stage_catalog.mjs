import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark}){
 const name='STAGES catalog '+Date.now(),state={};
 await login('product_admin');await nav('/admin/categories');await submit('form[action="/admin/categories"]',{name});
 const lookup=async n=>evaluate(`document.querySelector('input[name=name][value="${n}"]').closest('form').elements.id.value`);
 const parent=await lookup(name);await submit('form[action="/admin/categories"]',{name:name+' child',parent_id:parent});const cid=await lookup(name+' child');
 const af=`form[action="/admin/categories/${parent}/attributes"]:not(:has(input[name=id]))`;
 for(const data of [
  {label:'Brend',key:'brend',kind:'text',scope:'product',required:true},
  {label:'Vazn',key:'weight',kind:'number',unit:'kg',scope:'product',required:true},
  {label:'Materiallar',key:'materials',kind:'multichoice',choices:'Paxta,Jun',scope:'product',required:true},
  {label:'Rang',key:'rang',kind:'choice',choices:'Oq,Qora',scope:'variant',required:true}
 ]){mark('attribute '+data.key);await fill(af,{kind:data.kind});await submit(af,data);}
 await widths('stage1-admin','/admin/categories',true);
 await login('operator');await nav('/admin/products?edit=new');await fill('[data-category-select]',{form_category:cid});await until(()=>evaluate("!!document.querySelector('[data-product-editor]')"));
 const editor='[data-product-editor]';
 assert(await evaluate("document.body.innerText.includes('Vazn (kg)')&&document.querySelector('[name=\"attr:materials\"]').multiple"));
 await fill(editor,{name:name+' mahsulot',description:'Faqat ajratilgan sinov nusxasi',unit:'dona','attr:brend':'Sinov','attr:weight':'1.25'});
 await evaluate("for(const o of document.querySelector('[name=\"attr:materials\"]').options)o.selected=true");await click(editor+' button[value=draft]');await until(()=>evaluate("Number(document.querySelector('[name=revision]').value)>0"));
 const pid=await evaluate('new URL(location.href).searchParams.get("edit")');state.product_id=pid;state.category_id=cid;const url='/admin/products?edit='+pid;
 await nav(url);assert.deepEqual(await evaluate("[...document.querySelector('[name=\"attr:materials\"]').selectedOptions].map(x=>x.value)"),['Paxta','Jun']);
 await fill(editor,{mxik:'invalid'});await click(editor+' button[value=draft]');await until(()=>evaluate("document.querySelector('[data-save-status]').textContent.includes('Saqlanmadi')"));assert.equal(await evaluate("document.querySelector('[name=\"attr:weight\"]').value"),'1.25');await fill(editor,{mxik:''});
 const revision=await evaluate("document.querySelector('[name=revision]').value");await click(editor+' button[value=draft]');await until(()=>evaluate(`document.querySelector('[name=revision]').value!==${JSON.stringify(revision)}`));
 const vf=`form[action="/admin/products/${pid}/variants"]`;await submit(vf,{sku:'STAGES-'+pid,price:'12500','attr:rang':'Oq',active:'1',barcode:''});
 const add=vf+':has(input[name=id][value=""])';await submit(add,{sku:'STAGES-'+pid,label:'Saqlanadigan nom',price:'13500','attr:rang':'Qora',active:'1',barcode:''});
 assert(await evaluate("document.body.innerText.includes('Bu SKU boshqa variantda mavjud')"));assert.equal(await evaluate(`document.querySelector(${JSON.stringify(add)}).elements.label.value`),'Saqlanadigan nom');await nav(url);
 await widths('stage1-operator',url,true);await widths('stage1-variants',url,true,'#variants');
 await login('product_admin');await nav('/admin/categories');await submit('form[action="/admin/categories"]',{name:name+' incompatible'});const other=await lookup(name+' incompatible');
 await login('operator');await nav(url+'&form_category='+other);await click(editor+' button[value=draft]');await until(()=>evaluate("document.querySelector('[data-form-errors]').textContent.includes('Kategoriya almashtirilmadi')"));
 await nav(url);assert.equal(await evaluate("document.querySelector('[name=category_id]').value"),cid);assert.equal(await evaluate("document.querySelector('[name=\"attr:brend\"]').value"),'Sinov');
 state.draft_reopened=true;state.invalid_values_retained=true;state.incompatible_category_rejected=true;state.multi_choice_and_unit=true;state.duplicate_sku_retained=true;
 fs.writeFileSync(path.join(fixture,'stage-catalog.json'),JSON.stringify(state,null,2));return {passed:true,...state};
}
