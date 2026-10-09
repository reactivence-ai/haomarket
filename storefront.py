"""Catalogue cards using current variant prices and verified media only."""
import responsive_images as ri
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
    if not paths:return '<div class="image-pending"><img src="/assets/photo-pending.svg" alt=""><p>Surat tayyorlanmoqda</p></div>'
    slides=''.join(f'<figure data-slide {"hidden" if i else ""}><button type="button" data-gallery-open aria-label="{e(name)}: suratni katta ochish"><img src="{e(path)}" {ri.attributes(path,ri.GALLERY_SIZES)} alt="{e(name)} — surat {i+1}" loading="{ "eager" if i==0 else "lazy"}"></button></figure>' for i,path in enumerate(paths))
    thumbs=''.join(f'<button type="button" data-thumb aria-label="{i+1}-surat" aria-pressed="{str(i==0).lower()}"><img src="{e(path)}" {ri.attributes(path,"64px")} alt="" loading="lazy"></button>' for i,path in enumerate(paths))
    return f'<section class="media-gallery" data-gallery tabindex="0" aria-label="{e(name)} suratlari">{slides}<span data-position class="sr-only" aria-live="polite"></span><div class="gallery-thumbs">{thumbs}</div><dialog aria-label="{e(name)}: katta galereya"><button type="button" class="gallery-close" data-close aria-label="Galereyani yopish">×</button><button type="button" class="gallery-dialog-prev" data-dialog-prev aria-label="Oldingi surat">‹</button><img alt="{e(name)}"><button type="button" class="gallery-dialog-next" data-dialog-next aria-label="Keyingi surat">›</button><span data-dialog-position></span></dialog></section>'


def featured(db):
    import presentation
    rows=presentation.visible(db,[dict(r) for r in db.execute('SELECT p.* FROM catalog_products p WHERE active=1 AND EXISTS(SELECT 1 FROM product_images i WHERE i.product_id=p.id AND confirmed=1) ORDER BY p.created_at DESC,p.id DESC')])
    row=rows[0] if rows else None
    if not row:return ''
    images=[r[0] for r in db.execute('SELECT path FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id LIMIT 6',(row['id'],))]
    return '<section class="home-feature"><div><p class="eyebrow">Katalogdan tanlov</p><h2>'+e(row['name'])+'</h2><a class="btn-secondary" href="/mahsulot/'+e(row['slug'])+'-'+str(row['id'])+'">Mahsulotni ko‘rish</a></div>'+gallery(images,row['name'],True)+'</section>'


def card(p,variants,favorite_action,csrf,rating,count):
    import json
    path=f"/mahsulot/{e(p['slug'])}-{p['id']}"
    review=f'<p class="card-rating">★ {rating} ({count})</p>' if count else ''
    photo=f'<div class="catalog-photo"><img src="{e(p["image"])}" {ri.attributes(p["image"],ri.CARD_SIZES)} alt="{e(p["name"])}" loading="lazy"></div>' if p['image']!='/assets/photo-pending.svg' else '<div class="catalog-photo-pending" role="img" aria-label="Surat tayyorlanmoqda">Surat tayyorlanmoqda</div>'
    choice=len(variants)!=1 or any(v['size'] not in ('','Standart') or v['color'] not in ('','Asosiy') or v['label'] not in ('','Standart') or json.loads(v['attributes_json'] or '{}') for v in variants)
    if p['available']<=0:action='<button class="btn-secondary" disabled>Hozir mavjud emas</button>'
    elif choice:action=f'<a class="btn-primary card-cart" href="{path}">{icon("cart")}<span>Variant tanlash</span></a>'
    else:action=f'<form action="/savat/{p["id"]}" method="post" data-cart-add-form><input type="hidden" name="_token" value="{csrf}"><input type="hidden" name="quantity" value="1"><input type="hidden" name="variant_id" value="{variants[0]["id"]}"><button class="btn-primary card-cart" data-cart-add-submit>{icon("cart")}<span data-button-label>Savatga</span></button></form>'
    return f'<article class="catalog-card" data-product-id="{p["id"]}">{favorite_action}<a href="{path}" class="catalog-card-link">{photo}<div class="catalog-card-info"><h3>{e(p["name"])}</h3>{review}<b>{p["price"]//100:,} so‘m</b></div></a><div class="catalog-card-form">{action}</div></article>'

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
