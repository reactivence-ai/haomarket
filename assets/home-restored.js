document.querySelectorAll('[data-home-carousel]').forEach(carousel=>{
  if(carousel.dataset.carouselVersion)return;
  carousel.dataset.carouselVersion='2';
  const track=carousel.querySelector('[data-category-carousel-track]');
  const originals=[...track.children], reduced=matchMedia('(prefers-reduced-motion: reduce)');
  originals.forEach(item=>{const clone=item.cloneNode(true);clone.dataset.loopClone='';clone.setAttribute('aria-hidden','true');clone.tabIndex=-1;track.append(clone);});
  let hover=false,down=false,stopped=false,settle,timer;
  const width=()=>originals[1].offsetLeft-originals[0].offsetLeft;
  const cycle=()=>track.children[originals.length].offsetLeft-originals[0].offsetLeft;
  const instant=left=>{const snap=track.style.scrollSnapType;track.style.scrollSnapType='none';track.scrollTo({left,behavior:'instant'});requestAnimationFrame(()=>track.style.scrollSnapType=snap);};
  const normalize=()=>{if(!down&&track.scrollLeft>=cycle()-1)instant(track.scrollLeft-cycle());};
  const step=direction=>{
    if(direction<0&&track.scrollLeft<width()/2)instant(cycle()+track.scrollLeft);
    track.scrollBy({left:width()*direction,behavior:reduced.matches?'instant':'smooth'});
    clearTimeout(settle);settle=setTimeout(normalize,800);
  };
  const play=document.createElement('button');play.type='button';play.className='sr-only focus:not-sr-only';play.textContent='Avtomatik aylanishni to‘xtatish';carousel.append(play);
  // Mouse/touch focus persists after a click. Only keyboard focus should hold pause.
  const keyboardFocus=()=>carousel.contains(document.activeElement)&&document.activeElement!==play&&document.activeElement.matches(':focus-visible');
  const blocked=()=>stopped||reduced.matches||hover||down||document.hidden||keyboardFocus();
  const pause=()=>clearTimeout(timer);
  const schedule=()=>{pause();if(!blocked())timer=setTimeout(()=>{if(!blocked())step(1);schedule();},5000);};
  play.addEventListener('click',()=>{stopped=!stopped;play.textContent=stopped?'Avtomatik aylanishni boshlash':'Avtomatik aylanishni to‘xtatish';schedule();});
  carousel.querySelector('[data-category-carousel-previous]').addEventListener('click',()=>{step(-1);schedule();});
  carousel.querySelector('[data-category-carousel-next]').addEventListener('click',()=>{step(1);schedule();});
  // Touch emulation can synthesize mouseenter without a matching mouseleave.
  carousel.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hover=true;pause();}});
  carousel.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'){hover=false;schedule();}});
  track.addEventListener('pointerdown',()=>{down=true;pause();});
  const release=()=>{if(down){down=false;normalize();schedule();}};
  window.addEventListener('pointerup',release);
  window.addEventListener('pointercancel',release);
  track.addEventListener('wheel',schedule,{passive:true});
  track.addEventListener('scroll',()=>{clearTimeout(settle);settle=setTimeout(normalize,180);},{passive:true});
  carousel.addEventListener('focusin',schedule);
  carousel.addEventListener('focusout',()=>setTimeout(schedule,0));
  track.addEventListener('keydown',e=>{if(e.target===track&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();step(e.key==='ArrowRight'?1:-1);}schedule();});
  reduced.addEventListener('change',schedule);
  document.addEventListener('visibilitychange',()=>{down=false;hover=false;schedule();});
  window.addEventListener('pagehide',pause);
  window.addEventListener('pageshow',schedule);
  schedule();
});
