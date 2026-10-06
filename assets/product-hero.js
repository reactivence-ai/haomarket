document.querySelectorAll('[data-product-hero]').forEach(hero=>{
  const slides=[...hero.querySelectorAll('[data-hero-slide]')];
  if(slides.length<2)return;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let index=0,hover=false,down=null,timer;
  const keyboardFocus=()=>hero.contains(document.activeElement)&&document.activeElement.matches(':focus-visible');
  const blocked=()=>hover||down||reduced.matches||document.hidden||keyboardFocus();
  const schedule=()=>{clearTimeout(timer);if(!blocked())timer=setTimeout(()=>{if(!blocked())show(index+1);schedule();},5000);};
  const show=n=>{
    index=(n+slides.length)%slides.length;hero.dataset.index=String(index);
    slides.forEach((slide,i)=>{slide.classList.toggle('is-current',i===index);slide.inert=i!==index;slide.setAttribute('aria-hidden',String(i!==index));});

  };
  const manual=n=>{show(n);schedule();};
  hero.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hover=true;schedule();}});
  hero.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'&&!hover){hover=true;schedule();}});
  hero.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'){hover=false;schedule();}});
  hero.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse')hover=false;if(e.target.closest('a,button')){schedule();return;}down={x:e.clientX,y:e.clientY};schedule();});
  const release=e=>{if(!down)return;const dx=e.clientX-down.x,dy=e.clientY-down.y;down=null;if(e.type!=='pointercancel'&&Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy))show(index+(dx<0?1:-1));schedule();};
  window.addEventListener('pointerup',release);window.addEventListener('pointercancel',release);
  hero.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();manual(e.key==='Home'?0:e.key==='End'?slides.length-1:index+(e.key==='ArrowRight'?1:-1));});
  hero.addEventListener('focusin',schedule);hero.addEventListener('focusout',()=>setTimeout(schedule,0));
  reduced.addEventListener('change',schedule);document.addEventListener('visibilitychange',()=>{down=null;hover=false;schedule();});
  window.addEventListener('pagehide',()=>clearTimeout(timer));window.addEventListener('pageshow',schedule);schedule();
});
