"""Configured delivery only; quotes and order snapshots are computed by the server."""
import html
import hashlib
import json
import secrets
import sqlite3
import time

e=lambda value:html.escape(str(value if value is not None else ''),quote=True)


def migrate(db):
    db.execute('CREATE TABLE IF NOT EXISTS delivery_regions(id INTEGER PRIMARY KEY,name TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1,revision INTEGER NOT NULL DEFAULT 1)')
    db.execute('CREATE TABLE IF NOT EXISTS delivery_methods(id INTEGER PRIMARY KEY,region_id INTEGER NOT NULL REFERENCES delivery_regions(id),name TEXT NOT NULL,fee INTEGER,eta TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1,revision INTEGER NOT NULL DEFAULT 1)')
    columns={r[1] for r in db.execute('PRAGMA table_info(orders)')}
    for key,kind in {'delivery_snapshot':'TEXT','delivery_fee':'INTEGER','items_total':'INTEGER','delivery_quote_key':'TEXT'}.items():
        if key not in columns:db.execute(f'ALTER TABLE orders ADD COLUMN {key} {kind}')
    db.execute('CREATE UNIQUE INDEX IF NOT EXISTS order_delivery_quote ON orders(delivery_quote_key)')
    # Legacy orders remain NULL: no invented historical fee or area.


def resolve(db,user_id,values):
    choice=values.get('address_choice','')
    if choice.startswith('saved:'):
        try:aid=int(choice.split(':')[1])
        except ValueError:raise ValueError('Saqlangan manzilni tanlang.')
        row=db.execute('SELECT * FROM addresses WHERE id=? AND user_id=?',(aid,user_id)).fetchone()
        if not row:raise ValueError('Manzil topilmadi yoki sizga tegishli emas.')
        region=row['region'].strip()
        address=', '.join(str(row[k]).strip() for k in ('region','district','street','postal_code','landmark') if row[k] and str(row[k]).strip())
    elif choice=='new':
        region=values.get('delivery_region','').strip()
        address=region+', '+values.get('shipping_address','').strip()
    else:raise ValueError('Yetkazish manzilini tanlang.')
    area=next((r for r in db.execute('SELECT * FROM delivery_regions WHERE active=1') if r['name'].strip().casefold()==region.casefold()),None)
    if not area:raise ValueError('Bu hudud uchun yetkazish sozlanmagan. Boshqa manzil tanlang yoki administratorga murojaat qiling.')
    return area,address


def quote(db,user_id,values,entries):
    area,address=resolve(db,user_id,values)
    try:mid=int(values.get('delivery_method',''))
    except ValueError:raise ValueError('Yetkazish usulini tanlang va summani hisoblang.')
    method=db.execute('SELECT * FROM delivery_methods WHERE id=? AND region_id=? AND active=1',(mid,area['id'])).fetchone()
    if not method or method['fee'] is None or not method['eta'].strip():raise ValueError('Bu hududda tanlangan usul yoki uning tarifi/muddati sozlanmagan.')
    subtotal=sum(r['product']['price']*r['quantity'] for r in entries)
    return dict(region_id=area['id'],region=area['name'],region_revision=area['revision'],method_id=mid,method=method['name'],revision=method['revision'],fee=method['fee'],eta=method['eta'],address=address,items_total=subtotal,total=subtotal+method['fee'],items=[[r['variant']['id'],r['quantity'],r['product']['price']] for r in entries])


