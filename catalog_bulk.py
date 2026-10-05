"""Two-step archive, permission recheck and optimistic snapshot; never DELETE."""
import html
import secrets
import sqlite3
import time

def handle(h,session,user,path,form,db_path,require,audit,sync):
    with sqlite3.connect(db_path) as db:
        db.execute('BEGIN IMMEDIATE');require(db,user,'products.manage')
        if path.endswith('/preview'):
            ids=[int(k[8:]) for k in form if k.startswith('product_') and k[8:].isdigit()]
            if not 1<=len(ids)<=20:raise ValueError('1–20 ta mahsulotni tanlang.')
            rows=[dict(db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone()) for pid in ids]
            key=secrets.token_hex(24);session['bulk_archive']={'key':key,'rows':rows,'actor':user['id']}
            body='<main class="container-page admin-main"><h1>Arxivlashni tekshiring</h1><p>Mahsulot katalogdan olinadi. Buyurtma, qoldiq va tarix saqlanadi.</p><ul>'
            body+=''.join('<li>'+html.escape(r['name'])+'</li>' for r in rows)+'</ul>'
            body+=f'<form method="post" action="/admin/products/bulk/confirm"><input type="hidden" name="_token" value="{session["csrf"]}"><input type="hidden" name="key" value="{key}"><label>Arxivlash sababi<input class="form-input" name="reason" required maxlength="500"></label><button class="btn-primary">Tanlanganlarni arxivlash</button></form><a href="/admin/products">Bekor qilish</a></main>'
            return h.send_html(h.admin_shell('Arxivlash',body,user,session),session)
        draft=session.get('bulk_archive');reason=form.get('reason','').strip()
        if not draft or draft['key']!=form.get('key') or draft['actor']!=user['id']:raise ValueError('Tasdiqlash muddati tugagan. Tanlovni qaytadan tekshiring.')
        if not 1<=len(reason)<=500:raise ValueError('Arxivlash sababini kiriting.')
        for old in draft['rows']:
            row=db.execute('SELECT * FROM catalog_products WHERE id=?',(old['id'],)).fetchone()
            if not row or dict(row)!=old:raise ValueError('Mahsulot o‘zgargan. Ro‘yxatni yangilab qaytadan tekshiring.')
        for old in draft['rows']:
            if not old['active']:continue
            db.execute('UPDATE catalog_products SET active=0,revision=revision+1,updated_at=? WHERE id=?',(int(time.time()),old['id']))
            audit(db,user['id'],'product.archive','product',old['id'],old,dict(db.execute('SELECT * FROM catalog_products WHERE id=?',(old['id'],)).fetchone()),reason)
    session.pop('bulk_archive',None);sync()
    return h.redirect('/admin/products?active=0')
