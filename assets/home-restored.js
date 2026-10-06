// Home-only carousel: ordinary links remain links; touch uses native scrolling.
document.querySelectorAll('[data-home-carousel]').forEach(carousel => {
  const track=carousel.querySelector('[data-category-carousel-track]');
  const step=direction=>{
    const distance=track.querySelector('a').getBoundingClientRect().width+16;
    const max=track.scrollWidth-track.clientWidth;
    const left=direction>0&&track.scrollLeft>=max-2?0:direction<0&&track.scrollLeft<=2?max:track.scrollLeft+distance*direction;
    track.scrollTo({left,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
  };
  carousel.querySelector('[data-category-carousel-previous]').addEventListener('click',()=>step(-1));
  carousel.querySelector('[data-category-carousel-next]').addEventListener('click',()=>step(1));
  track.addEventListener('keydown',event=>{
    if(event.target===track&&['ArrowLeft','ArrowRight'].includes(event.key)){
      event.preventDefault();step(event.key==='ArrowRight'?1:-1);
    }
  });
});