def checkout_fields(db,user_id,values,entries,session):
    areas=db.execute('SELECT * FROM delivery_regions WHERE active=1 ORDER BY name').fetchall()
    options='<option value="">Hududni tanlang</option>'+''.join(f'<option value="{e(r["name"])}" {"selected" if values.get("delivery_region")==r["name"] else ""}>{e(r["name"])}</option>' for r in areas)
    methods=[];message='';q=None
    try:
        area,_=resolve(db,user_id,values)
        methods=db.execute("SELECT * FROM delivery_methods WHERE region_id=? AND active=1 AND fee IS NOT NULL AND eta!='' ORDER BY name",(area['id'],)).fetchall()
        if not methods:message='Bu hudud uchun tarif va muddati sozlangan yetkazish usuli yo‘q.'
        else:q=quote(db,user_id,values,entries)
    except ValueError as exc:message=str(exc)
    choices='<option value="">Usulni tanlang</option>'+''.join(f'<option value="{r["id"]}" {"selected" if str(r["id"])==values.get("delivery_method") else ""}>{e(r["name"])} — {r["fee"]//100:,} so‘m · {e(r["eta"])}</option>' for r in methods)
    token=''
    if q:
        token=secrets.token_urlsafe(24);quotes=session.setdefault('delivery_quotes',{})
        while len(quotes)>=10:quotes.pop(next(iter(quotes)))
        quotes[token]={'quote':q,'expires':int(time.time())+1800}
    fields=f'<fieldset class="space-y-3"><legend>Yetkazish</legend><label>Yangi manzil hududi<select name="delivery_region" class="form-input">{options}</select></label><p>Saqlangan manzilning hududi serverdan olinadi. Yangi manzil uchun yuqoridagi hududni tanlang. Manzilni o‘zgartirgach usullarni yangilang.</p><button type="submit" name="checkout_action" value="quote" formnovalidate class="btn-secondary">Usullar va summani yangilash</button><label>Yetkazish usuli<select name="delivery_method" class="form-input">{choices}</select></label><p>{e(message)}</p><input type="hidden" name="delivery_quote" value="{token}"></fieldset>'
    return fields,q


def validate_quote(db,user_id,form,entries,session):
    q=quote(db,user_id,form,entries)
    saved=session.get('delivery_quotes',{}).get(form.get('delivery_quote',''))
    if not saved or saved['expires']<time.time() or saved['quote']!=q:raise ValueError('Manzil, savat yoki tarif o‘zgargan. Yangi yakuniy summani tekshirib qayta tasdiqlang.')
    if db.execute('SELECT 1 FROM orders WHERE delivery_quote_key=?',(quote_key(form),)).fetchone():raise ValueError('Bu tasdiq bilan buyurtma avval yaratilgan. Profilingizdagi buyurtmalarni tekshiring.')
    return q


def quote_key(form):
    return hashlib.sha256(form.get('delivery_quote','').encode()).hexdigest()


def order_summary(order):
    if not order['delivery_snapshot']:return '<p>Yetkazish tafsiloti eski buyurtmada alohida qayd etilmagan.</p>'
    q=json.loads(order['delivery_snapshot'])
    return f'<section data-delivery-summary><h2>Yetkazish</h2><p>{e(q["region"])} · {e(q["method"])} · {e(q["eta"])}</p><p>Mahsulotlar: {order["items_total"]//100:,} so‘m</p><p>Yetkazish: {order["delivery_fee"]//100:,} so‘m</p></section>'


