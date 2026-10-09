"""Restore the archived home design without restoring data or other pages."""
import html
import hashlib
import re
import sqlite3
from urllib.parse import quote
import commerce
import presentation


def navigation(root,cart_count=0,path='/'):
    original=(root/'index.html').read_text(encoding='utf-8')
    header=re.search(r'<header\b.*?</header>',original,re.S).group()
    if path!='/':
        header=header.replace('nav-link nav-link-active','nav-link')
        if path.startswith(('/katalog','/mahsulot/')):
            header=header.replace('href="https://haomarket.uz/katalog" class="nav-link ', 'href="https://haomarket.uz/katalog" class="nav-link nav-link-active ')
    if cart_count:
        header=re.sub(r'(<span data-cart-count\b[^>]*)(>)(0)(</span>)',lambda m:m[1].replace(' hidden','')+'>'+str(cart_count)+'</span>',header)
    return header.replace('https://haomarket.uz','').replace('href=""','href="/"').replace('href="/kirish"','href="/profil"').replace('href="/katalog?sort=price_asc"','href="/katalog?sort=new"').replace('Yangi kolleksiya','Yangi mahsulotlar')


def render(root, database, session, cart_count=0):
    original=(root/'index.html').read_text(encoding='utf-8')
    header=navigation(root,cart_count)
    hero=original.split('<main class="min-h-[65vh]">',1)[1].split('<section id="tanlangan"',1)[0]
    # Keep the archived category carousel verbatim, replace only its large hero sibling.
    category=hero[hero.index('    <div class="group/carousel'):]
    category=category.replace(' data-category-carousel>', ' data-home-carousel>')
    import home_products
    with sqlite3.connect(database) as db:
        db.row_factory=sqlite3.Row
        rows=presentation.visible(db,[commerce.public_product(db,p) for p in db.execute('SELECT * FROM catalog_products WHERE active=1 ORDER BY created_at DESC,id DESC')])
        variants={p['id']:[dict(v) for v in db.execute('SELECT * FROM product_variants WHERE product_id=? AND active=1 ORDER BY id',(p['id'],))] for p in rows}
        favorites={r[0] for r in db.execute('SELECT product_id FROM favorites WHERE user_id=?',(session.get('user_id'),))}
        import banner_selection
        banner_rows=banner_selection.latest(db,rows)
    names=['Erkaklar kiyimi','Ayollar kiyimi','Bolalar kiyimi','Sport kiyimlari','Aksessuarlar']
    for index,name in enumerate(names,1):
        category=category.replace('https://haomarket.uz/katalog?category='+str(index),'/katalog?category='+quote(name))
    counts=iter(sum(p['category']==name for p in rows) for name in names)
    category=re.sub(r'\d+ mahsulot',lambda m:str(next(counts))+' mahsulot',category)
    hero='<section class="container-page pt-5 sm:pt-7">'+home_products.banner(banner_rows)+category
    rows.sort(key=lambda p:p['image']=='/assets/photo-pending.svg')
    cards=[home_products.card(p,variants[p['id']],session['csrf'],p['id'] in favorites,bool(session.get('user_id'))) for p in rows[:12]]
    content=header+'<main class="min-h-[65vh]">'+hero+'<section id="tanlangan" class="container-page py-16 sm:py-24"><div class="home-products-title"><div><p class="eyebrow">Katalogdan</p><h2 class="section-title">Mahsulotlar</h2></div><a href="/katalog" class="btn-secondary">Barchasini ko‘rish →</a></div><div class="home-products">'+''.join(cards)+'</div></section></main><footer class="container-page py-8"><a href="/katalog">Katalog</a> · <a href="/profil">Kabinet</a> &middot; <a href="/surat-manbalari">Surat manbalari</a></footer>'
    content=content.replace('https://haomarket.uz','').replace('src="assets/','src="/assets/')
    content=content.replace('href=""','href="/"').replace('href="/katalog?sort=price_asc"','href="/katalog?sort=new"').replace('Yangi kolleksiya','Yangi mahsulotlar')
    content+='<div data-cart-toast class="home-toast opacity-0 pointer-events-none" role="status" aria-live="polite"><span data-cart-toast-message></span></div>'
    version=hashlib.sha256((root/'assets/home-restored.js').read_bytes()).hexdigest()[:12]
    return '<!doctype html><html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="csrf-token" content="'+html.escape(session['csrf'],quote=True)+'"><title>HAOMARKET</title><link rel="stylesheet" href="/assets/original/app.css"><link rel="stylesheet" href="/assets/home-restored.css?v='+hashlib.sha256((root/'assets/home-restored.css').read_bytes()).hexdigest()[:12]+'"><link rel="stylesheet" href="/assets/product-cards.css?v=4"><link rel="manifest" href="/manifest.webmanifest"><script type="module" src="/assets/original/app.js?v='+hashlib.sha256((root/'assets/original/app.js').read_bytes()).hexdigest()[:12]+'"></script><script defer src="/assets/product-hero.js?v='+hashlib.sha256((root/'assets/product-hero.js').read_bytes()).hexdigest()[:12]+'"></script><script defer src="/assets/home-restored.js?v='+version+'"></script><script defer src="/assets/cart-session-fix.js"></script><script defer src="/assets/pwa.js"></script></head><body>'+content+'</body></html>'
