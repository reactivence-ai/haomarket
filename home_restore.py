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
    # The archived drag handler captures pointerdown and swallows ordinary links.
    # Scope its replacement to this page; preserve native touch scrolling.
    hero=hero.replace(' data-category-carousel>', ' data-home-carousel>')
    # These old promotional promises have no current business approval.
    hero=re.sub(r'<div class="mt-10 flex flex-wrap.*?</div>','',hero,flags=re.S)
    hero=re.sub(r'<span class="w-fit.*?</span>','',hero,flags=re.S)
    hero=re.sub(r'<a href="https://haomarket.uz/mahsulot/.*?</a>','',hero,flags=re.S)
    hero=hero.replace('Kundalik qulaylik va zamonaviy bichim bir joyda. HAOMARKET kolleksiyasidan o‘zingizga mosini toping.','Katalogni ko‘ring va o‘zingizga mos mahsulotni tanlang.')
    with sqlite3.connect(database) as db:
        db.row_factory=sqlite3.Row
        rows=presentation.visible(db,[commerce.public_product(db,p) for p in db.execute('SELECT * FROM catalog_products WHERE active=1 ORDER BY id DESC')])
    names=['Erkaklar kiyimi','Ayollar kiyimi','Bolalar kiyimi','Sport kiyimlari','Aksessuarlar']
    for index,name in enumerate(names,1):
        hero=hero.replace('https://haomarket.uz/katalog?category='+str(index),'/katalog?category='+quote(name))
    counts=iter(sum(p['category']==name for p in rows) for name in names)
    hero=re.sub(r'\d+ mahsulot',lambda m:str(next(counts))+' mahsulot',hero)
    rows.sort(key=lambda p:p['image']=='/assets/photo-pending.svg')
    cards=[]
    for p in rows[:12]:
        image=html.escape(p['image'] or '/assets/photo-pending.svg',quote=True)
        note='<small>Arxivdagi namuna surati</small>' if p.get('presentation_image') else ''
        url='/mahsulot/'+quote(p['slug'])+'-'+str(p['id'])
        cards.append(f'<article class="home-product"><a href="{url}"><div class="home-product-photo"><img src="{image}" alt="{html.escape(p["name"],quote=True)}" loading="lazy"></div><div class="home-product-copy">{note}<p>{html.escape(p["category"])}</p><h3>{html.escape(p["name"])}</h3><b>{p["price"]//100:,} so‘m</b><span>Variantlarni ko‘rish →</span></div></a></article>')
    content=header+'<main class="min-h-[65vh]">'+hero+'<section id="tanlangan" class="container-page py-16 sm:py-24"><div class="home-products-title"><div><p class="eyebrow">Katalogdan</p><h2 class="section-title">Mahsulotlar</h2></div><a href="/katalog" class="btn-secondary">Barchasini ko‘rish →</a></div><div class="home-products">'+''.join(cards)+'</div></section></main><footer class="container-page py-8"><a href="/katalog">Katalog</a> · <a href="/profil">Kabinet</a></footer>'
    content=content.replace('https://haomarket.uz','').replace('src="assets/','src="/assets/')
    content=content.replace('href=""','href="/"').replace('href="/katalog?sort=price_asc"','href="/katalog?sort=new"').replace('Yangi kolleksiya','Yangi mahsulotlar')
    version=hashlib.sha256((root/'assets/home-restored.js').read_bytes()).hexdigest()[:12]
    return '<!doctype html><html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="csrf-token" content="'+html.escape(session['csrf'],quote=True)+'"><title>HAOMARKET</title><link rel="stylesheet" href="/assets/original/app.css"><link rel="stylesheet" href="/assets/home-restored.css"><link rel="manifest" href="/manifest.webmanifest"><script type="module" src="/assets/original/app.js"></script><script defer src="/assets/home-restored.js?v='+version+'"></script><script defer src="/assets/cart-session-fix.js"></script><script defer src="/assets/pwa.js"></script></head><body>'+content+'</body></html>'
