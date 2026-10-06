"""Catalogue cards using current variant prices and verified media only."""
import html
import commerce
e=lambda x:html.escape(str(x),quote=True)

def icon(name):
    paths={'catalog':'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
           'favorite':'M12 20S3 14 3 8a5 5 0 0 1 9-3 5 5 0 0 1 9 3c0 6-9 12-9 12Z',
           'profile':'M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M4 21v-2a8 8 0 0 1 16 0v2',
           'cart':'M2 3h3l3 12h11l3-9H6 M10 20h.01 M18 20h.01'}
    return f'<svg class="menu-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{paths[name]}"/></svg>'


def gallery(paths,name,featured=False):
    if not paths:return '<div class="image-pending"><img src="/assets/photo-pending.svg" alt=""><p>Rasm tayyorlanmoqda</p></div>'
    slides=''.join(f'<figure data-slide {"hidden" if i else ""}><img src="{e(path)}" alt="{e(name)} — surat {i+1}" loading="{ "eager" if i==0 else "lazy"}"></figure>' for i,path in enumerate(paths))
    thumbs=''.join(f'<button type="button" data-thumb aria-label="{i+1}-surat" aria-pressed="{str(i==0).lower()}"><img src="{e(path)}" alt="" loading="lazy"></button>' for i,path in enumerate(paths))
    controls='<button type="button" data-prev aria-label="Oldingi surat">←</button><span data-position aria-live="polite"></span><button type="button" data-next aria-label="Keyingi surat">→</button>'
    if featured:controls+='<button type="button" data-play>Slaydni boshlash</button>'
    else:controls+='<button type="button" data-zoom>Kattalashtirish</button>'
    return f'<section class="media-gallery {"featured-gallery" if featured else ""}" data-gallery tabindex="0" aria-label="{e(name)} suratlari">{slides}<div class="gallery-controls">{controls}</div><div class="gallery-thumbs">{thumbs}</div><dialog><button type="button" data-close>Yopish</button><img alt="{e(name)} kattalashtirilgan"></dialog></section>'


def featured(db):
    row=db.execute('SELECT p.* FROM catalog_products p WHERE active=1 AND EXISTS(SELECT 1 FROM product_images i WHERE i.product_id=p.id AND confirmed=1) ORDER BY p.id DESC LIMIT 1').fetchone()
    if not row:return ''
    images=[r[0] for r in db.execute('SELECT path FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id LIMIT 6',(row['id'],))]
    return '<section class="home-feature"><div><p class="eyebrow">Katalogdan tanlov</p><h2>'+e(row['name'])+'</h2><a class="btn-secondary" href="/mahsulot/'+e(row['slug'])+'-'+str(row['id'])+'">Mahsulotni ko‘rish</a></div>'+gallery(images,row['name'],True)+'</section>'


def card(p,variants,favorite_action,csrf,rating,count):
    options='<option value="" selected disabled>Variantni tanlang</option>'
    for v in variants:
        options+=f'<option value="{v["id"]}" {"disabled" if v["stock"]<=v["reserved"] else ""}>{e(commerce.variant_label(v))} · {commerce.price_for(p,v)//100:,} so‘m</option>'
    review=f'<p>★ {rating} ({count} sharh)</p>' if count else '<p class="admin-muted">Hali sharh yo‘q</p>'
    if p.get('presentation_image'):review+='<p class="image-notice">Arxivdagi namuna surati; foydalanish huquqi tasdiqlanmagan.</p>'
    if p.get('demo_preview'):review+='<p class="image-notice">DEMO — faqat lokal sinov</p>'
    availability=f'{p["available"]} {e(p.get("unit","dona"))} mavjud' if p['available']>0 else 'Hozir mavjud emas'
    photo=f'<div class="catalog-photo"><img src="{e(p["image"])}" alt="{e(p["name"])}" loading="lazy"></div>' if p['image']!='/assets/photo-pending.svg' else '<div class="catalog-photo-pending" role="img" aria-label="Surat tayyorlanmoqda">Surat tayyorlanmoqda</div>'
    return f'''<article class="catalog-card">{favorite_action}<a href="/mahsulot/{e(p['slug'])}-{p['id']}" class="catalog-card-link">{photo}<div class="catalog-card-info"><p>{e(p['category'])}</p><h3>{e(p['name'])}</h3><b>{p['price']//100:,} so‘mdan</b><p>{availability}</p>{review}</div></a><form action="/savat/{p['id']}" method="post" data-cart-add-form class="catalog-card-form"><input type="hidden" name="_token" value="{csrf}"><input type="hidden" name="quantity" value="1"><label>Variant<select class="form-input" name="variant_id" required>{options}</select></label><button class="btn-primary" data-cart-add-submit {"disabled" if p['available']<=0 else ""}><span data-button-label>Savatga qo‘shish</span></button></form></article>'''
def catalog_selection(db, products, params):
    """Database categories (including descendants), optional public attributes."""
    import html
    import json
    from urllib.parse import urlencode
    import commerce
    e=html.escape
    selected=params.get('category_id',[''])[-1]
    import presentation
    settings=presentation.settings(db)
    tests=params.get('collection',[''])[-1]=='tests'
    products=presentation.visible(db,products,tests)
    hidden=presentation.test_categories(db)
    categories=[dict(r) for r in db.execute('SELECT * FROM categories WHERE active=1 ORDER BY name') if (str(r['id']) in hidden)==tests]
    if selected.isdigit():
        selected=int(selected);ids={selected}
        while True:
            more={c['id'] for c in categories if c['parent_id'] in ids}
            if more<=ids:break
            ids|=more
        products=[p for p in products if p['category_id'] in ids]
    else:selected=None
    collection={'collection':'tests'} if tests else {}
    links='<a class="btn-secondary" href="/katalog'+('?collection=tests' if tests else '')+'">Barchasi</a>'
    for cat in categories:
        url='/katalog?'+urlencode({**collection,'category_id':cat['id'],'q':params.get('q',[''])[-1],'sort':params.get('sort',['new'])[-1]})
        links+=f'<a class="btn-secondary" href="{e(url,quote=True)}" {"aria-current=page" if cat["id"]==selected else ""}>{e(cat["name"])}</a>'
    fields='<input type="hidden" name="collection" value="tests">' if tests else ''
    if selected and any(c['id']==selected for c in categories):
        fields+=f'<input type="hidden" name="category_id" value="{selected}">'
        for item in commerce.fields_for(db,selected,'product'):
            key='attr:'+item['key'];value=params.get(key,[''])[-1]
            if value:products=[p for p in products if json.loads(p['attributes_json']).get(item['key'],'')==value]
            if item['kind']=='choice':
                options='<option value="">Barchasi</option>'+''.join(f'<option {"selected" if v==value else ""}>{e(v)}</option>' for v in json.loads(item['choices']))
                fields+=f'<label>{e(item["label"])}<select name="{e(key)}" class="form-input">{options}</select></label>'
            else:fields+=f'<label>{e(item["label"])}<input class="form-input" name="{e(key)}" value="{e(value,quote=True)}"></label>'
    title=next((c["name"] for c in categories if c["id"]==selected),"")
    return products,links,fields,title
