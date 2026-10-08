import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
export async function run({login,nav,submit,evaluate,fixture,widths}){
 const runs=fs.readdirSync(fixture).filter(n=>n.startsWith('browser-')).sort().reverse();
 const flow=runs.map(n=>{try{return JSON.parse(fs.readFileSync(path.join(fixture,n,'result.json'),'utf8'));}catch{return {};}}).find(r=>r.passed&&r.order_id&&r.product_id);
 assert(flow,'Completed browser order required');
 const expected=JSON.parse(execFileSync('python',['-B','-c',
  "import sqlite3,json,sys; import admin_reports; db=sqlite3.connect('file:'+sys.argv[1]+'?mode=ro',uri=True); db.row_factory=sqlite3.Row; _,_,a,b=admin_reports.period({'from':'2026-01-01','to':'2026-12-31'}); print(json.dumps(admin_reports.order_summary(db,a,b,product_id=int(sys.argv[2]))))",path.join(fixture,'haomarket.db'),String(flow.product_id)],{cwd:path.join(import.meta.dirname,'..'),encoding:'utf8',windowsHide:true}));
 await login('superadmin');await nav('/admin/reports');await submit('form.admin-filters',{from:'2026-01-01',to:'2026-12-31',product_id:String(flow.product_id)});
 const text=await evaluate("document.querySelector('[data-order-summary]').innerText");
 const money=n=>(n/100).toLocaleString('en-US');
 for(const [label,key] of [['Tasdiqlangan to‘lovlar:','paid'],['to‘lanmagan:','pending'],['amalda qaytarilgan pul:','refunds'],['sof tushumi:','net']])assert(text.includes(label+' '+money(expected[key])+' so‘m'),key+' database/UI mismatch');
 const counts=await evaluate("Object.fromEntries([...document.querySelectorAll('[data-order-summary] dt')].map(e=>[e.textContent,e.nextElementSibling.textContent]))");
 assert.equal(Number(counts['Yetkazildi']),expected.states.delivered||0);assert.equal(Number(counts['Bekor qilingan']),expected.states.cancelled||0);assert.equal(Number(counts['Tovari qaytarilgan buyurtmalar']),expected.returned);
 await widths('stage4-reconciled','/admin/reports?from=2026-01-01&to=2026-12-31&product_id='+flow.product_id,true,'[data-order-summary]');
 const wid=JSON.parse(fs.readFileSync(path.join(fixture,'final-fixture.json'),'utf8')).warehouse_id;
 await submit('form.admin-filters',{staff_id:String(wid)});assert(await evaluate("document.querySelector('[data-order-summary]').textContent.includes('42,000')"));
 await widths('stage4-filters',await evaluate('location.pathname+location.search'),true);
 return {passed:true,product_id:flow.product_id,order_id:flow.order_id,cancelled_order_id:flow.cancelled_order_id,summary:expected,database_ui_equal:true};
}
