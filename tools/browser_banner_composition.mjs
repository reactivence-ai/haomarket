import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,click,evaluate,cdp,sleep,until,output,listeners,mark}){
 const ids=[242,241,240,239,238],result={checks:[],laps:[],errors:[],physical_phone:false};
 await cdp('Runtime.enable');listeners.push(r=>{if(r.method==='Runtime.exceptionThrown')result.errors.push('JavaScript exception');});
 const save=()=>fs.writeFileSync(path.join(output,'progress.json'),JSON.stringify(result,null,2));
 await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
 for(const width of [1280,360,390,675]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:width===675?1300:900,deviceScaleFactor:1,mobile:width<700});
  for(const [index,id] of ids.entries()){
   mark('compose '+width+' slide '+id);await nav('/');assert.deepEqual(await evaluate("[...document.querySelectorAll('[data-hero-slide]')].map(s=>Number(s.dataset.productId))"),ids);
   await evaluate("document.querySelector('[data-product-hero]').focus({preventScroll:true})");for(let i=0;i<index;i++)await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39});
   await until(()=>evaluate("document.querySelector('.is-current img').complete&&document.querySelector('.is-current img').naturalWidth>0"));await evaluate('scrollTo(0,0)');await sleep(300);
   const check=await evaluate(`(()=>{const s=document.querySelector('.is-current'),hero=document.querySelector('[data-product-hero]'),im=s.querySelector('img'),h=s.querySelector('h1'),a=s.querySelector('a');const b=hero.getBoundingClientRect(),i=im.getBoundingClientRect(),t=h.getBoundingClientRect(),c=a.getBoundingClientRect();return {id:Number(s.dataset.productId),width:innerWidth,src:im.currentSrc,fit:getComputedStyle(im).objectFit,position:getComputedStyle(im).objectPosition,full:i.left<=b.left+1&&i.top<=b.top+1&&i.right>=b.right-1&&i.bottom>=b.bottom-1,textInside:t.left>=b.left&&t.right<=b.right&&t.top>=b.top&&t.bottom<=b.bottom,ctaInside:c.left>=b.left&&c.right<=b.right&&c.top>=b.top&&c.bottom<=b.bottom,ctaUncovered:document.elementFromPoint(c.x+c.width/2,c.y+c.height/2)?.closest('a')===a,href:a.getAttribute('href'),overflow:document.documentElement.scrollWidth>innerWidth+1};})()`);
   assert.equal(check.id,id);assert.equal(check.fit,'cover');assert(check.full&&check.textInside&&check.ctaInside&&check.ctaUncovered&&!check.overflow,JSON.stringify(check));assert(check.src.includes('hero-compose-'));assert(check.href.endsWith('-'+id));
   fs.writeFileSync(path.join(output,`slide-${id}-${width}.png`),Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64'));result.checks.push(check);save();
   if(width===1280||width===390){await click('.is-current a');await until(()=>evaluate(`location.pathname===${JSON.stringify(check.href)}`));}
  }
 }
 if(!process.argv.includes('--composition-layout')){
  const frames=[];fs.mkdirSync(path.join(output,'frames'));listeners.push(r=>{if(r.method==='Page.screencastFrame'){const file='frames/'+String(frames.length).padStart(6,'0')+'.jpg';fs.writeFileSync(path.join(output,file),Buffer.from(r.params.data,'base64'));frames.push({file,time:r.params.metadata.timestamp});cdp('Page.screencastFrameAck',{sessionId:r.params.sessionId}).catch(()=>{});}});
  await cdp('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'no-preference'}]});
  for(const width of [1280,390]){mark('two full cycles '+width);await cdp('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<700});await nav('/');await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});await cdp('Page.startScreencast',{format:'jpeg',quality:75,maxWidth:1280,maxHeight:900,everyNthFrame:2});const samples=[0];for(let n=0;n<10;n++){await sleep(5050);samples.push(await evaluate("Number(document.querySelector('[data-product-hero]').dataset.index)"));}await cdp('Page.stopScreencast');assert.deepEqual(samples,[0,1,2,3,4,0,1,2,3,4,0]);result.laps.push({width,samples});save();}
  fs.writeFileSync(path.join(output,'frames.json'),JSON.stringify(frames));
 }
 assert.deepEqual(result.errors,[]);result.passed=true;return result;
}
