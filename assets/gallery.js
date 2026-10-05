/* Confirmed media only; no third-party imagery or per-card autoplay. */
document.querySelectorAll('[data-gallery]').forEach(root=>{
 const slides=[...root.querySelectorAll('[data-slide]')], thumbs=[...root.querySelectorAll('[data-thumb]')];let index=0,start=0,timer,playing=false;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 function show(n){index=(n+slides.length)%slides.length;slides.forEach((s,i)=>s.hidden=i!==index);thumbs.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));root.querySelector('[data-position]').textContent=(index+1)+' / '+slides.length;}
 root.querySelector('[data-prev]')?.addEventListener('click',()=>show(index-1));root.querySelector('[data-next]')?.addEventListener('click',()=>show(index+1));thumbs.forEach((b,i)=>b.addEventListener('click',()=>show(i)));
 root.addEventListener('touchstart',e=>start=e.changedTouches[0].clientX,{passive:true});root.addEventListener('touchend',e=>{const delta=e.changedTouches[0].clientX-start;if(Math.abs(delta)>45)show(index+(delta<0?1:-1));},{passive:true});
 root.addEventListener('keydown',e=>{if(e.key==='ArrowRight')show(index+1);if(e.key==='ArrowLeft')show(index-1);});
 const play=root.querySelector('[data-play]');
 function pause(){clearInterval(timer);playing=false;if(play)play.textContent='Slaydni boshlash';}
 play?.addEventListener('click',()=>{if(playing){pause();return;}if(reduced.matches)return;playing=true;play.textContent='To‘xtatish';timer=setInterval(()=>{if(!document.hidden&&!root.matches(':hover')&&(!root.contains(document.activeElement)||document.activeElement===play))show(index+1);},6500);});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});reduced.addEventListener('change',pause);
 const dialog=root.querySelector('dialog');root.querySelector('[data-zoom]')?.addEventListener('click',()=>{dialog.querySelector('img').src=slides[index].querySelector('img').src;dialog.showModal();});root.querySelector('[data-close]')?.addEventListener('click',()=>dialog.close());
 show(0);
});
