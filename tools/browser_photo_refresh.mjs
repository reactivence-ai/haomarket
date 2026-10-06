import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
export async function run(h){
 const {nav,login,submit,fill,click,evaluate,cdp,sleep,until,output,listeners,fixture,mark}=h;
 const root=path.resolve(import.meta.dirname,'..');
 const photos=JSON.parse(fs.readFileSync(path.join(root,'.audit/photo-research/selection.json'),'utf8'));
 const items=JSON.parse(fs.readFileSync(path.join(root,'.audit/action-browser-20261006-131744/seven-flow.json'),'utf8')).items;
 const file=path.join(fixture,'photo-flow.json'),state=fs.existsSync(file)?JSON.parse(fs.readFileSync(file,'utf8')):{uploads:[],checks:[],outputs:[]};
 state.passed=false;state.outputs.push(output);const save=()=>fs.writeFileSync(file,JSON.stringify(state,null,2));const step=s=>{mark(s);state.stage=s;save();};
 const snap=pid=>JSON.parse(execFileSync('python',['-B',path.join(import.meta.dirname,'seven_snapshot.py'),fixture,String(pid)],{encoding:'utf8',windowsHide:true}));
 const stable=p=>{const {images,audit,...rest}=p;return rest;};
 const manifestFile=path.join(fixture,'presentation.json');let manifest=JSON.parse(fs.readFileSync(manifestFile,'utf8'));manifest.licensed_photos_only=true;manifest.photo_sources||={};fs.writeFileSync(manifestFile,JSON.stringify(manifest,null,2));
 const shot=async label=>{fs.writeFileSync(path.join(output,label+'.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));};
 const size=async width=>{await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<500});await sleep(150);};
 if(photos.some(p=>p.photos.some((_,i)=>!state.uploads.includes(p.pid+'-'+i)))){
 await login('operator');
 for(const p of photos){for(const [i,photo] of p.photos.entries()){
  const key=p.pid+'-'+i;if(state.uploads.includes(key))continue;step('operator replaces licensed reference '+key);const before=snap(p.pid);state.before||={};state.before[p.pid]||=stable(before);save();
  await size(i?390:1280);await nav('/admin/products?edit='+p.pid);const im=before.images[i];const f=`form[action="/admin/products/${p.pid}/images/${im.id}"]`;
  const doc=await cdp('DOM.getDocument');const node=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector:f+' input[type=file]'});assert(node.nodeId);await cdp('DOM.setFileInputFiles',{nodeId:node.nodeId,files:[photo.local]});
  await submit(f,{confirmed:false,primary:i===0,position:String(i),evidence:'DEMO licensed photograph; '+photo.author+'; '+photo.license+'; '+photo.page+'; reference only, inventory unverified'});
  const after=snap(p.pid);assert.deepEqual(stable(after),state.before[p.pid]);const current=after.images.find(x=>x.id===im.id);assert.notEqual(current.path,im.path);assert.equal(current.confirmed,0);assert(current.evidence.startsWith('DEMO licensed photograph;'));
  manifest=JSON.parse(fs.readFileSync(manifestFile,'utf8'));manifest.photo_sources[current.path]={author:photo.author,page:photo.page,license:photo.license,license_url:photo.license_url};fs.writeFileSync(manifestFile,JSON.stringify(manifest,null,2));
  state.uploads.push(key);state.checks.push({upload:key,image_id:im.id,path:current.path,inventory_unchanged:true,confirmed:false});save();
 }
 await nav('/admin/products?edit='+p.pid);await evaluate("document.querySelector('#photos').scrollIntoView({block:'start',behavior:'instant'})");await shot('operator-'+p.pid);
 }}
 if(!state.orderChecked){await login('operator');for(const p of photos.filter(p=>p.photos.length>1)){step('primary photo ordering '+p.pid);const initial=snap(p.pid).images;for(const im of [initial[1],initial[0]]){await nav('/admin/products?edit='+p.pid);await submit(`form[action="/admin/products/${p.pid}/images/${im.id}"]`,{primary:true,confirmed:false,position:'0'});await nav(items.find(x=>x.pid===p.pid).route);assert.equal(await evaluate("document.querySelector('[data-slide] img').getAttribute('src')"),im.path);}assert.deepEqual(stable(snap(p.pid)),state.before[p.pid]);}state.orderChecked=true;save();}
 await login('customer');
 async function swipe(selector){await evaluate(`document.querySelector(${JSON.stringify(selector)}).scrollIntoView({block:'center',behavior:'instant'})`);const b=await evaluate(`(()=>{const r=document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect();return{x:r.x+r.width*.75,y:Math.max(100,r.y+r.height*.5)}})()`);await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[b]});await cdp('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:b.x-100,y:b.y}]});await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(200);}
 for(const p of items){step('gallery and cart product '+p.pid);const source=photos.find(x=>x.pid===p.pid);for(const width of [1280,360,390]){
  await size(width);await nav(p.route);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'overflow '+p.pid+' '+width);
  const count=await evaluate("document.querySelectorAll('[data-slide]').length");assert.equal(count,source?.photos.length||0);
  if(count){await until(()=>evaluate("document.querySelector('[data-slide]:not([hidden]) img').naturalWidth>0"));assert(await evaluate("!!document.querySelector('.photo-credits')"));
   if(count>1){await click('[data-thumb]:nth-child(2)');assert.equal(await evaluate("document.querySelector('[data-gallery]').dataset.galleryIndex"),'1');}
   await click('[data-slide]:not([hidden]) [data-gallery-open]');assert(await evaluate('document.querySelector("dialog").open'));await shot('lightbox-'+p.pid+'-'+width);
   if(width<500&&count>1){await swipe('dialog img');assert.equal(await evaluate("document.querySelector('[data-gallery]').dataset.galleryIndex"),'0');await click('[data-dialog-next]');assert.equal(await evaluate("document.querySelector('[data-gallery]').dataset.galleryIndex"),'1');}
   await click('[data-close]');assert(!await evaluate('document.querySelector("dialog").open'));
   await sleep(550);await click('[data-slide]:not([hidden]) [data-gallery-open]');await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});await sleep(150);assert(!await evaluate('document.querySelector("dialog").open'));
   if(width<500&&count>1){await swipe('[data-slide]:not([hidden])');assert.equal(await evaluate("document.querySelector('[data-gallery]').dataset.galleryIndex"),'0');}
  }
  await evaluate('scrollTo(0,0)');await shot('product-'+p.pid+'-'+width);
  state.checks.push({product:p.pid,width,photos:count,gallery:count>0,swipe:width<500&&count>1});save();
 }
 if(!state.checks.some(x=>x.cart===p.pid)){
  await nav(p.route);const before=Number(await evaluate("document.querySelector('[data-cart-count]').textContent.trim()"));
  await fill('[data-cart-add-form]',{variant_id:String(p.vid),quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate(`Number(document.querySelector('[data-cart-count]').textContent.trim())===${before+1}`));
  const fav=await evaluate("document.querySelector('form[action^=\"/sevimlilar/\"]').getAttribute('action')");await submit(`form[action="${fav}"]`);await submit(`form[action="${fav}"]`);
  state.checks.push({cart:p.pid,variant:p.vid,favorite_toggle:true});save();
 }
 }
 for(const width of [1280,360,390]){await size(width);for(const [label,route] of [['home','/'],['catalog','/katalog?q=DEMO'],['cart','/savat']]){await nav(route);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'),label+' overflow');await shot(label+'-'+width);}}
 if(!state.banner){step('observe two full banner laps desktop and mobile');const ids=[242,241,239,237,236],laps=[],frames=[];fs.mkdirSync(path.join(output,'frames'),{recursive:true});listeners.push(r=>{if(r.method==='Page.screencastFrame'){const file='frames/'+String(frames.length).padStart(6,'0')+'.jpg';fs.writeFileSync(path.join(output,file),Buffer.from(r.params.data,'base64'));frames.push({file,time:r.params.metadata.timestamp});cdp('Page.screencastFrameAck',{sessionId:r.params.sessionId}).catch(()=>{});}});
 for(const width of [1280,390]){await size(width);await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});assert.deepEqual(await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(e=>Number(e.dataset.productId))"),ids);await cdp('Page.startScreencast',{format:'jpeg',quality:70,maxWidth:1280,maxHeight:900,everyNthFrame:2});const samples=[0];for(let i=0;i<10;i++){await sleep(5050);samples.push(await evaluate("Number(document.querySelector('[data-product-hero]').dataset.index)"));}await cdp('Page.stopScreencast');assert.deepEqual(samples,[0,1,2,3,4,0,1,2,3,4,0]);laps.push({width,samples});}
 fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames));const links=[];await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});for(let i=0;i<5;i++){await nav('/');await evaluate("document.querySelector('[data-product-hero]').focus()");for(let n=0;n<i;n++)await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39});const href=await evaluate("document.querySelector('.is-current a').getAttribute('href')");assert(href.endsWith('-'+ids[i]));await click('.is-current a');await until(()=>evaluate(`location.pathname===${JSON.stringify(href)}`));links.push(href);}await nav('/');await sleep(5500);assert.equal(await evaluate("document.querySelector('[data-product-hero]').dataset.index"),'0');state.banner={ids,laps,links,output};save();}
 for(const p of photos)assert.deepEqual(stable(snap(p.pid)),state.before[p.pid]);
 state.passed=true;state.physical_phone=false;state.missing_pair_ids=[238,239,240];save();return state;
}

