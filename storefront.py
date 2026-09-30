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
