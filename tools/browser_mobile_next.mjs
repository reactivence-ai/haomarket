import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
export async function run({nav,login,submit,fill,click,evaluate,cdp,until,fixture,output,mark}){
 const root=path.resolve(import.meta.dirname,'..'),pid=236;
 const snap=()=>JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'seven_snapshot.py'),fixture,String(pid)],{encoding:'utf8',windowsHide:true}));
 const before=snap(),stable=p=>{const {images,audit,...rest}=p;return rest;};
 const ffile=path.join(fixture,'presentation.json'),config=JSON.parse(fs.readFileSync(ffile,'utf8'));
 config.demo_preview_ids=[...new Set([...(config.demo_preview_ids||[]),pid])];fs.writeFileSync(ffile,JSON.stringify(config));
 const source=before.images.slice(0,2);assert.equal(source.length,2);
 await login('operator');const uploaded=[];
 for(const photo of source){
  mark('operator upload '+photo.id);await nav('/admin/products?edit='+pid);
  const form=`form[action="/admin/products/${pid}/images"]`,doc=await cdp('DOM.getDocument'),node=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector:form+' input[type=file]'});
  await cdp('DOM.setFileInputFiles',{nodeId:node.nodeId,files:[path.join(root,photo.path)]});await submit(form);
  const added=snap().images.find(x=>!before.images.some(j=>j.id===x.id)&&!uploaded.some(j=>j.id===x.id));assert(added);assert.equal(added.confirmed,0);
  await nav('/admin/products?edit='+pid);await submit(`form[action="/admin/products/${pid}/images/${added.id}"]`,{position:String(5+uploaded.length),evidence:photo.evidence,confirmed:false});uploaded.push(snap().images.find(x=>x.id===added.id));
 }
 const selected=uploaded[1];await nav('/admin/products?edit='+pid);
 await submit(`form[action="/admin/products/${pid}/images/${selected.id}"]`,{position:'0',primary:true,confirmed:false});
 assert.equal(snap().images[0].id,selected.id);
 const other=uploaded[0];await nav('/admin/products?edit='+pid);
 await submit(`form[action="/admin/products/${pid}/images/${other.id}"]`,{position:'2',confirmed:false});
 mark('media validation retains fields');await nav('/admin/products?edit='+pid);
 const form=`form[action="/admin/products/${pid}/images/${other.id}"]`,invalid='Existing source note; validation retention check '+ 'x'.repeat(510);
 await submit(form,{position:'3',evidence:invalid,primary:true,confirmed:false});
 assert(await evaluate('!!document.querySelector("[data-media-error]")'));
 assert.equal(await evaluate(`document.querySelector(${JSON.stringify(form)}).elements.evidence.value`),invalid);
 assert.equal(await evaluate(`document.querySelector(${JSON.stringify(form)}).elements.position.value`),'3');
 assert(await evaluate(`document.querySelector(${JSON.stringify(form)}).elements.primary.checked`));
 mark('core validation retains entered fields');await nav('/admin/products?edit='+pid);
 const originalName=await evaluate('document.querySelector("[data-product-editor]").elements.name.value');
 await fill('[data-product-editor]',{name:originalName,mxik:'123'});await click('[data-product-editor] button[value="draft"]');
 await until(()=>evaluate('document.querySelector("[data-save-status]").textContent.includes("Saqlanmadi")'));
 assert.equal(await evaluate('document.querySelector("[data-product-editor]").elements.mxik.value'),'123');
 await nav('/admin/products?edit='+pid);await fill('[data-product-editor]',{name:originalName,mxik:'123'});
 await cdp('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
 await click('[data-product-editor] button[value="draft"]');await until(()=>evaluate('document.querySelector("[data-save-status]").textContent.includes("Aloqa uzildi")'));
 assert.equal(await evaluate('document.querySelector("[data-product-editor]").elements.mxik.value'),'123');
 await cdp('Network.emulateNetworkConditions',{offline:false,latency:0,downloadThroughput:-1,uploadThroughput:-1});
 assert.deepEqual(stable(snap()),stable(before));assert(snap().images.every(i=>!i.confirmed));
 const expected=snap().images.map(i=>i.path),checks=[];
 await nav('/katalog?collection=tests');const route=await evaluate(`document.querySelector('a[href$="-${pid}"]').getAttribute('href')`);assert(route);
 await nav(route);const variant=await evaluate('document.querySelector("[name=variant_id] option:not([disabled])").value');
 await fill('[data-cart-add-form]',{variant_id:variant,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate('Number(document.querySelector("[data-cart-count]").textContent.trim())>0'));
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<500});
  for(const [label,url] of [['catalog','/katalog?collection=tests'],['product',route],['cart','/savat']]){
   mark(label+' consistency '+width);await nav(url);
   const selector=label==='product'?'[data-slide] img':label==='catalog'?`a[href$="-${pid}"] img`:`.cart-item img`;
   const paths=await evaluate(`[...document.querySelectorAll(${JSON.stringify(selector)})].map(i=>i.getAttribute('src'))`);
   if(label==='product')assert.deepEqual(paths,expected);else assert(paths.includes(selected.path),label+' primary mismatch');
   await until(()=>evaluate(`[...document.querySelectorAll(${JSON.stringify(selector)})].filter(i=>i.getClientRects().length).every(i=>i.complete&&i.naturalWidth>0)`));
   assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'));
   await evaluate(`document.querySelector(${JSON.stringify(selector)}).scrollIntoView({block:'center',behavior:'instant'})`);
   fs.writeFileSync(path.join(output,label+'-'+width+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));checks.push({width,label,paths});
  }
 }
 return {passed:true,product:pid,uploads:uploaded.map(i=>i.id),primary:selected.id,ordered_paths:expected,checks,media_validation_retains_fields:true,core_validation_retains_fields:true,network_failure_retains_fields:true,approval_changes:0,new_users:0,scope:'isolated existing DEMO236; reused exact existing source images; not genuine inventory approval'};
}
