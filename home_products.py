"""Home merchandising from the same live public assortment as the catalogue."""
import html
import json
from urllib.parse import quote

e=lambda value:html.escape(str(value),quote=True)


def url(p):return '/mahsulot/'+quote(p['slug'])+'-'+str(p['id'])


def banner(rows):
    slides=[p for p in rows if p['image']!='/assets/photo-pending.svg' and not p.get('presentation_image')]
    content=''
    for i,p in enumerate(slides):
        badge='<small class="hero-sample">Sinov namunasi</small>' if p.get("demo_preview") else ""
        media=p.get('banner_media',{})
        desktop=media.get('desktop',p['image']);mobile=media.get('mobile',desktop)
        position=f"--hero-desktop:{e(media.get('desktop_position','50% 50%'))};--hero-mobile:{e(media.get('mobile_position','50% 0%'))}"
        picture=f'<picture><source media="(max-width:700px)" srcset="{e(mobile)}"><img src="{e(desktop)}" alt="" draggable="false"></picture>'
        if media:badge='<small class="hero-sample">AI kompozitsiyali sinov namunasi</small>'
        content+=f'<article class="hero-background-slide {"is-current" if i==0 else ""}" data-hero-slide data-product-id="{p["id"]}" style="{position}" aria-hidden="{str(i!=0).lower()}" {"inert" if i else ""}>{picture}<div class="hero-background-copy"><h1>Uslubingiz.<br><span>Yangi kayfiyat.</span></h1><a class="btn-primary" href="{url(p)}">Mahsulotni ko‘rish <span aria-hidden="true">→</span></a>{badge}</div></article>'
    if not slides:content='<div class="hero-background-copy"><h1>Uslubingiz.<br><span>Yangi kayfiyat.</span></h1><a class="btn-primary" href="/katalog">Katalogni ko‘rish →</a></div>'
    return '<section class="product-hero hero-background" data-product-hero data-index="0" tabindex="0" role="region" aria-roledescription="karusel" aria-label="Tanlangan mahsulotlar">'+content+'</section>'


def card(p,variants,token,favorite=False,authenticated=False):
    path=url(p);pid=p['id']
    photo=f'<div class="home-product-photo"><img src="{e(p["image"])}" alt="{e(p["name"])}" loading="lazy"></div>' if p['image']!='/assets/photo-pending.svg' else '<div class="home-photo-pending" role="img" aria-label="Mahsulot surati tayyorlanmoqda"><span aria-hidden="true">▧</span>Surat tayyorlanmoqda</div>'
    note='<small>Arxivdagi namuna surati</small>' if p.get('presentation_image') else ''
    if p.get('demo_preview'):note='<small>DEMO — faqat lokal sinov</small>'
    heart=f'<form action="/sevimlilar/{pid}" method="post"><input type="hidden" name="_token" value="{e(token)}"><input type="hidden" name="next" value="/#tanlangan"><button class="home-favorite" aria-label="{e(p["name"])}: sevimlilar" aria-pressed="{str(favorite).lower()}">{"♥" if favorite else "♡"}</button></form>' if authenticated else '<a class="home-favorite" href="/kirish?next=/sevimlilar" aria-label="Sevimlilarga qo‘shish uchun kirish">♡</a>'
    # The existing editor stores Standart/Asosiy for a product without choices.
    choice=len(variants)!=1 or any(v['size'] not in ('','Standart') or v['color'] not in ('','Asosiy') or v['label'] not in ('','Standart') or json.loads(v['attributes_json'] or '{}') for v in variants)
    if p['available']<=0:action='<button class="btn-secondary" disabled>Hozir mavjud emas</button>'
    elif choice:action=f'<a class="btn-primary" href="{path}">Variantni tanlash</a>'
    else:action=f'<form action="/savat/{pid}" method="post" data-cart-add-form><input type="hidden" name="_token" value="{e(token)}"><input type="hidden" name="variant_id" value="{variants[0]["id"]}"><input type="hidden" name="quantity" value="1"><button class="btn-primary" data-cart-add-submit><span data-button-label>Savatga qo‘shish</span></button></form>'
    return f'<article class="home-product" data-product-id="{pid}">{heart}<a class="home-product-link" href="{path}">{photo}<div class="home-product-copy">{note}<p>{e(p["category"])}</p><h3>{e(p["name"])}</h3><b>{p["price"]//100:,} so‘m</b></div></a><div class="home-product-actions">{action}</div></article>'
