import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
export async function run({nav,login,submit,evaluate,cdp,fixture,output,mark}){
 const root=path.resolve(import.meta.dirname,'..');
 const snapshot=()=>JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'seven_snapshot.py'),fixture,'236'],{encoding:'utf8',windowsHide:true}));
 const stable=p=>{const {images,audit,...rest}=p;return rest;};const before=snapshot();
 await login('operator');await nav('/admin/products?edit=236');mark('existing operator uploads existing product photo');
 const form='form[action="/admin/products/236/images"]';
 async function file(selector,local){const d=await cdp('DOM.getDocument'),n=await cdp('DOM.querySelector',{nodeId:d.root.nodeId,selector:selector+' input[type=file]'});assert(n.nodeId);await cdp('DOM.setFileInputFiles',{nodeId:n.nodeId,files:[local]});}
 await file(form,path.join(root,before.images[0].path));await submit(form);
 const uploaded=snapshot();assert.deepEqual(stable(uploaded),stable(before));
 const added=uploaded.images.find(i=>!before.images.some(j=>j.id===i.id));assert(added);assert.equal(added.confirmed,0);
 const reference=JSON.parse(fs.readFileSync(path.join(root,'.media-originals','ref-'+path.parse(added.path).name+'.json')));
 assert(fs.readFileSync(path.join(root,'.media-originals',reference.file)).equals(fs.readFileSync(path.join(root,before.images[0].path))));
 assert(fs.readdirSync(path.join(root,'assets/products/responsive')).length>0);
 await nav('/admin/products?edit=236');const replace=`form[action="/admin/products/236/images/${added.id}"]`;
 await file(replace,path.join(root,before.images[1].path));await submit(replace,{confirmed:false,position:'2',evidence:before.images[1].evidence});
 const replaced=snapshot(),current=replaced.images.find(i=>i.id===added.id);assert.deepEqual(stable(replaced),stable(before));assert.notEqual(current.path,added.path);assert.equal(current.confirmed,0);assert(fs.existsSync(path.join(root,added.path)));
 await evaluate("document.querySelector('#photos').scrollIntoView({block:'start',behavior:'instant'})");
 fs.writeFileSync(path.join(output,'operator-upload.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
 return {passed:true,product:236,added_image:added.id,raw_original_preserved:true,replacement_changes_url:true,previous_file_retained:true,product_variants_stock_status_unchanged:true,approval:0,new_accounts:0,scope:'separate database copy; existing operator form'};
}
