document.querySelectorAll('[data-home-carousel]').forEach(carousel=>{
  const track=carousel.querySelector('[data-category-carousel-track]');
  const originals=[...track.children], reduced=matchMedia('(prefers-reduced-motion: reduce)');
  // The identical second strip lets the end cross to the beginning without a rewind.
  originals.forEach(item=>{const clone=item.cloneNode(true);clone.dataset.loopClone='';clone.setAttribute('aria-hidden','true');clone.tabIndex=-1;track.append(clone);});
  let hover=false,down=false,until=0,settle,timer;
  const width=()=>originals[0].getBoundingClientRect().width+16;
  const cycle=()=>width()*originals.length;
  const instant=left=>{const snap=track.style.scrollSnapType;track.style.scrollSnapType='none';track.scrollTo({left,behavior:'instant'});requestAnimationFrame(()=>track.style.scrollSnapType=snap);};
  const normalize=()=>{if(!down&&track.scrollLeft>=cycle()-1)instant(track.scrollLeft-cycle());};
  const pause=()=>{until=Date.now()+5000;};
  const step=direction=>{
    if(direction<0&&track.scrollLeft<width()/2)instant(cycle()+track.scrollLeft);
    track.scrollBy({left:width()*direction,behavior:reduced.matches?'instant':'smooth'});
    clearTimeout(settle);settle=setTimeout(normalize,800);
  };
  const play=document.createElement('button');play.type='button';play.className='sr-only focus:not-sr-only';play.textContent='Avtomatik aylanishni to‘xtatish';
  let stopped=false;play.addEventListener('click',()=>{stopped=!stopped;play.textContent=stopped?'Avtomatik aylanishni boshlash':'Avtomatik aylanishni to‘xtatish';});carousel.append(play);
  carousel.querySelector('[data-category-carousel-previous]').addEventListener('click',()=>{pause();step(-1);});
  carousel.querySelector('[data-category-carousel-next]').addEventListener('click',()=>{pause();step(1);});
  carousel.addEventListener('mouseenter',()=>hover=true);carousel.addEventListener('mouseleave',()=>{hover=false;pause();});
  track.addEventListener('pointerdown',()=>{down=true;pause();});
  window.addEventListener('pointerup',()=>{if(down){down=false;pause();normalize();}});
  track.addEventListener('pointercancel',()=>{down=false;pause();normalize();});
  track.addEventListener('wheel',pause,{passive:true});
  track.addEventListener('scroll',()=>{clearTimeout(settle);settle=setTimeout(normalize,180);},{passive:true});
  track.addEventListener('keydown',e=>{pause();if(e.target===track&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();step(e.key==='ArrowRight'?1:-1);}});
  timer=setInterval(()=>{if(!stopped&&!reduced.matches&&!hover&&!down&&Date.now()>=until&&!document.hidden&&!carousel.contains(document.activeElement))step(1);},5000);
  // Hidden pages pause above; a browser back/forward-cache restore keeps its timer.
});
