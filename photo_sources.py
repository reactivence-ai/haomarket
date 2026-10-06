"""Read-only, image-bound public attribution. Never changes media approval."""
import html
from urllib.parse import urlsplit
import commerce
import presentation


def entries(db):
    config=presentation.settings(db)
    sources=config.get('photo_sources',{})
    products=presentation.visible(db,[commerce.public_product(db,p) for p in db.execute('SELECT * FROM catalog_products WHERE active=1 ORDER BY id DESC')])
    result=[]
    for p in products:
        paths=[r['path'] for r in presentation.preview_images(db,p['id'])] if p.get('demo_preview') else [r[0] for r in db.execute('SELECT path FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id',(p['id'],))]
        for path in dict.fromkeys(paths):
            if path in sources and presentation.image_exists(path):
                result.append(dict(sources[path],path=path,product_id=p['id'],product_name=p['name'],kind='Mahsulot surati',changes='O‘lchami moslandi va WebP formatiga aylantirildi.',sample=bool(p.get('demo_preview'))))
        banner=presentation.banner_media(db,p)
        if banner and banner['source'] in sources:
            for key,label in (('desktop','Banner — kompyuter'),('mobile','Banner — mobil')):
                result.append(dict(sources[banner['source']],path=banner[key],source_image=banner['source'],product_id=p['id'],product_name=p['name'],kind=label,changes='AI yordamida fon va kompozitsiya qayta tuzildi. Mayda detallar o‘zgarishi mumkin; haqiqiy inventar fotosi deb tasdiqlanmagan.',sample=True))
    return result


def render(rows):
    e=lambda s:html.escape(str(s),quote=True)
    def link(url,label):
        parsed=urlsplit(url)
        return '<a href="'+e(url)+'" target="_blank" rel="noopener noreferrer">'+e(label)+'</a>' if parsed.scheme in ('https','http') and parsed.netloc else e(label)
    cards=[]
    for i,r in enumerate(rows):
        source_image='<p>Asos fotosurat: <a href="'+e(r['source_image'])+'">Rasmni ochish</a></p>' if r.get('source_image') else ''
        sample='<p>Namuna: sotilayotgan mahsulot fotosi sifatida tasdiqlanmagan.</p>' if r.get('sample') else ''
        cards.append(f'<article class="source-card" id="surat-{i+1}" data-source-path="{e(r["path"])}"><a href="{e(r["path"])}"><img src="{e(r["path"])}" alt="{e(r["product_name"])} — {e(r["kind"])}" loading="lazy"></a><h2>{e(r["kind"])}</h2><p>Mahsulot #{r["product_id"]}: {e(r["product_name"])}</p><p>Muallif: {e(r["author"])}</p><p>{link(r["page"],"Manba")} · {link(r["license_url"],r["license"])}</p><p>O‘zgarishlar: {e(r["changes"])}</p>{source_image}{sample}</article>')
    content=''.join(cards) or '<p>Hozir ko‘rsatilayotgan suratlar uchun alohida manba qaydlari mavjud emas.</p>'
    return '<main class="container-page py-12"><style>.source-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:24px;margin-top:24px}.source-card{background:white;border-radius:24px;padding:20px;min-width:0;overflow-wrap:anywhere}.source-card img{width:100%;height:220px;object-fit:contain}.source-card h2{font-size:20px;font-weight:800;margin:16px 0 8px}.source-card p{margin:8px 0;font-size:14px}.source-card a{text-decoration:underline;text-underline-offset:3px}</style><h1 class="text-3xl font-black">Surat manbalari</h1><p class="mt-4">Har bir qayd quyidagi rasm fayliga bog‘langan. Mualliflik va foydalanish shartlari saqlanadi; bu ma’lumot mahsulotni sotuvga tasdiqlash hisoblanmaydi.</p><div class="source-grid">'+content+'</div></main>'
