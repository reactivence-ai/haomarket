import assert from 'node:assert/strict';
export async function configure({login,nav,submit,evaluate}){
  const suffix=String(Date.now()),region='TEST REGION '+suffix;
  await login('superadmin');await nav('/admin/delivery');
  await submit('form[action="/admin/delivery/region"]:has(input[name="id"][value=""])',{name:region,reason:'Synthetic browser region'});
  const rid=await evaluate(`[...document.querySelectorAll('form[action="/admin/delivery/region"]')].find(f=>f.elements.name.value===${JSON.stringify(region)}).elements.id.value`);
  await submit('form[action="/admin/delivery/method"]:has(input[name="id"][value=""])',{name:'TEST Courier '+suffix,region_id:rid,fee:'17000',eta:'TEST 2 days',reason:'Synthetic browser fee'});
  const mid=await evaluate(`[...document.querySelectorAll('form[action="/admin/delivery/method"]')].find(f=>f.elements.name.value===${JSON.stringify('TEST Courier '+suffix)}).elements.id.value`);
  return {region,mid};
}
export async function confirm({submit,click,evaluate,until},shipping,notes){
  const form='form[action="/rasmiylashtirish"]';
  await submit(form,{address_choice:'new',shipping_address:'Synthetic Test Street 1',delivery_region:shipping.region,notes});
  await submit(form,{delivery_method:shipping.mid});
  await evaluate("document.documentElement.dataset.auditNavigation='old'");await click(form+' button[value="confirm"]');
  await until(()=>evaluate("location.pathname.startsWith('/buyurtma/') && !document.documentElement.dataset.auditNavigation"));
}
export async function run({login,nav,submit,fill,click,evaluate,until,mark}){
  const actions=[],check=s=>{actions.push(s);mark(s);};
  const {region,mid}=await configure({login,nav,submit,evaluate});check('admin region and tariff');
  await login('customer');await nav('/katalog?q=UITEST%20Plus');
  const product=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");await nav(product);
  const vid=await evaluate("[...document.querySelector('[name=variant_id]').options].find(o=>o.value&&!o.disabled).value");
  await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));
  await nav('/rasmiylashtirish');const form='form[action="/rasmiylashtirish"]';
  await submit(form,{address_choice:'new',customer_name:'Synthetic Buyer',customer_phone:'+998900000000',shipping_address:'TEST street 1',delivery_region:region});
  assert(await evaluate(`document.querySelector('[name=delivery_method] option[value="${mid}"]')!==null`));
  await submit(form,{delivery_method:mid});
  assert(await evaluate("document.querySelector('[data-checkout-total]').textContent==='167000 so‘m'"));check('checkout server quote 150000 plus 17000');
  // A forged browser field must never change the server total.
  await evaluate(`(()=>{for(const name of ['total','delivery_fee']){let input=document.createElement('input');input.name=name;input.value='1';document.querySelector('${form}').append(input);}document.documentElement.dataset.auditNavigation='old';})()`);
  await click(form+' button[value="confirm"]');await until(()=>evaluate("location.pathname.startsWith('/buyurtma/') && !document.documentElement.dataset.auditNavigation"));
  const orderPath=await evaluate('location.pathname');assert(await evaluate("document.body.innerText.includes('167,000') && document.body.innerText.includes('17,000')"));check('order snapshot rejects forged total');
  await login('superadmin');await nav('/admin/delivery');await submit(`form[action="/admin/delivery/method"]:has(input[name="id"][value="${mid}"])`,{fee:'27000',eta:'TEST 5 days',reason:'Synthetic new tariff'});check('admin changes current tariff');
  await login('operator');await nav(orderPath);assert(await evaluate("document.body.innerText.includes('167,000') && document.body.innerText.includes('TEST 2 days') && !document.body.innerText.includes('TEST 5 days')"));
  await nav('/admin?view=operator&q='+orderPath.split('/').pop());await submit('form[action$="/status"]',{status:'confirmed'});check('operator sees frozen total and confirms');
  return {actions,order_path:orderPath,synthetic_only:true};
}
