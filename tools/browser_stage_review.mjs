import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';

export async function run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark}){
 const state=JSON.parse(fs.readFileSync(path.join(fixture,'stage-catalog.json'),'utf8')),pid=state.product_id,url='/admin/products?edit='+pid;
 const snapshot=()=>JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'acceptance_snapshot.py'),fixture,pid],{encoding:'utf8',windowsHide:true}));
 async function file(selector,index){const doc=await cdp('DOM.getDocument');const input=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector});await cdp('DOM.setFileInputFiles',{nodeId:input.nodeId,files:[path.join(fixture,'stage-photo-'+index+'.webp')]});}
 await login('operator');await nav(url);mark('draft gallery upload');
 const upload=`form[action="/admin/products/${pid}/images"]`;
 for(let i=0;i<3;i++){await file(upload+' input[type=file]',i%2);await submit(upload);}
 const images=snapshot().images.slice(-3),first=`form[action="/admin/products/${pid}/images/${images[0].id}"][enctype]`,second=`form[action="/admin/products/${pid}/images/${images[1].id}"][enctype]`;
 await submit(first,{primary:true,confirmed:false,evidence:'DEMO licensed photograph; reference only, original license retained in stage-photo-sources.json'});
 await submit(second,{position:'1',confirmed:false,evidence:'DEMO licensed photograph; second view, reference only'});
 const before=snapshot(),original=before.images.find(i=>i.id===images[0].id).path;
 await file(first+' input[type=file]',1);await submit(first,{confirmed:false});
 const replaced=snapshot().images.find(i=>i.id===images[0].id);assert.notEqual(replaced.path,original);assert.equal(replaced.confirmed,0);
 assert(fs.existsSync(path.join(import.meta.dirname,'..',original)),'Original upload retained');
 await file(first+' input[type=file]',0);await submit(first,{confirmed:false,primary:true});
 const remove=`form[action="/admin/products/${pid}/images/${images[2].id}"]:not([enctype])`;
 await click(remove+' button[name=remove]');await until(()=>evaluate(`!document.querySelector('form[action="/admin/products/${pid}/images/${images[2].id}"]')`));
 const after=snapshot();assert.equal(after.images.length,before.images.length-1);assert.equal(after.images[0].id,images[0].id);assert.deepEqual(after.variants,before.variants);assert(after.images.every(i=>i.confirmed===0));
 await widths('stage1-gallery',url,true,'#photos');await widths('stage1-attributes',url,true,'label:has([name="attr:materials"])');
 await login('product_admin');await widths('stage1-schema','/admin/categories',true,`details:has(form[action="/admin/categories/${Number(state.category_id)-1}/attributes"])`);
 await login('superadmin');await widths('stage1-image-audit','/admin/audit?q=image.remove',true);assert(await evaluate("document.body.innerText.includes('image.remove')"));
 mark('report filters actual forms');await nav('/admin/reports');await submit('form.admin-filters',{category_id:state.category_id,product_id:pid,from:'2026-01-01',to:'2026-12-31'});
 assert(await evaluate(`document.querySelector('[name=product_id]').value===${JSON.stringify(pid)}`));
 await widths('stage4-report-filter',await evaluate('location.pathname+location.search'),true);
 const query=await evaluate('location.pathname+location.search');await submit('form.admin-filters',{staff_id:JSON.parse(fs.readFileSync(path.join(fixture,'final-fixture.json'),'utf8')).warehouse_id});
 assert(await evaluate("document.querySelector('[data-order-summary]').innerText.includes('Buyurtmalar va to‘lovlar')"));
 await widths('stage4-responsible',await evaluate('location.pathname+location.search'),true,'[data-order-summary]');
 await login('warehouse');await widths('stage4-warehouse-report',query+'&staff_id=999999',true);assert(await evaluate("!document.querySelector('[name=staff_id]')&&!document.body.innerText.includes('Tasdiqlangan to‘lovlar:')"));
 return {passed:true,product_id:pid,images_upload_replace_reorder_remove:true,original_file_kept:true,variants_unchanged:true,demo_not_approved:true,report_filters:true,warehouse_finance_hidden:true};
}
