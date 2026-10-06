import assert from 'node:assert/strict';
export async function run({nav,login,widths,click,fill,evaluate,cdp,sleep,until,mark}){
  const results={};await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:900,deviceScaleFactor:1,mobile:false});await nav('/');
  await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});
  mark('two automatic carousel laps');const offsets=[];
  for(let i=0;i<10;i++){await sleep(5300);offsets.push(await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft"));}
  assert(offsets.filter((n,i)=>i&&n<offsets[i-1]-100).length>=2,'Two automatic wraps required');results.auto_offsets=offsets;
  const box=await evaluate("(()=>{const r=document.querySelector('[data-home-carousel]').getBoundingClientRect();return {x:r.x+30,y:r.y+30};})()");
  await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',...box});await sleep(700);const paused=await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft");await sleep(5300);
  assert(Math.abs(paused-await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft"))<2);results.hover_pause=true;
  await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});await sleep(600);
  const reduced=await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft");await sleep(5300);assert.equal(await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft"),reduced);results.reduced_motion=true;
  await click('[data-category-carousel-next]');await sleep(500);assert.notEqual(await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft"),reduced);
  await click('[data-category-carousel-previous]');await sleep(500);results.manual_buttons=true;
  await cdp('Emulation.setTouchEmulationEnabled',{enabled:true});
  await evaluate("document.querySelector('[data-category-carousel-track]').scrollIntoView({block:'center',behavior:'instant'})");
  const swipe=await evaluate("(()=>{const r=document.querySelector('[data-category-carousel-track]').getBoundingClientRect();return {x:r.x+250,y:r.y+100};})()");
  const before=await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft");
  await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[swipe]});for(let n=1;n<=5;n++){await cdp('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:swipe.x-n*35,y:swipe.y}]});await sleep(60);}await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(800);
  assert.notEqual(await evaluate("document.querySelector('[data-category-carousel-track]').scrollLeft"),before);results.touch_swipe=true;
  await widths('home','/',true);await widths('home-cards','/',true,'#tanlangan');
  assert(!await evaluate("[...document.querySelectorAll('.home-product h3')].some(e=>/FINAL synthetic|UITEST/.test(e.innerText))"));
  await widths('catalog','/katalog?sort=price_asc',true);
  assert(!await evaluate("[...document.querySelectorAll('.btn-secondary')].some(e=>/FINAL category|Acceptance category/.test(e.innerText))"));
  assert(!await evaluate("[...document.querySelectorAll('.catalog-card h3')].some(e=>/FINAL synthetic|UITEST/.test(e.innerText))"));
  await nav('/katalog?collection=tests');assert(await evaluate("document.body.innerText.includes('FINAL synthetic')"));results.test_collection=true;
  await widths('login','/kirish',true);await login('customer');await widths('profile','/profil',true);
  await nav('/katalog?q='+encodeURIComponent('Keng bichimli qora futbolka'));
  const product=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");await widths('product',product,true);
  assert(await evaluate("document.querySelector('[data-gallery] img').naturalWidth>0"));await click('[data-zoom]');assert(await evaluate("document.querySelector('dialog').open"));await click('[data-close]');
  const vid=await evaluate("[...document.querySelector('[name=variant_id]').options].find(o=>o.value&&!o.disabled).value");
  await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("Number(document.querySelector('[data-cart-count]').textContent)>0"));
  await widths('cart','/savat',true);assert(await evaluate("[...document.querySelectorAll('.cart-item img')].some(i=>i.complete&&i.naturalWidth>0&&i.src.includes('hao-0002'))"));
  await widths('checkout','/rasmiylashtirish',true);results.auth_variant_cart_checkout=true;results.product_url=product;
  await cdp('Emulation.setEmulatedMedia',{features:[]});return results;
}
