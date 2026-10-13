// Native headless Edge/CDP. Reuses existing ignored fixture accounts, no packages.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {spawn,execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
const root=path.resolve(import.meta.dirname,'..');
const fixture=path.resolve(process.argv[2]||'');
assert(fixture.startsWith(path.join(root,'.audit')+path.sep));
const meta=JSON.parse(fs.readFileSync(path.join(fixture,'run.json'),'utf8'));
let base=process.argv.includes("--lan")?"http://192.168.19.100:63473":meta.base;let gateway,gatewayOnline=true;let legacyWorker=process.argv.includes('--pwa');
const oldWorker=legacyWorker?execFileSync('git',['show','39efcf3^:sw.js'],{cwd:root,encoding:'utf8'}):'';
if(process.argv.includes('--smoke')||process.argv.includes('--pwa')){
  // A loopback proxy lets us disconnect service-worker fetches too. CDP page-only
  // offline emulation does not reliably affect Chromium's separate worker target.
  gateway=http.createServer((req,res)=>{
    if(!gatewayOnline){req.socket.destroy();return;}
    if(legacyWorker&&req.url==='/sw.js'){res.writeHead(200,{'Content-Type':'application/javascript','Cache-Control':'no-store'});res.end(oldWorker);return;}
    const upstream=http.request(new URL(req.url,meta.base),{method:req.method,headers:req.headers},reply=>{res.writeHead(reply.statusCode,reply.headers);reply.pipe(res);});
    upstream.on('error',()=>res.destroy());req.pipe(upstream);
  });
  await new Promise(r=>gateway.listen(0,'127.0.0.1',r));base='http://127.0.0.1:'+gateway.address().port;
}
const output=path.join(fixture,'browser-'+Date.now());fs.mkdirSync(output);
const provenance=path.join(output,'created-records-before.json');
execFileSync('python',['-B',path.join(root,'tools/browser_provenance.py'),fixture,provenance,'begin']);
const reuseAt=process.argv.indexOf('--reuse-profile');
const profile=reuseAt<0?path.join(output,'profile'):path.resolve(process.argv[reuseAt+1]);
assert(profile.startsWith(fixture+path.sep));
if(fs.existsSync(path.join(profile,'DevToolsActivePort')))fs.unlinkSync(path.join(profile,'DevToolsActivePort'));
const browser=spawn('C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',[
  '--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
  '--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'
],{windowsHide:true,stdio:'ignore'});
let ws,stage='launch',sequence=0;const pending=new Map(),results=[];
const listeners=[],browserErrors=[];
listeners.push(event=>{if(event.method==='Runtime.exceptionThrown')browserErrors.push({type:'javascript'});if(event.method==='Network.responseReceived'&&event.params.response.status>=500)browserErrors.push({type:'http',status:event.params.response.status});});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn){for(let i=0;i<100;i++){if(await fn())return;await sleep(100);}throw Error('Condition timeout: '+stage);}
function cdp(method,params={}){return new Promise((resolve,reject)=>{const id=++sequence;const timer=setTimeout(()=>{if(pending.delete(id))reject(Error('CDP timeout '+method));},15000);pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params}));});}
async function evaluate(expression){const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error('DOM evaluation failed at '+stage);return r.result.value;}
async function nav(route){await evaluate("document.documentElement.dataset.auditNavigation='old'");await cdp('Page.navigate',{url:base+route});await until(()=>evaluate(`location.href.startsWith(${JSON.stringify(base+route.split('?')[0])}) && document.readyState==='complete' && !document.documentElement.dataset.auditNavigation`));await sleep(150);}
async function click(selector){
 await evaluate(`(()=>{const el=document.querySelector(${JSON.stringify(selector)});if(!el)throw Error();for(let p=el.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;el.scrollIntoView({block:'center',behavior:'instant'});})()`);
 await sleep(180);
 const box=await evaluate(`(()=>{const r=document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()`);
 await cdp('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',clickCount:1,...box});await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',clickCount:1,...box});
}
async function fill(form,fields){await evaluate(`(()=>{const f=document.querySelector(${JSON.stringify(form)});if(!f)throw Error();for(const [key,value] of Object.entries(${JSON.stringify(fields)})){const el=f.elements.namedItem(key);if(!el)throw Error();if(el.type==='checkbox')el.checked=!!value;else el.value=value;el.dispatchEvent(new Event('change',{bubbles:true}));}})()`);}
async function submit(form,fields={}){await fill(form,fields);assert(await evaluate(`document.querySelector(${JSON.stringify(form)}).checkValidity()`),'Invalid form at '+stage);await evaluate("document.documentElement.dataset.auditNavigation='old'");await click(form+' button[type="submit"],'+form+' button:not([type])');await sleep(350);await until(()=>evaluate("document.readyState==='complete' && !document.documentElement.dataset.auditNavigation"));assert(!await evaluate("document.title==='Error response'"),'HTTP form failed at '+stage);}
function credentials(role){const file=process.argv.includes('--migration')?'restored-LOGIN.txt':role==='customer'?'LOGIN.txt':'ADMIN_LOGIN.txt';const text=fs.readFileSync(path.join(fixture,file),'utf8').replaceAll('\r','');const part=role==='customer'?text:text.split('Role: '+role+'\n')[1];assert(part,'Existing role missing');return {email:part.match(/Email: (.+)/)[1].trim(),password:part.match(/Password: (.+)/)[1].trim()};}
const loginTimes=[];
async function login(role){stage='login '+role;if(loginTimes.length>=10)await sleep(Math.max(0,61000-(Date.now()-loginTimes.at(-10))));loginTimes.push(Date.now());await cdp('Network.clearBrowserCookies');await nav('/kirish');await submit('form[action="/kirish"]',credentials(role));assert(!await evaluate("location.pathname==='/kirish'"),'Login failed');}
async function widths(label,route,screenshot=false,focus=null){stage='layout '+label;await nav(route);for(const width of [320,360,390,768,1280]){await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});await sleep(120);const r=await evaluate(`({viewport:innerWidth,scroll:document.documentElement.scrollWidth,cartImages:[...document.querySelectorAll('.cart-item img')].map(i=>({width:i.getBoundingClientRect().width,height:i.getBoundingClientRect().height,loaded:i.complete&&i.naturalWidth>0})),forms:[...document.querySelectorAll('.admin-actions button')].filter(e=>e.getClientRects().length).map(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.width>=44})})`);results.push({label,width,...r});assert(r.scroll<=width+1,'Horizontal overflow '+label+' '+width);assert(r.forms.every(Boolean),'Action control clipped '+label);assert(r.cartImages.every(i=>i.loaded&&i.width<=(width>=640?96:80)+1&&i.height<=(width>=640?96:80)+1),'Cart photo size '+width);if(screenshot&&(width===360||width===390||width===1280)){if(focus)await evaluate(`(()=>{const el=document.querySelector(${JSON.stringify(focus)});if(el.matches('details'))el.open=true;el.scrollIntoView({block:'start',behavior:'instant'});})()`);else await evaluate("scrollTo({top:0,behavior:'instant'})");await sleep(150);const snap=await cdp('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});fs.writeFileSync(path.join(output,label+'-'+width+'.png'),Buffer.from(snap.data,'base64'));}}}
try{
  const portFile=path.join(profile,'DevToolsActivePort');await until(()=>fs.existsSync(portFile));
  const port=fs.readFileSync(portFile,'utf8').split('\n')[0];
  const tabs=await (await fetch('http://127.0.0.1:'+port+'/json')).json();
  ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);
  ws.onmessage=e=>{const r=JSON.parse(typeof e.data==='string'?e.data:e.data.toString());if(!r.id){for(const fn of listeners)fn(r);return;}const p=pending.get(r.id);if(!p)return;pending.delete(r.id);clearTimeout(p.timer);r.error?p.reject(Error('CDP '+(r.error.message||'operation failed'))):p.resolve(r.result);};
  await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});await cdp('Page.enable');await cdp('Network.enable');await cdp('Runtime.enable');
  await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:1,mobile:false});
  if(process.argv.includes('--mobile-next')){
    const result=await (await import('./browser_mobile_next.mjs')).run({nav,login,submit,fill,click,evaluate,cdp,until,fixture,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--demo-carousel')){
    const result=await (await import('./browser_demo_carousel.mjs')).run({nav,evaluate,cdp,until,output,debugPort:port});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--banner-review')){
    const result=await (await import('./browser_banner_review.mjs')).run({nav,evaluate,cdp,until,sleep,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--hero-audit')){
    const result=await (await import('./browser_hero_audit.mjs')).run({nav,evaluate,cdp,until,sleep,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--https-photos')){
    const result=await (await import('./browser_https_photos.mjs')).run({nav,click,fill,evaluate,cdp,until,sleep,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--https-purchase')){
    const result=await (await import('./browser_https_purchase.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--durable')){
    const result=await (await import('./browser_durable.mjs')).run({login,nav,fill,click,evaluate,cdp,until,fixture,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--assortment-cards')){
    const result=await (await import('./browser_assortment_cards.mjs')).run({nav,click,fill,evaluate,cdp,until,sleep,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--catalog-acceptance')){
    const result=await (await import('./browser_catalog_acceptance.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--header-label')){
    const result=await (await import('./browser_header_label.mjs')).run({nav,evaluate,cdp,until,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--hero-cover')){
    const result=await (await import('./browser_hero_cover.mjs')).run({nav,evaluate,cdp,until,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--responsive-shapes')){
    const result=await (await import('./browser_responsive_shapes.mjs')).run({nav,click,evaluate,cdp,until,output});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--responsive-upload')){
    const result=await (await import('./browser_responsive_upload.mjs')).run({nav,login,submit,evaluate,cdp,fixture,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--responsive')){
    const result=await (await import('./browser_responsive.mjs')).run({nav,click,fill,evaluate,cdp,sleep,until,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--lan-three-fixes')){
    const result=await (await import('./browser_lan_three_fixes.mjs')).run({nav,click,fill,evaluate,cdp,sleep,until,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--hero-engine')){
    const result=await (await import('./browser_hero_engine.mjs')).run({nav,evaluate,cdp,sleep,fixture,until,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--customer-cleanup')){
    const result=await (await import('./browser_customer_cleanup.mjs')).run({nav,login,click,fill,submit,evaluate,cdp,until,sleep,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--cash-review')){
    const result=await (await import('./browser_cash_review.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,output,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--sessions')){
    const result=await (await import('./browser_sessions.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,credentials,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({...result,layout:results},null,2));
  }else if(process.argv.includes('--cash')){
    const result=await (await import('./browser_cash.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,credentials,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({...result,layout:results},null,2));
  }else if(process.argv.includes('--inspect-product')){
    await login('operator');await nav('/admin/products?edit='+process.argv[process.argv.indexOf('--inspect-product')+1]);
    await cdp('Emulation.setDeviceMetricsOverride',{width:320,height:900,deviceScaleFactor:1,mobile:false});
    const overflow=await evaluate("[...document.querySelectorAll('main *')].filter(e=>e.getBoundingClientRect().right>innerWidth).map(e=>({tag:e.tagName,cls:e.className,name:e.name,text:e.tagName==='BUTTON'?e.innerText:'',width:e.getBoundingClientRect().width,right:e.getBoundingClientRect().right}))");
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({overflow},null,2));
  }else if(process.argv.includes('--stage-reports')){
    const result=await (await import('./browser_stage_reports.mjs')).run({login,nav,submit,evaluate,fixture,widths});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--stage-review')){
    const result=await (await import('./browser_stage_review.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--stage-catalog')){
    const result=await (await import('./browser_stage_catalog.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--photo-sources')){
    const result=await (await import('./browser_photo_sources.mjs')).run({nav,click,fill,evaluate,cdp,sleep,until,output,listeners,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--banner-composition')){
    const result=await (await import('./browser_banner_composition.mjs')).run({nav,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--photo-extra')){
    const result=await (await import('./browser_photo_extra.mjs')).run({nav,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--photo-refresh')){
    const result=await (await import('./browser_photo_refresh.mjs')).run({nav,login,submit,fill,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--photo-contact')){
    const {pathToFileURL}=await import('node:url');const dir=path.join(root,'.audit/photo-research');
    fs.writeFileSync(path.join(dir,'contact.html'),'<style>body{display:grid;grid-template-columns:1fr 1fr;font:20px Arial}img{width:550px;height:500px;object-fit:contain}</style>'+[0,1,2,3].map(n=>`<figure><img src="pair-${n}.jpg"><figcaption>pair-${n}</figcaption></figure>`).join(''));
    await cdp('Emulation.setDeviceMetricsOverride',{width:1280,height:1200,deviceScaleFactor:1,mobile:false});await cdp('Page.navigate',{url:pathToFileURL(path.join(dir,'contact.html')).href});await sleep(3000);fs.writeFileSync(path.join(dir,'contact.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));
  }else if(process.argv.includes('--seven-categories')){
    const result=await (await import('./browser_seven.mjs')).run({nav,login,submit,fill,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--banner-auto')){
    const result=await (await import('./browser_banner_auto.mjs')).run({nav,login,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--banner-selected')||process.argv.includes('--banner-empty')){
    const result=await (await import('./browser_banner_selected.mjs')).run({login,nav,submit,click,evaluate,cdp,sleep,until,output,listeners,widths,mark:s=>{stage=s;},empty:process.argv.includes('--banner-empty')});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--hero-missing')){
    await widths('catalog-pending','/katalog?q=butsa',true);
    assert(await evaluate("document.querySelector('.catalog-photo-pending').getBoundingClientRect().height===126 && !document.querySelector('.catalog-photo img')"));
    const route=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");
    await widths('product-pending',route,true);assert(await evaluate("!!document.querySelector('.image-pending')&&!document.querySelector('[data-gallery]')"));
    await nav('/');await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:950,deviceScaleFactor:1,mobile:false});
    await click('[data-hero-pause]');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});const quiet=await evaluate("document.querySelector('[data-product-hero]').dataset.index");await sleep(5300);assert.equal(await evaluate("document.querySelector('[data-product-hero]').dataset.index"),quiet);
    await click('[data-hero-pause]');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await sleep(5500);assert.notEqual(await evaluate("document.querySelector('[data-product-hero]').dataset.index"),quiet);
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,placeholder:true,explicit_pause_resume:true,product_url:route,layout:results},null,2));
  }else if(process.argv.includes('--hero-product')){
    const result=await (await import('./browser_hero_product.mjs')).run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({...result,layout:results},null,2));
  }else if(process.argv.includes('--hero-layout')||process.argv.includes('--hero-live')||process.argv.includes('--hero-interactions')){
    const result=await (await import('./browser_hero.mjs')).run({nav,click,evaluate,cdp,sleep,until,output,listeners,live:!process.argv.includes('--hero-layout'),quick:process.argv.includes('--hero-interactions'),mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--carousel-diagnose')||process.argv.includes('--carousel-accept')){
    const result=await (await import('./browser_carousel.mjs')).run({nav,click,evaluate,cdp,sleep,until,output,listeners,diagnose:process.argv.includes('--carousel-diagnose'),mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--cart-diagnose')||process.argv.includes('--cart-accept')){
    const result=await (await import('./browser_cart.mjs')).run({nav,login,click,fill,evaluate,cdp,sleep,until,widths,diagnose:process.argv.includes('--cart-diagnose')});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--customer-restored')){
    const result=await (await import('./browser_customer.mjs')).run({nav,login,widths,click,fill,evaluate,cdp,sleep,until,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'customer-restored',...result,layout:results},null,2));
  }else if(process.argv.includes('--home-restored')){
    await widths('home-restored','/',true);
    assert(await evaluate("document.querySelector('h1').innerText.includes('Uslubingiz.') && !document.body.innerText.includes('Bepul yetkazib berish') && !document.body.innerText.includes('14 kun qaytarish') && !document.body.innerText.includes('Click orqali')"));
    assert(await evaluate("!document.querySelector('link[href*=marketplace]') && document.querySelector('main img').naturalWidth>0"));
    await click('[data-category-carousel-next]');await sleep(500);
    assert(await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft>0"));
    await evaluate("document.querySelector('[data-category-carousel-track]').scrollTo({left:12,behavior:'instant'})");await sleep(250);
    await click('[data-category-carousel-previous]');await sleep(650);
    assert(await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft>500"),'Previous wraps from first card');
    await widths('home-products','/',true,'#tanlangan');
    await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:1,mobile:false});await nav('/');
    stage='home mobile menu';await click('[data-menu-toggle]');assert(await evaluate("document.querySelector('[data-menu-toggle]').getAttribute('aria-expanded')==='true'"));
    await submit('[data-mobile-menu] form',{q:'butsa'});assert(await evaluate("location.pathname==='/katalog' && new URL(location.href).searchParams.get('q')==='butsa'"));
    stage='home category link';await nav('/');await click('[data-category-carousel-track] a');await until(()=>evaluate("location.pathname==='/katalog'"));
    assert(await evaluate("new URL(location.href).searchParams.get('category')==='Erkaklar kiyimi'"));
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'home-restored',layout:results,carousel:true,mobile_menu:true,search:true,category_link:true},null,2));
  }else if(process.argv.includes('--product-layout')){
    await widths('product','/mahsulot/mahsulot-902eb6a7f676133c-233',true);
    assert(await evaluate("parseFloat(getComputedStyle(document.querySelector('main h1')).fontSize)<=40"));
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'product-layout',layout:results},null,2));
  }else if(process.argv.includes('--presentation')){
    const routes=[];
    async function show(label,route,focus=null){await widths(label,route,true,focus);routes.push({label,route});}
    await login('customer');await show('home','/');await show('catalog','/katalog');
    const product=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");
    await show('product',product);await click('[data-next]');await click('[data-zoom]');assert(await evaluate("document.querySelector('dialog').open"));await click('[data-close]');
    const vid=await evaluate("[...document.querySelector('[data-cart-add-form] [name=variant_id]').options].find(o=>o.value&&!o.disabled).value");
    await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("Number(document.querySelector('[data-cart-count]').textContent)>0"));
    await show('cart','/savat');
    await login('product_admin');await show('admin','/admin/categories');
    assert(await evaluate("document.querySelector('.admin-header').innerText.includes('Admin · Kategoriyalar')"));
    await login('operator');await show('operator','/admin/products?edit=233');
    await login('warehouse');await show('warehouse','/admin?view=warehouse&status=delivered');
    assert(await evaluate("document.querySelector('.admin-header').innerText.includes('Omborchi')"));
    await login('superadmin');await show('superadmin','/admin/audit');
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'presentation',routes,layout:results,physical_phone:false},null,2));
  }else if(process.argv.includes('--usability')){
    await login('customer');
    const menus=[];
    for(const width of [390,1280]){
      await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
      for(const route of ['/katalog','/sevimlilar','/profil','/savat']){
        await nav('/');await click('header nav a[href="'+route+'"]');
        await until(()=>evaluate(`location.pathname===${JSON.stringify(route)} && document.readyState==='complete'`));
        menus.push({width,route,passed:true});
      }
    }
    await login('operator');await widths('import','/admin/import',true);
    await login('superadmin');
    for(const [label,route] of [['business-settings','/admin/settings'],['delivery-settings','/admin/delivery'],['audit','/admin/audit'],['rights','/admin/users']])await widths(label,route,true);
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'usability',menus,layout:results},null,2));
  }else if(process.argv.includes('--final-reports')){
    await login('superadmin');await widths('reports','/admin/reports',true);
    assert(await evaluate("document.body.innerText.includes('bekor qilingan:')"));
    await login('warehouse');await widths('warehouse-reports','/admin/reports',true);
    assert(!await evaluate("document.body.innerText.includes('Bekor buyurtmalar:')"));
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'final-reports',results},null,2));
  }else if(process.argv.includes('--final-layout')){
    await widths('home','/',true);await widths('catalog','/katalog?q=FINAL',true);
    const product=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");await widths('product',product,true);
    await login('product_admin');await widths('category-admin','/admin/categories',true);
    await login('operator');await widths('operator-editor','/admin/products?edit=230',true);await widths('operator-orders','/admin?view=operator',true);
    await login('warehouse');await widths('warehouse','/admin?view=warehouse',true);
    await login('superadmin');for(const [label,route] of [['superadmin-audit','/admin/audit'],['superadmin-rights','/admin/users'],['reports','/admin/reports']])await widths(label,route,true);
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'final-layout',results},null,2));
  }else if(process.argv.includes('--references')){
    const references=[];
    for(const [label,url] of [['texnool','https://texnool.uz/'],['uzum','https://uzum.uz/uz'],['uzum-manual','https://seller.uzum.uz/manual/uz/5.product-creation/']]){
      stage='reference '+label;await cdp('Page.navigate',{url});await sleep(8000);
      references.push({label,url,...await evaluate('({title:document.title,text:document.body.innerText.slice(0,6500)})')});
      for(const width of [390,1280]){await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});const shot=await cdp('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(output,label+'-'+width+'.png'),Buffer.from(shot.data,'base64'));}
    }
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({mode:'references',references},null,2));
  }else if(process.argv.includes('--final')||process.argv.includes('--fulfillment')){
    const module=await import(process.argv.includes('--fulfillment')?'./browser_fulfillment.mjs':'./browser_final.mjs');const result=await module.run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,credentials,listeners,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'final',...result,layout:results},null,2));
    console.log(JSON.stringify({passed:true,mode:'final',output}));
  }else if(process.argv.includes('--wizard-layout')){
    await login('product_admin');await widths('categories-simple','/admin/categories',true);
    await login('operator');await nav('/admin/products?q=Wizard');
    const edit=await evaluate("[...document.querySelectorAll('a[href]')].map(e=>e.getAttribute('href')).find(h=>/^\\/admin\\/products\\?edit=\\d+$/.test(h))");
    assert(edit,'Wizard fixture product missing');
    for(let step=1;step<=5;step++)await widths('wizard-step-'+step,edit+'&step='+step,true);
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'wizard-layout',layout_checks:results.length,results},null,2));
  }else if(process.argv.includes('--wizard')){
    const module=await import('./browser_wizard.mjs');const result=await module.run({login,nav,submit,fill,click,evaluate,cdp,until,fixture,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({mode:'wizard',...result},null,2));
    console.log(JSON.stringify({passed:true,mode:'wizard',output}));
  }else if(process.argv.includes('--attributes')){
    const module=await import('./browser_attributes.mjs');
    const result=await module.run({login,nav,submit,fill,click,evaluate,until,mark:s=>{stage=s;},baseline:process.argv.includes('--baseline')});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'attributes',...result},null,2));
    console.log(JSON.stringify({passed:true,mode:'attributes',output}));
  }else if(process.argv.includes('--migration')){
    for(const role of ['operator','warehouse']){
      await login(role);
      for(const [label,route] of [['catalog','/katalog'],['orders','/admin?view=operator'],['warehouse','/admin?view=warehouse'],['reports','/admin/reports']]){
        await widths(role+'-'+label,route);assert(!await evaluate("document.title==='Xatolik'"),'Read-only migration page failed');
      }
    }
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'migration-read-only',temporary_copy_passwords:true,layout_checks:results.length,results},null,2));
    console.log(JSON.stringify({passed:true,mode:'migration-read-only',output}));
  }else if(process.argv.includes('--delivery')){
    const module=await import('./browser_delivery.mjs');const result=await module.run({login,nav,submit,fill,click,evaluate,until,sleep,mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'delivery',...result},null,2));
    console.log(JSON.stringify({passed:true,mode:'delivery',output}));
  }else if(process.argv.includes('--actions')||process.argv.includes('--remaining')||process.argv.includes('--product')){
    const module=await import('./browser_actions.mjs');const run=process.argv.includes('--remaining')?module.remaining:module.run;
    const result=await run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,credentials,fixture,productOnly:process.argv.includes('--product'),mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:process.argv.includes('--product')?'product':process.argv.includes('--remaining')?'remaining':'actions',...result},null,2));
    console.log(JSON.stringify({passed:true,mode:'actions',count:result.actions.length,output}));
  }else if(process.argv.includes('--pwa')){
    const result=await (await import('./browser_pwa_acceptance.mjs')).run({nav,login,submit,fill,click,evaluate,cdp,until,sleep,fixture,output,base,setLegacy:v=>{legacyWorker=v;},setOnline:v=>{gatewayOnline=v;},mark:s=>{stage=s;}});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify(result,null,2));
  }else if(process.argv.includes('--smoke')){
    await login('superadmin');await widths('audit-export','/admin/audit?q=browser-no-match');await widths('settings-final','/admin/settings');
    stage='real browser offline';await nav('/katalog');await evaluate('navigator.serviceWorker.ready.then(()=>true)');await nav('/katalog');
    stage='service worker control';await until(()=>evaluate('!!navigator.serviceWorker.controller'));
    await cdp('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
    gatewayOnline=false;stage='offline navigation';await cdp('Page.navigate',{url:base+'/profil'});await until(()=>evaluate("document.title==='HAO Market - Offline'"));
    assert(await evaluate("document.querySelector('h1').textContent==='Internet aloqasi yoq'"));
    const paths=await evaluate("caches.keys().then(async keys=>(await Promise.all(keys.filter(k=>k.startsWith('hao-public-')).map(async k=>(await (await caches.open(k)).keys()).map(r=>new URL(r.url).pathname)))).flat())");
    assert(paths.every(p=>p==='/offline.html'||p.startsWith('/assets/')),'Private cache entry');
    gatewayOnline=true;await cdp('Network.emulateNetworkConditions',{offline:false,latency:0,downloadThroughput:-1,uploadThroughput:-1});
    fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,mode:'smoke',offline_private_navigation:true,private_cache_entries:0,results},null,2));
    console.log(JSON.stringify({passed:true,mode:'smoke',output,layout_checks:results.length,offline_private_navigation:true}));
  }else{
  const deliveryBrowser=await import('./browser_delivery.mjs');
  const shipping=await deliveryBrowser.configure({login,nav,submit,evaluate});
  await login('product_admin');
  stage='category creation';const categoryName='Acceptance category '+Date.now();
  await nav('/admin/categories');await submit('form[action="/admin/categories"]',{name:categoryName,reason:'Role acceptance'});
  stage='category lookup';const categoryId=await evaluate(`document.querySelector('input[name="name"][value="${categoryName}"]').closest('form').querySelector('input[name="id"]').value`);
  await submit(`form[action="/admin/categories/${categoryId}/attributes"]`,{key:'material',label:'Material',kind:'text',scope:'product',required:true,reason:'Role acceptance'});
  await nav('/admin/categories');await submit(`form[action="/admin/categories/${categoryId}/attributes"]:not(:has(input[name="id"]))`,{key:'size',label:'Size',kind:'text',scope:'variant',required:true,reason:'Role acceptance'});
  await login('operator');
  const operatorCookies=(await cdp('Network.getAllCookies')).cookies;
  const operatorCsrf=await evaluate("fetch('/sessiya-tokeni').then(r=>r.json()).then(r=>r.csrf)");
  await widths('products','/admin/products?q=UITEST',true);
  stage='create product';await nav('/admin/products?edit=new');
  await evaluate(`(()=>{const s=document.querySelector('select[name="form_category"]');s.value=${JSON.stringify(categoryId)};s.dispatchEvent(new Event('change',{bubbles:true}));})()`);
  await until(()=>evaluate("!!document.querySelector('input[name=\"attr:material\"]')"));
  const label='UITEST Browser '+Date.now();
  await submit('form[action="/admin/products"]',{name:label,'attr:material':'Synthetic paper',brand:'Browser Test',unit:'dona',source:'Synthetic supplier',description:'Synthetic browser acceptance item',price:'22500',active:'1',reason:'Browser acceptance'});
  await nav('/admin/products?q='+encodeURIComponent(label));

  // Locate only the matching product's edit link; the new-product link has a different query.
  const editPath=await evaluate("[...document.querySelectorAll('a[href]')].map(e=>e.getAttribute('href')).find(h=>/^\\/admin\\/products\\?edit=\\d+$/.test(h))");
  assert(editPath,'Created product missing');const pid=Number(editPath.match(/\d+$/)[0]);await nav(editPath);
  stage='variant';const forms=await evaluate(`([...document.querySelectorAll('form[action="/admin/products/${pid}/variants"]')].map(f=>f.elements.namedItem('id').value))`);const vid=Number(forms.find(Boolean));
  await evaluate(`document.querySelector('form[action="/admin/products/${pid}/variants"] input[name="id"][value="${vid}"]').closest('details').open=true`);
  const vf=`details:has(input[name="id"][value="${vid}"]) form`;
  await submit(vf,{sku:'BROWSER-'+pid,label:'Universal pack','attr:size':'Test size',price:'22500',active:'1',reason:'Browser variant'});
  stage='photo preview';await nav(editPath);
  const doc=await cdp('DOM.getDocument');const input=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'input[type="file"]'});
  await cdp('DOM.setFileInputFiles',{nodeId:input.nodeId,files:[path.join(root,'assets','products','demo','hao-0001.webp')]});
  await submit(`form[action="/admin/products/${pid}/images"]`,{reason:'Demo upload preview only - unconfirmed'});
  await widths('product-edit',editPath,true);
  await login('warehouse');stage='stock receipt';await nav('/admin?view=warehouse&q='+encodeURIComponent(label));
  await submit(`form[action="/admin/variants/${vid}/stock"]`,{quantity:'6',reason:'Browser receipt'});
  await widths('warehouse','/admin?view=warehouse&q='+encodeURIComponent(label),true);
  await login('customer');await widths('catalog','/katalog?q='+encodeURIComponent(label),true);
  const productPath=await evaluate(`document.querySelector('.catalog-card-link').getAttribute('href')`);
  stage='favorite';await submit(`form[action="/sevimlilar/${pid}"]`);await widths('favorites','/sevimlilar',true);
  await widths('product',productPath,true);stage='cart add';
  await fill('[data-cart-add-form]',{variant_id:String(vid),quantity:'2'});await click('[data-cart-add-submit]');
  await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='2'"));
  await widths('cart','/savat',true);await widths('checkout','/rasmiylashtirish',true);
  stage='checkout';await deliveryBrowser.confirm({submit,click,evaluate,until},shipping,'Browser acceptance');
  const orderPath=await evaluate('location.pathname');assert(orderPath.startsWith('/buyurtma/'),'Checkout did not create order');
  const number=orderPath.split('/').pop();await widths('customer-order',orderPath,true);
  await login('operator');stage='confirm order';await nav('/admin?view=operator&q='+number);
  const action=await evaluate("document.querySelector('.admin-actions').getAttribute('action')");
  await widths('operator','/admin?view=operator&q='+number,true);
  stage='operator handoff';await submit(`form[action="${action}"]`,{status:'warehouse',note:'Browser acceptance'});
  await login('customer');await nav('/profil');assert(await evaluate("document.body.innerText.includes('Yig‘ilyapti')"));
  await login('warehouse');await nav('/admin?view=warehouse&q='+number);assert(await evaluate(`document.body.innerText.includes('BROWSER-${pid}')`));
  await submit('form[action$="/claim"]');
  for(const [status,statusLabel] of [['packing','Qadoqlandi'],['shipped','Jo‘natildi'],['delivered','Yetkazildi']]){await login('warehouse');stage='warehouse '+status;await nav('/admin?view=warehouse&q='+number);await submit(`form[action="${action}"]`,{status,note:'Browser acceptance'});await login('customer');await nav('/profil');assert(await evaluate(`document.body.innerText.includes(${JSON.stringify(statusLabel)})`));}
  await login('operator');stage='cash collection';await nav(orderPath);await submit('form[action$="/cash"]',{reason:'Synthetic browser cash confirmation'});
  await widths('reports','/admin/reports?q='+encodeURIComponent(label),true);
  await login('warehouse');stage='return';await nav(orderPath);await submit('form[action$="/return"]',{quantity:'1',restock:'1',reason:'Synthetic browser return'});
  await login('operator');stage='cash refund';await nav(orderPath);await submit('form[action$="/refund"]',{reason:'Synthetic browser refund'});
  await login('customer');stage='customer delivered status';await nav(orderPath);assert(await evaluate("document.body.innerText.includes('Yetkazildi')"));
  stage='cancel second order';await nav(productPath);await fill('[data-cart-add-form]',{variant_id:String(vid),quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));await nav('/rasmiylashtirish');await deliveryBrowser.confirm({submit,click,evaluate,until},shipping,'Browser cancellation test');
  ws.addEventListener('message',e=>{const data=JSON.parse(e.data);if(data.method==='Page.javascriptDialogOpening')cdp('Page.handleJavaScriptDialog',{accept:true});});
  await submit('form[action$="/bekor-qilish"]');assert(await evaluate("document.body.innerText.includes('Bekor qilingan')"));
  await login('superadmin');await widths('settings','/admin/settings');await widths('delivery','/admin/delivery',true);await widths('categories','/admin/categories');await widths('import','/admin/import');await widths('audit','/admin/audit?q=browser-no-match');await widths('users','/admin/users?q=no-such-synthetic-account');
  stage='audit evidence';await nav('/admin/audit?q='+pid);assert(await evaluate("document.body.innerText.includes('product.create')"));
  await nav('/admin/audit?q='+action.match(/\d+/)[0]);assert(await evaluate("document.body.innerText.includes('warehouse.handoff')"));
  stage='revoke existing operator session';await nav('/admin/users');
  const accountForm=await evaluate(`[...document.querySelectorAll('form[action^="/admin/users/"]')].find(f=>f.elements.role.value==='operator'&&f.closest('section').querySelector('p').textContent.trim()===${JSON.stringify(credentials('operator').email)}).getAttribute('action')`);
  await submit(`form[action="${accountForm}"]`,{role:'operator',status:'blocked',reason:'Temporary isolated acceptance revocation'});
  const adminCookies=(await cdp('Network.getAllCookies')).cookies;
  try{await cdp('Network.clearBrowserCookies');await cdp('Network.setCookies',{cookies:operatorCookies});
    const denied=await evaluate(`fetch('/admin/products',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({_token:${JSON.stringify(operatorCsrf)},reason:'Revoked session'})}).then(r=>r.status)`);assert.equal(denied,403);
  }finally{await cdp('Network.clearBrowserCookies');await cdp('Network.setCookies',{cookies:adminCookies});await nav('/admin/users');await submit(`form[action="${accountForm}"]`,{role:'operator',status:'active',reason:'Restore existing account after acceptance'});}
  stage='complete';fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:true,engine:'Headless Microsoft Edge / CDP',results,product_id:pid,variant_id:vid,order_path:orderPath},null,2));
  console.log(JSON.stringify({passed:true,layout_checks:results.length,output,flow:'product variant receipt catalog cart checkout fulfill cash return refund report',product_id:pid}));
  }
}catch(e){fs.writeFileSync(path.join(output,'result.json'),JSON.stringify({passed:false,stage,message:e.message,diagnostic:ws?await evaluate("({path:location.pathname,title:document.title,controlled:!!navigator.serviceWorker?.controller,online:navigator.onLine})").catch(()=>null):null,results},null,2));console.error(JSON.stringify({passed:false,stage,message:e.message,output}));process.exitCode=1;}
finally{execFileSync('python',['-B',path.join(root,'tools/browser_provenance.py'),fixture,provenance,'finish']);fs.writeFileSync(path.join(output,'browser-errors.json'),JSON.stringify(browserErrors,null,2));if(ws){try{await cdp('Browser.close');}catch{}ws.close();}browser.kill();if(gateway){gateway.closeAllConnections();gateway.close();}}
