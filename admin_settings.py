"""Versioned, non-secret editorial settings in the existing superadmin panel."""
import html
import json
import sqlite3
import time

FIELDS={'catalog_notice':'Katalog uchun tasdiqlangan xabar',
        'delivery_notice':'Yetkazish hududi, narxi va muddati (tasdiqlangan matn)',
        'terms':'Oferta', 'privacy':'Maxfiylik qoidalari', 'returns':'Qaytarish qoidalari',
        'seller_details':'Sotuvchi rekvizitlari va aloqa ma’lumotlari', 'warranty':'Kafolat shartlari'}


def migrate(db):
    db.execute('CREATE TABLE IF NOT EXISTS site_settings(id INTEGER PRIMARY KEY CHECK(id=1),revision INTEGER NOT NULL,values_json TEXT NOT NULL,updated_at INTEGER NOT NULL,actor_id INTEGER)')
    db.execute("INSERT OR IGNORE INTO site_settings VALUES(1,0,'{}',0,NULL)")


def read(db):
    row=db.execute('SELECT revision,values_json FROM site_settings WHERE id=1').fetchone()
    return row[0],json.loads(row[1])


def page(h,session,user,db_path):
    with sqlite3.connect(db_path) as db:revision,values=read(db)
    body='<main class="container-page admin-main"><h1>Tizim matnlari</h1><p>Faqat tasdiqlangan matnni kiriting. Bo‘sh maydon e’lon qilinmaydi. Bu yerda kalit/parol saqlanmaydi; to‘lov provayderini ushbu forma yoqmaydi.</p>'
    body+='<p>Checkout tarifi va mavjud hudud/usullarni <a href="/admin/delivery">Yetkazish boshqaruvi</a> orqali sozlang. Quyidagi yetkazish matni qo‘shimcha izoh bo‘lib, tarifni o‘zgartirmaydi. Noma’lum qiymatni bepul yoki nol deb kiritmang. Savdo shartlarini Oferta, qaytarish tartibini Qaytarish qoidalari maydonida saqlang.</p>'
    body+='<p>Fiskal chek: sozlash talab etiladi. To‘lov tasdig‘i fiskal chek emas; bu panel fiskal integratsiyani yoqmaydi.</p>'
    body+=f'<form method="post" action="/admin/settings" class="grid gap-3"><input type="hidden" name="_token" value="{session["csrf"]}"><input type="hidden" name="revision" value="{revision}">'
    for key,label in FIELDS.items():body+=f'<label>{label}<textarea class="form-input" name="{key}" rows="5" maxlength="10000">{html.escape(values.get(key,""))}</textarea></label>'
    body+='<label>Sabab<input class="form-input" name="reason" required maxlength="500"></label><button class="btn-primary">Tasdiqlangan matnlarni saqlash</button></form></main>'
    return h.send_html(h.admin_shell('Tizim matnlari',body,user,session),session)


def save(h,session,user,form,db_path,require,audit):
    reason=form.get('reason','').strip();revision=int(form.get('revision','-1'))
    values={key:form.get(key,'').strip() for key in FIELDS}
    if not 1<=len(reason)<=500 or any(len(v)>10000 for v in values.values()):raise ValueError('Matn yoki sabab chegarasi noto‘g‘ri')
    with sqlite3.connect(db_path) as db:
        db.execute('BEGIN IMMEDIATE');require(db,user,'users.manage')
        current,before=read(db)
        if current!=revision:raise ValueError('Sozlamalar o‘zgargan; sahifani yangilang')
        db.execute('UPDATE site_settings SET revision=?,values_json=?,updated_at=?,actor_id=? WHERE id=1',(current+1,json.dumps(values,ensure_ascii=False),int(time.time()),user['id']))
        audit(db,user['id'],'settings.update','settings',1,{'revision':current,**before},{'revision':current+1,**values},reason)
    return h.redirect('/admin/settings?saved=1')


def public_text(db_path,key):
    with sqlite3.connect(db_path) as db:_,values=read(db)
    return html.escape(values.get(key,'')).replace('\n','<br>')
