import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,credentials,mark}){
 const ids=JSON.parse(fs.readFileSync(path.join(fixture,'cash-fixture.json'),'utf8')),route='/admin/users/'+ids.operator_id,form=`form[action="${route}"]`,checks={};
 const switchTo=async cookies=>{await cdp('Network.clearBrowserCookies');await cdp('Network.setCookies',{cookies});};
 const post=async(url,data)=>evaluate(`(async()=>{const token=(await(await fetch('/sessiya-tokeni')).json()).csrf;return (await fetch(${JSON.stringify(url)},{method:'POST',body:new URLSearchParams({_token:token,...${JSON.stringify(data)}})})).status})()`);
 await login('operator');await nav('/admin/products');const old=(await cdp('Network.getAllCookies')).cookies;
 await login('superadmin');await nav('/admin/users');const admin=(await cdp('Network.getAllCookies')).cookies;
 try{
  await submit(form,{role:'warehouse',status:'active',reason:'Sinov: eski sessiyadan mahsulot huquqini olish'});
  await switchTo(old);checks.old_role_session=await post('/admin/products/250',{active:'0'});assert.equal(checks.old_role_session,403);
  await login('operator');await nav('/admin?view=warehouse');checks.new_role_product=await post('/admin/products/250',{active:'0'});assert.equal(checks.new_role_product,403);assert(await evaluate("document.body.innerText.includes('Omborchi')"));
  const changed=(await cdp('Network.getAllCookies')).cookies;
  await switchTo(admin);await nav('/admin/users');await submit(form,{role:'warehouse',status:'blocked',reason:'Sinov: hisob holatini vaqtincha bloklash'});
  await switchTo(changed);checks.blocked_old_session=await post('/admin/variants/123/stock',{kind:'receipt',quantity:'1',reason:'Denied',key:crypto.randomUUID()});assert.equal(checks.blocked_old_session,403);
  await cdp('Network.clearBrowserCookies');await nav('/kirish');await submit('form[action="/kirish"]',credentials('operator'));assert(await evaluate("location.pathname==='/kirish'"));checks.blocked_new_login='rejected';
 }finally{
  await switchTo(admin);await nav('/admin/users');await submit(form,{role:'operator',status:'active',reason:'Sinovdan keyin mavjud rol va holatni tiklash'});
 }
 await switchTo(old);checks.restored_old_session=await post('/admin/products/250',{active:'0'});assert.equal(checks.restored_old_session,403);
 await login('operator');await widths('session-restored-operator','/admin/products?edit=250',true);checks.restored_new_login='allowed';
 await switchTo(admin);await nav('/admin/users');assert.equal(ids.active_superadmins,1,'This test requires the existing last superadmin');
 const self=`form[action="/admin/users/${ids.superadmin_id}"]`;mark('last superadmin actual form');await fill(self,{role:'superadmin',status:'blocked',reason:'Sinov: oxirgi faol superadmin himoyasi'});await click(self+' button');
 await until(()=>evaluate("document.body.innerText.includes('Oxirgi faol superadmin')"));checks.last_superadmin_form='rejected';
 await nav('/admin/users');checks.last_superadmin_demotion=await post('/admin/users/'+ids.superadmin_id,{role:'operator',status:'active',reason:'Sinov: oxirgi superadmin rolini olish'});assert.equal(checks.last_superadmin_demotion,409);
 await widths('session-audit','/admin/audit?q=user.access',true);assert(await evaluate("document.body.innerText.includes('warehouse')&&document.body.innerText.includes('blocked')"));
 return {passed:true,checks,existing_operator_id:ids.operator_id,restored:true};
}
