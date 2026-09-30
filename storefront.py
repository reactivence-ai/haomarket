"""Catalogue cards using current variant prices and verified media only."""
import html
import commerce
e=lambda x:html.escape(str(x),quote=True)


def card(p,variants,favorite_action,csrf,rating,count):
    options='<option value="" selected disabled>Variantni tanlang</option>'
    for v in variants:
        options+=f'<option value="{v["id"]}" {"disabled" if v["stock"]<=v["reserved"] else ""}>{e(commerce.variant_label(v))} · {commerce.price_for(p,v)//100:,} so‘m</option>'
    review=f'<p>★ {rating} ({count} sharh)</p>' if count else '<p class="admin-muted">Hali sharh yo‘q</p>'
    availability=f'{p["available"]} {e(p.get("unit","dona"))} mavjud' if p['available']>0 else 'Hozir mavjud emas'
    return f'''<article class="catalog-card">{favorite_action}<a href="/mahsulot/{e(p['slug'])}-{p['id']}" class="catalog-card-link"><div class="catalog-photo"><img src="{e(p['image'])}" alt="{e(p['name'])}" loading="lazy"></div><div class="catalog-card-info"><p>{e(p['category'])}</p><h3>{e(p['name'])}</h3><b>{p['price']//100:,} so‘mdan</b><p>{availability}</p>{review}</div></a><form action="/savat/{p['id']}" method="post" data-cart-add-form class="catalog-card-form"><input type="hidden" name="_token" value="{csrf}"><input type="hidden" name="quantity" value="1"><label>Variant<select class="form-input" name="variant_id" required>{options}</select></label><button class="btn-primary" data-cart-add-submit {"disabled" if p['available']<=0 else ""}><span data-button-label>Savatga qo‘shish</span></button></form></article>'''
def catalog_selection(db, products, params):
    """Database categories (including descendants), optional public attributes."""
    import html
    import json
    from urllib.parse import urlencode
    import commerce
    e=html.escape
    selected=params.get('category_id',[''])[-1]
    categories=[dict(r) for r in db.execute('SELECT * FROM categories WHERE active=1 ORDER BY name')]
    if selected.isdigit():
        selected=int(selected);ids={selected}
        while True:
            more={c['id'] for c in categories if c['parent_id'] in ids}
            if more<=ids:break
            ids|=more
        products=[p for p in products if p['category_id'] in ids]
    else:selected=None
    links='<a class="btn-secondary" href="/katalog">Barchasi</a>'
    for cat in categories:
        url='/katalog?'+urlencode({'category_id':cat['id'],'q':params.get('q',[''])[-1],'sort':params.get('sort',['new'])[-1]})
        links+=f'<a class="btn-secondary" href="{e(url,quote=True)}" {"aria-current=page" if cat["id"]==selected else ""}>{e(cat["name"])}</a>'
    fields=''
    if selected and any(c['id']==selected for c in categories):
        fields=f'<input type="hidden" name="category_id" value="{selected}">'
        for item in commerce.fields_for(db,selected,'product'):
            key='attr:'+item['key'];value=params.get(key,[''])[-1]
            if value:products=[p for p in products if json.loads(p['attributes_json']).get(item['key'],'')==value]
            if item['kind']=='choice':
                options='<option value="">Barchasi</option>'+''.join(f'<option {"selected" if v==value else ""}>{e(v)}</option>' for v in json.loads(item['choices']))
                fields+=f'<label>{e(item["label"])}<select name="{e(key)}" class="form-input">{options}</select></label>'
            else:fields+=f'<label>{e(item["label"])}<input class="form-input" name="{e(key)}" value="{e(value,quote=True)}"></label>'
    title=next((c["name"] for c in categories if c["id"]==selected),"")
    return products,links,fields,title
