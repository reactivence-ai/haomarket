"""Explicit, audited home banner choices inside the existing category admin."""
import html
import sqlite3
import time
import commerce
import presentation

def migrate(db):
    db.execute('''CREATE TABLE IF NOT EXISTS home_banner(product_id INTEGER PRIMARY KEY REFERENCES catalog_products(id),position INTEGER NOT NULL,updated_by INTEGER NOT NULL REFERENCES users(id),updated_at INTEGER NOT NULL)''')

def eligible(db,p):
    if not p['active'] or str(p['id']) in presentation.test_ids(db):return False
    photo=db.execute('SELECT path,evidence,confirmed_by FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id LIMIT 1',(p['id'],)).fetchone()
    return bool(photo and photo[0].startswith('/assets/products/uploads/') and photo[1].strip() and photo[2] and presentation.image_exists(photo[0]) and p['image']==photo[0] and not p.get('presentation_image'))

def selected(db,rows):
    try:order={r[0]:r[1] for r in db.execute('SELECT product_id,position FROM home_banner')}
    except sqlite3.OperationalError:return []
    return sorted([p for p in rows if p['id'] in order and eligible(db,p)],key=lambda p:(order[p['id']],p['id']))

def render(db,token):
    chosen=dict(db.execute('SELECT product_id,position FROM home_banner'))
    rows=[commerce.public_product(db,r) for r in db.execute('SELECT * FROM catalog_products ORDER BY name')]
    rows=[p for p in rows if (p['active'] and str(p['id']) not in presentation.test_ids(db)) or p['id'] in chosen]
    out='<details class="admin-card" id="home-banner"><summary>Bosh sahifa banneri — mahsulotlarni tanlash</summary><p>Faqat tanlangan faol mahsulotlar chiqadi. Operator yuklagan, mosligi va foydalanish huquqi tasdiqlangan surat kerak. Demo va sinov mahsulotlari chiqarilmaydi. Kichik tartib raqami avval chiqadi; bir xil bo‘lsa ID bo‘yicha.</p><form action="/admin/categories/banner" method="post">'+token
    for p in rows:
        pid=p['id'];ok=eligible(db,p)
        out+=f'<div class="admin-card"><label><input type="checkbox" name="banner_{pid}" value="1" {"checked" if pid in chosen else ""} {"disabled" if not ok else ""}> #{pid} {html.escape(p["name"])}</label><label>Tartib<input class="form-input" type="number" name="position_{pid}" min="0" max="9999" value="{chosen.get(pid,0)}"></label>'
        if not ok:out+='<p>Bannerga tayyor emas: faol mahsulot va huquqi tasdiqlangan yuklangan surat talab qilinadi. Oldingi tanlov saqlashda chiqariladi.</p>'
        out+='</div>'
    return out+'<button class="btn-primary">Banner tanlovini saqlash</button></form></details>'

def save(db,form,actor,audit):
    db.row_factory=sqlite3.Row
    ids=[int(k[7:]) for k,v in form.items() if k.startswith('banner_') and k[7:].isdigit() and v=='1']
    if len(ids)>20:raise ValueError('Banner uchun ko‘pi bilan 20 mahsulot tanlang.')
    desired={}
    for pid in ids:
        row=db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone()
        if not row or not eligible(db,commerce.public_product(db,row)):raise ValueError('Tanlangan mahsulot bannerga tayyor emas: faolligi, surati va huquq tasdig‘ini tekshiring.')
        position=form.get('position_'+str(pid),'0')
        if not position.isdigit() or not 0<=int(position)<=9999:raise ValueError('Tartib 0 dan 9999 gacha butun son bo‘lsin.')
        desired[str(pid)]=int(position)
    previous={str(r[0]):r[1] for r in db.execute('SELECT product_id,position FROM home_banner')}
    if previous==desired:return
    db.execute('DELETE FROM home_banner')
    db.executemany('INSERT INTO home_banner VALUES(?,?,?,?)',[(int(pid),pos,actor,int(time.time())) for pid,pos in desired.items()])
    audit(db,actor,'banner.selection','home_banner','home',previous,desired,'Admin banner tanlovini saqladi')
