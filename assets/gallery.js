/* Local gallery: actual thumbnail selection, native modal, keyboard and touch. */
document.querySelectorAll('[data-gallery]').forEach(root=>{
 const slides=[...root.querySelectorAll('[data-slide]')],thumbs=[...root.querySelectorAll('[data-thumb]')];
 if(!slides.length)return;
 const dialog=root.querySelector('dialog');let index=0,start=null,suppressUntil=0;
 function show(n){
  index=(n+slides.length)%slides.length;root.dataset.galleryIndex=String(index);
  slides.forEach((s,i)=>s.hidden=i!==index);thumbs.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
  const position=(index+1)+' / '+slides.length;root.querySelector('[data-position]').textContent=position;
  if(dialog.open){const source=slides[index].querySelector('img'),target=dialog.querySelector('img');target.src=source.src;target.srcset=source.srcset;target.sizes="(max-width:768px) 90vw, 1000px";target.alt=source.alt;dialog.querySelector('[data-dialog-position]').textContent=position;}
 }
 root.querySelectorAll('[data-gallery-open]').forEach(button=>button.addEventListener('click',()=>{
  if(Date.now()<suppressUntil)return;
  dialog.showModal();document.documentElement.classList.add('gallery-modal-open');show(index);
 }));
 dialog.addEventListener('close',()=>{document.documentElement.classList.remove('gallery-modal-open');slides[index].querySelector('button').focus({preventScroll:true});});
 dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
 root.querySelector('[data-close]').addEventListener('click',()=>dialog.close());
 root.querySelector('[data-dialog-prev]').addEventListener('click',()=>show(index-1));
 root.querySelector('[data-dialog-next]').addEventListener('click',()=>show(index+1));
 thumbs.forEach((b,i)=>b.addEventListener('click',()=>show(i)));
 root.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();show(e.key==='Home'?0:e.key==='End'?slides.length-1:index+(e.key==='ArrowRight'?1:-1));}});
 root.addEventListener('touchstart',e=>{const p=e.changedTouches[0];start={x:p.clientX,y:p.clientY};},{passive:true});
 root.addEventListener('touchend',e=>{if(!start)return;const p=e.changedTouches[0],dx=p.clientX-start.x,dy=p.clientY-start.y;start=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)){e.preventDefault();suppressUntil=Date.now()+500;show(index+(dx<0?1:-1));}},{passive:false});
 root.addEventListener('touchcancel',()=>start=null,{passive:true});
 if(slides.length<2){thumbs.forEach(b=>b.hidden=true);root.querySelector('[data-dialog-prev]').hidden=true;root.querySelector('[data-dialog-next]').hidden=true;}
 show(0);
});
