import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
export async function run({nav,evaluate,cdp,until,sleep,output}){
 const root=path.resolve(import.meta.dirname,'..');const input=JSON.parse(fs.readFileSync(path.join(root,'.audit/banner-decision/preview-input.json'),'utf8'));
 const result={mode:'STATIC_REVIEW_ONLY',production_hero_passed:false,physical_phone:false,samples:[]};
 await nav('/');assert.equal(await evaluate("document.querySelectorAll('[data-hero-slide]').length"),0);result.live_slides_before=0;
 for(const width of [1280,390]){
  await cdp('Emulation.setDeviceMetricsOverride',{width,height:width===1280?720:730,deviceScaleFactor:1,mobile:width<640});
  for(const product of input.products){
   await nav('/');const {frameTree}=await cdp('Page.getFrameTree');await cdp('Page.setDocumentContent',{frameId:frameTree.frame.id,html:fs.readFileSync(product.html,'utf8')});
   await until(()=>evaluate("(()=>{const i=document.querySelector('[data-hero-slide] img');return i?.complete&&i.naturalWidth>0})()"));await sleep(500);
   const sample=await evaluate("(()=>{const hero=document.querySelector('[data-product-hero]'),slide=hero.querySelector('[data-hero-slide]'),image=slide.querySelector('img'),picture=slide.querySelector('picture');const box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}};return {id:Number(slide.dataset.productId),hero:box(hero),image:box(image),picture:box(picture),fit:getComputedStyle(image).objectFit,position:getComputedStyle(image).objectPosition,loaded:image.naturalWidth>0,src:image.currentSrc,href:slide.querySelector('a').getAttribute('href'),scripts:document.scripts.length,overflow:document.documentElement.scrollWidth>innerWidth+1}})()");
   assert.equal(sample.id,product.id);assert.equal(sample.fit,'cover');assert.equal(sample.href,product.route);assert.equal(sample.scripts,0);assert(!sample.overflow);
   for(const b of [sample.image,sample.picture])for(const key of ['x','y','width','height'])assert(Math.abs(b[key]-sample.hero[key])<1);
   assert.equal(sample.hero.height,width<640?350:420);
   const file=`preview-${product.id}-${width}.png`;fs.writeFileSync(path.join(output,file),Buffer.from((await cdp('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
   result.samples.push({width,...sample,screenshot:file,layout_passed:true});
  }
 }
 await cdp('Emulation.setDeviceMetricsOverride',{width:1280,height:1800,deviceScaleFactor:1,mobile:false});
 let gallery=fs.readFileSync(path.join(root,'BANNER_DECISION_GALLERY.html'),'utf8');
 gallery=gallery.replace(/src="([^"]+)"/g,(all,relative)=>{const file=path.resolve(root,relative);assert(file.startsWith(root+path.sep));const mime=file.endsWith('.webp')?'image/webp':'image/png';return 'src="data:'+mime+';base64,'+fs.readFileSync(file).toString('base64')+'"';});
 const {frameTree}=await cdp('Page.getFrameTree');await cdp('Page.setDocumentContent',{frameId:frameTree.frame.id,html:gallery});await until(()=>evaluate("[...document.images].length===9&&[...document.images].every(i=>i.complete&&i.naturalWidth>0)"));
 fs.writeFileSync(path.join(root,'.audit/banner-decision/overview.png'),Buffer.from((await cdp('Page.captureScreenshot',{format:'png',captureBeyondViewport:false})).data,'base64'));
 await nav('/');assert.equal(await evaluate("document.querySelectorAll('[data-hero-slide]').length"),0);result.live_slides_after=0;result.preview_layout_passed=true;
 return result;
}
