import assert from 'node:assert/strict';
export async function run({nav,login,click,fill,evaluate,cdp,sleep,until,widths,diagnose}){
 await login('customer');await nav('/katalog?q=FINAL%20synthetic');
 const route=await evaluate("document.querySelector('.catalog-card-link').getAttribute('href')");await nav(route);
 const vid=await evaluate("[...document.querySelector('[name=variant_id]').options].find(o=>o.value&&!o.disabled).value");
 await fill('[data-cart-add-form]',{variant_id:vid,quantity:'1'});await click('[data-cart-add-submit]');await until(()=>evaluate("document.querySelector('[data-cart-count]').textContent.trim()==='1'"));await nav('/savat');
 await click('[data-cart-quantity]');await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'a',code:'KeyA',modifiers:2,windowsVirtualKeyCode:65});await cdp('Input.insertText',{text:'3'});await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});await sleep(900);
 const typed=await evaluate("document.querySelector('[data-cart-quantity]').value");await nav('/savat');const saved=await evaluate("document.querySelector('[data-cart-quantity]').value");
 for(let n=Number(saved);n<4;n++){await click('[data-quantity-increase]');await sleep(500);}
 await click('[data-quantity-increase]');await sleep(600);
 const message=await evaluate("[...document.querySelectorAll('[data-cart-toast-message]')].map(e=>e.textContent).join(' ')");
 if(!diagnose){assert.equal(saved,'3');assert(message.includes('qoldig'));await widths('cart-quantity-verified','/savat',true);await widths('checkout-address-label','/rasmiylashtirish',true);assert(await evaluate("[...document.querySelector('[name=address_choice]').options].some(o=>o.textContent.includes(' · ')) && ![...document.querySelector('[name=address_choice]').options].some(o=>o.textContent.includes(' ? '))"));}
 return {passed:diagnose?undefined:true,diagnose,typed,saved,message,product:route};
}
