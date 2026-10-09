"""Home merchandising from the same live public assortment as the catalogue."""
import responsive_images as ri
import html
import json
from urllib.parse import quote

e=lambda value:html.escape(str(value),quote=True)


def url(p):return '/mahsulot/'+quote(p['slug'])+'-'+str(p['id'])


def banner(rows):
    slides=[p for p in rows if p['image']!='/assets/photo-pending.svg']
    content=''
    for i,p in enumerate(slides):
        media=p.get('banner_media',{})
        desktop=media.get('desktop',p['image']);mobile=media.get('mobile',desktop)
        position=f"--hero-desktop:{e(media.get('desktop_position','50% 50%'))};--hero-mobile:{e(media.get('mobile_position','50% 0%'))}"
        source=('<source media="(max-width:700px)"'+ri.attributes(mobile,ri.HERO_SIZES)+'>' if mobile!=desktop else '')
        picture=f'<picture>{source}<img src="{e(desktop)}"{ri.attributes(desktop,ri.HERO_SIZES)} alt="" draggable="false"></picture>'
        content+=f'<article class="hero-background-slide {"is-current" if i==0 else ""}" data-hero-slide data-product-id="{p["id"]}" style="{position}" aria-hidden="{str(i!=0).lower()}" {"inert" if i else ""}>{picture}<div class="hero-background-copy"><h1>Uslubingiz.<br><span>Yangi kayfiyat.</span></h1><a class="btn-primary" href="{url(p)}">Mahsulotni ko‘rish <span aria-hidden="true">→</span></a></div></article>'
    if not slides:content='<div class="hero-background-copy"><h1>Uslubingiz.<br><span>Yangi kayfiyat.</span></h1><a class="btn-primary" href="/katalog">Katalogni ko‘rish →</a></div>'
    return '<section class="product-hero hero-background" data-product-hero data-index="0" tabindex="0" role="region" aria-roledescription="karusel" aria-label="Tanlangan mahsulotlar">'+content+'</section>'


def card(p,variants,token,favorite=False,authenticated=False):
    path=url(p);pid=p['id']
    heart=f'<form action="/sevimlilar/{pid}" method="post"><input type="hidden" name="_token" value="{e(token)}"><input type="hidden" name="next" value="/#tanlangan"><button class="home-favorite" aria-label="{e(p["name"])}: sevimlilar" aria-pressed="{str(favorite).lower()}">{"♥" if favorite else "♡"}</button></form>' if authenticated else '<a class="home-favorite" href="/kirish?next=/sevimlilar" aria-label="Sevimlilarga qo‘shish uchun kirish">♡</a>'
    import storefront
    return storefront.card(p,variants,heart,token,0,0)
