import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
export async function run({login,nav,submit,fill,click,evaluate,cdp,until,sleep,fixture,widths,mark}){
 const actions=[],record=s=>{actions.push(s);mark(s);};
 const stateFile=path.join(fixture,'hero-product-state.json'),editor='[data-product-editor]';let name,cid,pid,base,photos,vid,vf;
 if(fs.existsSync(stateFile)){({name,cid,pid,photos,vid}=JSON.parse(fs.readFileSync(stateFile,'utf8')));base='/admin/products?edit='+pid;vf=`form[action="/admin/products/${pid}/variants"]`;}
 else{
 name='Banner qabul namunasi '+Date.now();
 await login('product_admin');await nav('/admin/categories');await submit('form[action="/admin/categories"]',{name});
 mark('category ID lookup');await nav('/admin/categories');cid=await evaluate(`document.querySelector('input[name="name"][value="${name}"]').closest('form').querySelector('input[name="id"]').value`);
 await login('operator');await nav('/admin/products?edit=new&form_category='+cid);
 await fill(editor,{name});await evaluate(`document.querySelector('${editor} [name=name]').dispatchEvent(new Event('input',{bubbles:true}))`);await until(()=>evaluate("Number(document.querySelector('[name=revision]').value)>0"));
 pid=await evaluate('new URL(location.href).searchParams.get("edit")');base='/admin/products?edit='+pid;
 record('operator draft '+pid);await nav(base);
 mark('draft fields');await fill(editor,{description:'Faqat alohida lokal nusxadagi qabul namoyishi. Haqiqiy savdo mahsuloti emas.',source:'Lokal qabul nusxasi',unit:'dona',trade_state:'allowed',trade_evidence:'Faqat lokal tekshiruv; haqiqiy savdoga ruxsat emas.'});
 const revision=await evaluate("document.querySelector('[name=revision]').value");await click(editor+' button[value=draft]');await until(()=>evaluate(`document.querySelector('[name=revision]').value!==${JSON.stringify(revision)}`));
 photos=[];
 for(let i=0;i<2;i++){
  mark('upload '+i);const doc=await cdp('DOM.getDocument'),input=await cdp('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'input[type=file]'});await cdp('DOM.setFileInputFiles',{nodeId:input.nodeId,files:[path.join(fixture,'final-test-'+i+'.png')]});await submit(`form[action="/admin/products/${pid}/images"]`);
  const route=await evaluate("[...document.querySelectorAll('form[action*=\"/images/\"]')].at(-1).getAttribute('action')");photos.push(route);
  await submit(`form[action="${route}"]`,{confirmed:true,primary:i===0,evidence:'O‘zimiz yaratgan lokal sinov tasviri; haqiqiy tovar fotosi emas.'});
 }
 vf=`form[action="/admin/products/${pid}/variants"]`;vid=await evaluate(`document.querySelector(${JSON.stringify(vf)}).elements.namedItem('id').value`);
 mark('implicit variant');await submit(vf,{sku:'HERO-'+pid,label:'',price:'25000',active:'1'});
 await click(editor+' button[value=publish]');await until(()=>evaluate("document.querySelector('[data-save-status]').textContent==='Saytga chiqarildi.'"));
 await login('warehouse');await nav('/admin?view=warehouse&q='+encodeURIComponent(name));await submit(`form[action="/admin/variants/${vid}/stock"]`,{quantity:'4',reason:'Alohida nusxadagi qabul kirimi'});
 fs.writeFileSync(stateFile,JSON.stringify({name,cid,pid,photos,vid}));
 }
 await login('customer');await nav('/');
 const selector=`.home-product[data-product-id="${pid}"]`,slide=`[data-hero-slide][data-product-id="${pid}"]`;
 assert(await evaluate(`!!document.querySelector('${slide}')&&!!document.querySelector('${selector}')`));
 const image=await evaluate(`document.querySelector('${slide} img').getAttribute('src')`);assert.equal(await evaluate(`document.querySelector('${selector} img').getAttribute('src')`),image);
 await widths('new-banner','/',true);mark('favorite toggle');const favoriteBefore=await evaluate(`document.querySelector('${selector} .home-favorite').getAttribute('aria-pressed')`);await click(selector+' .home-favorite');await sleep(600);await nav('/');assert.notEqual(await evaluate(`document.querySelector('${selector} .home-favorite')?.getAttribute('aria-pressed')`),favoriteBefore);
 mark('direct card cart');const before=await evaluate("Number(document.querySelector('[data-cart-count]').textContent||0)");await click(selector+' [data-cart-add-submit]');await until(()=>evaluate(`Number(document.querySelector('[data-cart-count]').textContent||0)===${before+1}`));
 await widths('direct-cart','/savat',true);assert(await evaluate(`!!document.querySelector('img[src="${image}"]')`));record('home photo favorite and implicit variant cart');
 await login('operator');await nav(base);await fill(editor,{name:name+' yangilandi'});await click(editor+' button[value=draft]');await sleep(600);
 await submit(vf,{sku:'HERO-'+pid,label:'Katta',price:'31000',active:'1'});await submit(`form[action="${photos[1]}"]`,{confirmed:true,primary:true,evidence:'O‘zimiz yaratgan almashtirilgan lokal sinov tasviri; haqiqiy tovar emas.'});
 await click(editor+' button[value=publish]');await until(()=>evaluate("document.querySelector('[data-save-status]').textContent==='Saytga chiqarildi.'"));
 await login('customer');await nav('/');
 assert(await evaluate(`document.querySelector('${slide}').innerText.includes('yangilandi')&&document.querySelector('${slide}').innerText.includes('31,000')`));
 const changed=await evaluate(`document.querySelector('${slide} img').getAttribute('src')`);assert.notEqual(changed,image);assert.equal(await evaluate(`document.querySelector('${selector} img').getAttribute('src')`),changed);
 assert(!await evaluate(`!!document.querySelector('${selector} [data-cart-add-form]')`));await click(selector+' .home-product-actions a');await until(()=>evaluate("location.pathname.startsWith('/mahsulot/')"));
 const product=await evaluate('location.pathname');assert(await evaluate(`!!document.querySelector('img[src="${changed}"]')`));
 await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await sleep(500);await widths('variant-cart','/savat',true);assert(await evaluate(`!!document.querySelector('img[src="${changed}"]')`));
 await widths('changed-product',product,true);await widths('changed-catalog','/katalog?q='+encodeURIComponent(name),true);assert(await evaluate(`!!document.querySelector('img[src="${changed}"]')`));record('name price primary image update and explicit variant cart');
 await login('operator');await nav('/admin/products?q='+encodeURIComponent(name));await submit('form[action="/admin/products/bulk/preview"]',{['product_'+pid]:true});await submit('form[action="/admin/products/bulk/confirm"]',{reason:'Lokal qabul tugadi; namuna arxivlandi'});
 await nav('/');assert(!await evaluate(`!!document.querySelector('${slide}')||!!document.querySelector('${selector}')`));await nav('/katalog?q='+encodeURIComponent(name));assert(!await evaluate("!!document.querySelector('.catalog-card-link')"));record('inactive hidden from home banner cards catalogue');
 // Preserve the synthetic fixture; explicit ID membership is the final classification.
 const file=path.join(fixture,'presentation.json'),data=JSON.parse(fs.readFileSync(file,'utf8'));data.test_products[pid]='Browser hero acceptance fixture; locally generated test graphic, not a real product';data.test_categories[cid]='Hero acceptance fixture category';fs.writeFileSync(file,JSON.stringify(data,null,2));
 return {passed:true,product_id:pid,variant_id:vid,category_id:cid,actions,photos:[image,changed],physical_phone:false,real_photo:'awaiting owner supplied verified product image; local test graphics only'};
}
