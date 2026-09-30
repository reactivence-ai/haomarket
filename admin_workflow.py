"""Rendering helpers for the existing admin panel; no independent authentication."""
import html
import sqlite3
import secrets
import time
import commerce
from urllib.parse import parse_qs, urlparse, urlencode


def query(handler):
    return {k:v[-1] for k,v in parse_qs(urlparse(handler.path).query).items()}


def pagination(params, count, per_page=20, page_key='page'):
    try: page=max(1,int(params.get(page_key,'1')))
    except ValueError: page=1
    pages=max(1,(count+per_page-1)//per_page);page=min(page,pages)
    links=[]
    for p,label in ((page-1,'Oldingi'),(page+1,'Keyingi')):
        if 1<=p<=pages:links.append('<a href="?'+html.escape(urlencode({**params,page_key:p}),quote=True)+'">'+label+'</a>')
    return (page-1)*per_page, f'<nav class="admin-pagination" aria-label="Sahifalar">{" · ".join(links)} <span>{page} / {pages} · {count} yozuv</span></nav>'


def workflow(handler, session, user, db_path, actions, labels):
    params=query(handler); view=params.get('view','')
    warehouse=user['role']=='warehouse' or (user['role']=='superadmin' and view=='warehouse')
    title='Ombor' if warehouse else 'Buyurtmalar'
    q=params.get('q','').strip()[:100];status=params.get('status','')
    token=f'<input type="hidden" name="_token" value="{session["csrf"]}">'
    with sqlite3.connect(db_path) as db:
        db.row_factory=sqlite3.Row
        where=' WHERE (number LIKE ? OR customer_name LIKE ?)';args=['%'+q+'%']*2
        if status in labels:where+=' AND status=?';args.append(status)
        elif warehouse:where+=" AND status IN ('warehouse','packing','shipped')"
        count=db.execute('SELECT COUNT(*) FROM orders'+where,args).fetchone()[0]
        offset,pager=pagination(params,count)
        orders=db.execute('SELECT * FROM orders'+where+' ORDER BY created_at DESC,id DESC LIMIT 20 OFFSET ?',[*args,offset]).fetchall()
        options='<option value="">Barcha holatlar</option>'+''.join(f'<option value="{key}" {"selected" if status==key else ""}>{label}</option>' for key,label in labels.items())
        content=f'<main class="container-page admin-main"><h1>{title}</h1><form class="admin-filters" method="get"><input type="hidden" name="view" value="{"warehouse" if warehouse else "operator"}"><label>Qidiruv<input class="form-input" name="q" value="{html.escape(q,quote=True)}" placeholder="Buyurtma yoki xaridor"></label><label>Holat<select name="status" class="form-input">{options}</select></label><button class="btn-primary">Qidirish</button></form><div class="admin-orders">'
        for order in orders:
            payment=db.execute('SELECT status FROM payments WHERE order_id=? ORDER BY id DESC LIMIT 1',(order['id'],)).fetchone()
            permitted=actions(user['role'],order['status'])
            form='<p class="admin-muted">Bu bosqichda amal yo‘q</p>'
            if permitted:
                choices=''.join(f'<option value="{value}">{labels[value]}</option>' for value in permitted)
                form=f'<form class="admin-actions" action="/admin/orders/{order["id"]}/status" method="post">{token}<label>Keyingi holat<select class="form-input" name="status">{choices}</select></label><label>Izoh<input class="form-input" name="note" maxlength="500"></label><button class="btn-primary">Yangilash</button></form>'
            content+=f'<article class="admin-card"><h2><a href="/buyurtma/{html.escape(order["number"],quote=True)}">#{html.escape(order["number"])}</a></h2><p>{html.escape(order["customer_name"])}</p><dl><dt>Summa</dt><dd>{order["total"]//100:,} so‘m</dd><dt>Yetkazish</dt><dd>{labels.get(order["status"],html.escape(order["status"]))}</dd><dt>To‘lov</dt><dd>{html.escape(payment[0] if payment else "pending")}</dd></dl>{form}</article>'
        if not orders:content+='<p class="admin-empty">Tanlangan filtrda buyurtma yo‘q.</p>'
        content+='</div>'+pager
        if warehouse:
            content+='<h2>Variant / SKU qoldig‘i</h2><p>Kirim musbat; tuzatish musbat yoki manfiy o‘zgarish. Rezerv jismoniy qoldiqdan alohida.</p><div class="admin-orders">'
            count=db.execute('SELECT COUNT(*) FROM product_variants v JOIN catalog_products p ON p.id=v.product_id WHERE p.name LIKE ? OR v.sku LIKE ?',('%'+q+'%','%'+q+'%')).fetchone()[0]
            offset,stock_pager=pagination(params,count,page_key='stock_page')
            for item in db.execute('SELECT v.*,p.name FROM product_variants v JOIN catalog_products p ON p.id=v.product_id WHERE p.name LIKE ? OR v.sku LIKE ? ORDER BY p.id,v.id LIMIT 20 OFFSET ?',('%'+q+'%','%'+q+'%',offset)):
                label=html.escape(commerce.variant_label(item));sku=html.escape(item['sku'] or 'LEGACY-'+str(item['id']))
                content+=f'<article class="admin-card"><h3>{html.escape(item["name"])} · {label}</h3><p>SKU: {sku}</p><dl><dt>Jismoniy</dt><dd>{item["stock"]}</dd><dt>Rezerv</dt><dd>{item["reserved"]}</dd><dt>Mavjud</dt><dd>{item["stock"]-item["reserved"]}</dd></dl><form class="admin-actions" action="/admin/variants/{item["id"]}/stock" method="post">{token}<input type="hidden" name="key" value="{secrets.token_urlsafe(24)}"><input type="hidden" name="expected_stock" value="{item["stock"]}"><label>Amal<select class="form-input" name="kind"><option value="receipt">Kirim</option><option value="adjustment">Tuzatish</option></select></label><label>O‘zgarish miqdori<input class="form-input" name="quantity" type="number" required min="-100000" max="100000"></label><label>Sabab<input name="reason" required maxlength="500" class="form-input"></label><button class="btn-primary">Saqlash</button></form></article>'
            content+='</div>'
            movement_where=' WHERE (p.name LIKE ? OR m.reference LIKE ? OR v.sku LIKE ?)'
            movement_args=['%'+q+'%']*3
            movement_join=' FROM inventory_movements m LEFT JOIN catalog_products p ON p.id=m.product_id LEFT JOIN product_variants v ON v.id=m.variant_id'
            movement_count=db.execute('SELECT COUNT(*)'+movement_join+movement_where,movement_args).fetchone()[0]
            movement_offset,movement_pager=pagination(params,movement_count,page_key='movement_page')
            content+=stock_pager+'<h2>Ombor harakatlari</h2>'+movement_pager+'<div class="admin-orders">'
            for move in db.execute('SELECT m.*'+movement_join+movement_where+' ORDER BY m.id DESC LIMIT 20 OFFSET ?',[*movement_args,movement_offset]):
                physical=move['stock_delta'] if move['stock_delta'] is not None else 'eski yozuv'
                reserved=move['reserved_delta'] if move['reserved_delta'] is not None else 'eski yozuv'
                content+=f'<article class="admin-card"><b>Variant #{move["variant_id"]}</b><p>Jismoniy: {physical}; rezerv: {reserved}</p><p>{html.escape(move["reason"])} · {html.escape(move["reference"] or "")} · mas’ul #{move["actor_id"] if move["actor_id"] is not None else "tizim"} · {time.strftime("%Y-%m-%d %H:%M",time.localtime(move["created_at"]))}</p></article>'
            content+='</div>'
        content+='</main>'
    return handler.send_html(handler.admin_shell(title,content,user,session),session)