def page(h,session,user,db_path):
    from admin_catalog import field
    with sqlite3.connect(db_path) as db:
        db.row_factory=sqlite3.Row
        areas=db.execute('SELECT * FROM delivery_regions ORDER BY name').fetchall()
        methods=db.execute('SELECT * FROM delivery_methods ORDER BY id').fetchall()
    body='<main class="container-page admin-main"><h1>Yetkazish hududlari va usullari</h1><p>Haqiqiy tariflarni faqat tasdiqlangach kiriting. Bo‘sh tarif usulni checkoutdan yashiradi; 0 esa ataylab bepul yetkazishdir. Hudud nomi saqlangan manzildagi hududga aynan mos bo‘lsin (registr farqi hisoblanmaydi). Eski buyurtmalarning narxi o‘zgarmaydi.</p>'
    token=f'<input type="hidden" name="_token" value="{session["csrf"]}">'
    for kind,rows in [('region',areas),('method',methods)]:
        body+=f'<h2>{"Hududlar" if kind=="region" else "Usullar"}</h2>'
        for row in [None]+rows:
            r=dict(row) if row else {}
            body+=f'<details><summary>{e(r.get("name","Yangi hudud" if kind=="region" else "Yangi usul"))}</summary><form class="admin-card grid gap-3" method="post" action="/admin/delivery/{kind}">{token}<input name="id" type="hidden" value="{r.get("id","")}"><input name="revision" type="hidden" value="{r.get("revision",0)}">'+field('name','Nomi',r.get('name',''),required=True)
            if kind=='method':
                options=''.join(f'<option value="{a["id"]}" {"selected" if r.get("region_id")==a["id"] else ""}>{e(a["name"])}</option>' for a in areas)
                body+=f'<label>Hudud<select name="region_id" required>{options}</select></label>'+field('fee','Tarif (butun so‘m); bo‘sh = sozlanmagan',r['fee']//100 if r.get('fee') is not None else '',kind='number')+field('eta','Taxminiy muddat',r.get('eta',''))
            body+=f'<label>Holat<select name="active"><option value="1">Faol</option><option value="0" {"selected" if r.get("active")==0 else ""}>Arxiv</option></select></label>'+field('reason','Sabab',required=True)+'<button class="btn-primary">Saqlash</button></form></details>'
    return h.send_html(h.admin_shell('Yetkazish',body+'</main>',user,session),session)


def save(h,session,user,form,db_path,kind,require,audit):
    with sqlite3.connect(db_path) as db:
        db.row_factory=sqlite3.Row;db.execute('BEGIN IMMEDIATE');require(db,user,'users.manage')
        table='delivery_regions' if kind=='region' else 'delivery_methods'
        name=form.get('name','').strip();reason=form.get('reason','').strip()
        if not 2<=len(name)<=150 or not 1<=len(reason)<=500:raise ValueError('Nom va sababni tekshiring.')
        active=int(form.get('active','1'))
        if active not in (0,1):raise ValueError('Holat noto‘g‘ri.')
        rid=int(form.get('id') or 0);old=db.execute(f'SELECT * FROM {table} WHERE id=?',(rid,)).fetchone()
        if rid and (not old or old['revision']!=int(form.get('revision','-1'))):raise ValueError('Sozlama o‘zgargan; sahifani yangilang.')
        data={'name':name,'active':active,'revision':old['revision']+1 if old else 1}
        if kind=='region':
            if any(r['id']!=rid and r['name'].casefold()==name.casefold() for r in db.execute('SELECT id,name FROM delivery_regions')):raise ValueError('Hudud nomi takrorlangan.')
        else:
            area=int(form.get('region_id','0'));fee=form.get('fee','').strip();eta=form.get('eta','').strip()
            if not db.execute('SELECT 1 FROM delivery_regions WHERE id=?',(area,)).fetchone():raise ValueError('Hudud topilmadi.')
            if fee and (not fee.isascii() or not fee.isdigit() or len(fee)>10):raise ValueError('Tarif manfiy bo‘lmagan butun so‘m bo‘lsin.')
            if len(eta)>200 or (fee and not eta):raise ValueError('Tarif uchun taxminiy muddatni kiriting.')
            data.update(region_id=area,fee=int(fee)*100 if fee else None,eta=eta)
        if old:db.execute(f'UPDATE {table} SET '+','.join(k+'=?' for k in data)+' WHERE id=?',(*data.values(),rid))
        else:rid=db.execute(f'INSERT INTO {table}('+','.join(data)+') VALUES('+','.join('?' for _ in data)+')',tuple(data.values())).lastrowid
        audit(db,user['id'],'delivery.'+kind,kind,rid,dict(old) if old else None,data,reason)
    return h.redirect('/admin/delivery')
