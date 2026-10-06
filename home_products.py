"""Home merchandising from the same live public assortment as the catalogue."""
import html
import json
from urllib.parse import quote

e=lambda value:html.escape(str(value),quote=True)


def url(p):return '/mahsulot/'+quote(p['slug'])+'-'+str(p['id'])


def banner(rows):
    slides=[p for p in rows if p['image']!='/assets/photo-pending.svg']
    if not slides:
        return '<div class="product-hero hero-empty"><h1>Uslubingiz.<br><span>Yangi kayfiyat.</span></h1><p>Mahsulot suratlari tayyorlanmoqda.</p><a class="btn-primary" href="/katalog">Katalogni ko‘rish</a></div>'
    content=[]
    for i,p in enumerate(slides):
        note='<p class="hero-evidence">Arxiv namuna surati — haqiqiy tovar va foydalanish huquqi tasdiqlanmagan.</p>' if p.get('presentation_image') else ''
        content.append(f'<article class="hero-slide" data-hero-slide data-product-id="{p["id"]}" role="group" aria-label="{i+1} / {len(slides)}" {"hidden inert" if i else ""}><div class="hero-copy"><p class="hero-eyebrow">HAOMARKET</p><h1>{e(p["name"])}</h1><p class="hero-price">{p["price"]//100:,} so‘m</p>{note}<a class="btn-primary" href="{url(p)}">Mahsulotni ko‘rish <span aria-hidden="true">→</span></a></div><img src="{e(p["image"])}" alt="{e(p["name"])}" draggable="false" loading="{ "eager" if not i else "lazy"}"></article>')
    controls=''
    if len(slides)>1:
        dots=''.join(f'<button type="button" data-hero-dot="{i}" aria-label="{i+1}-mahsulot: {e(p["name"])}" aria-current="{str(i==0).lower()}"><span></span></button>' for i,p in enumerate(slides))
        controls=f'<div class="hero-controls"><button type="button" data-hero-prev aria-label="Oldingi mahsulot">←</button><div class="hero-dots">{dots}</div><button type="button" data-hero-next aria-label="Keyingi mahsulot">→</button><button type="button" data-hero-pause aria-label="Avtomatik aylanishni to‘xtatish" aria-pressed="false">Ⅱ</button></div>'
    return '<section class="product-hero" data-product-hero data-index="0" tabindex="0" role="region" aria-roledescription="karusel" aria-label="Mahsulotlar">'+''.join(content)+controls+'</section>'


def card(p,variants,token,favorite=False,authenticated=False):
    path=url(p);pid=p['id']
    photo=f'<div class="home-product-photo"><img src="{e(p["image"])}" alt="{e(p["name"])}" loading="lazy"></div>' if p['image']!='/assets/photo-pending.svg' else '<div class="home-photo-pending" role="img" aria-label="Mahsulot surati tayyorlanmoqda"><span aria-hidden="true">▧</span>Surat tayyorlanmoqda</div>'
    note='<small>Arxivdagi namuna surati</small>' if p.get('presentation_image') else ''
    heart=f'<form action="/sevimlilar/{pid}" method="post"><input type="hidden" name="_token" value="{e(token)}"><input type="hidden" name="next" value="/#tanlangan"><button class="home-favorite" aria-label="{e(p["name"])}: sevimlilar" aria-pressed="{str(favorite).lower()}">{"♥" if favorite else "♡"}</button></form>' if authenticated else '<a class="home-favorite" href="/kirish?next=/sevimlilar" aria-label="Sevimlilarga qo‘shish uchun kirish">♡</a>'
    # The existing editor stores Standart/Asosiy for a product without choices.
    choice=len(variants)!=1 or any(v['size'] not in ('','Standart') or v['color'] not in ('','Asosiy') or v['label'] not in ('','Standart') or json.loads(v['attributes_json'] or '{}') for v in variants)
    if p['available']<=0:action='<button class="btn-secondary" disabled>Hozir mavjud emas</button>'
    elif choice:action=f'<a class="btn-primary" href="{path}">Variantni tanlash</a>'
    else:action=f'<form action="/savat/{pid}" method="post" data-cart-add-form><input type="hidden" name="_token" value="{e(token)}"><input type="hidden" name="variant_id" value="{variants[0]["id"]}"><input type="hidden" name="quantity" value="1"><button class="btn-primary" data-cart-add-submit><span data-button-label>Savatga qo‘shish</span></button></form>'
    return f'<article class="home-product" data-product-id="{pid}">{heart}<a class="home-product-link" href="{path}">{photo}<div class="home-product-copy">{note}<p>{e(p["category"])}</p><h3>{e(p["name"])}</h3><b>{p["price"]//100:,} so‘m</b></div></a><div class="home-product-actions">{action}</div></article>'
