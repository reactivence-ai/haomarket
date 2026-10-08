"""Existing operator panel: partial drafts, explicit publication and code metadata."""
import html
import json
import re
import secrets
import sqlite3
import time
import commerce

CODE_FIELDS=('mxik','mxik_name','mxik_unit','mxik_source','mxik_status','trade_state','trade_evidence','tax_rate')


def render(db,product,params,token,cats):
    from admin_catalog import field,attr_fields,e
    from catalog_wizard import render_section
    p=dict(product) if product else dict(id=None,name='',description='',source='',brand='',unit='dona',price=100,active=0,category_id=None,attributes_json='{}',revision=0,**{k:'' for k in CODE_FIELDS})
    cid=int(params['form_category']) if params.get('form_category','').isdigit() else p['category_id']
    edit=str(p['id']) if product else 'new'
    options='<option value="">Kategoriyani tanlang</option>'+''.join(f'<option value="{c["id"]}" {"selected" if c["id"]==cid else ""}>{e(c["name"])}</option>' for c in cats if c['active'])
    out='<nav class="editor-jumps" aria-label="Mahsulot bo‘limlari"><a href="#basics">Ma’lumotlar</a><a href="#photos">Suratlar</a><a href="#variants">Variantlar</a><a href="#review">Oldindan ko‘rish</a></nav>'
    out+=f'<section class="admin-card" id="basics"><h2>Mahsulot kartochkasi</h2><p>Yetishmagan ma’lumot bilan qoralama saqlanadi. Majburiy maydonlar saytga chiqarishda tekshiriladi.</p><form method="get" data-category-select><input type="hidden" name="edit" value="{edit}"><label>Kategoriya<select class="form-input" name="form_category">{options}</select></label><button class="btn-secondary">Kategoriya maydonlarini ochish</button></form>'
    if not cid and not product:return out+'<p>Avval admin tayyorlagan kategoriyani tanlang.</p></section>'
    if not cid:out+='<p>Eski kartochka uchun admin tayyorlagan kategoriyani tanlang. Mavjud variant va suratlar saqlangan.</p>'
    route='/admin/products'+('/'+edit if product else '')
    out+=f'<form method="post" action="{route}" data-product-editor data-draft="{int(not p["active"])}">{token}<input name="unified" type="hidden" value="1"><input name="revision" type="hidden" value="{p["revision"]}"><input name="category_id" type="hidden" value="{cid}"><input name="draft_key" type="hidden" value="{secrets.token_hex(16)}"><p role="status" data-save-status></p><div role="alert" data-form-errors></div>'
    for k,label in [('name','Mahsulot nomi'),('unit','Sotish birligi'),('source','Manba / yetkazib beruvchi')]:out+=field(k,label,p[k])+f'<small data-error-for="{k}"></small>'
    out+=f'<label>Tavsif<textarea class="form-input" name="description">{e(p["description"])}</textarea></label><small data-error-for="description"></small>'
    props=json.loads(p['attributes_json']);known={f['key'] for f in commerce.fields_for(db,cid,'product')}
    if product and cid!=p['category_id']:
        out+='<p role="status">Kategoriya hali o‘zgarmadi. Mos kelmaydigan eski xususiyatlar bo‘lsa, saqlash rad etiladi; qiymatlar o‘chirilmaydi.</p>'
        if props:out+='<details><summary>Saqlangan oldingi xususiyatlar</summary><dl>'+''.join('<dt>'+e(k)+'</dt><dd>'+e(v)+'</dd>' for k,v in props.items())+'</dl></details>'
    schema_html=attr_fields(db,cid,'product',{k:v for k,v in props.items() if k in known}).replace(' required','')
    for f in commerce.fields_for(db,cid,'product'):
        pattern=r'(<label>.*?name="attr:'+re.escape(f['key'])+r'".*?</label>)'
        schema_html=re.sub(pattern,lambda m:m[1]+f'<small data-error-for="attr:{e(f["key"])}"></small>',schema_html,count=1,flags=re.S)
    out+=schema_html
    out+='<details class="code-fields"><summary>MXIK, soliq va savdo tekshiruvi</summary><p>Ichki ID va SKU — bizning identifikatorlar. MXIK — tasnif kodi, shtrix-kod variantda alohida. Hech biri avtomatik rasmiy tasdiqlanmaydi.</p><a href="https://tasnif.soliq.uz/" target="_blank" rel="noopener">Soliq rasmiy katalogini ochish</a>'
    for k,label in [('mxik','MXIK / IKPU (17 raqam)'),('mxik_name','Rasmiy tasnif nomi'),('mxik_unit','Rasmiy o‘lchov / qadoq birligi'),('mxik_source','Rasmiy katalog havolasi'),('tax_rate','QQS stavkasi (%) — tasdiqlanmasa bo‘sh'),('trade_evidence','Savdo tekshiruvi / hujjat dalili')]:out+=field(k,label,p.get(k,''))+f'<small data-error-for="{k}"></small>'
    for k,label,choices in [('mxik_status','Tasnif tekshiruvi',[('unverified','Tekshirilmagan'),('reviewed','Rasmiy katalogdan qo‘lda solishtirildi')]),('trade_state','Mahsulot savdosi',[('review','Tekshirish kerak'),('allowed','Mas’ul tomonidan ruxsat tekshirildi'),('documents','Qo‘shimcha hujjat bilan'),('blocked','Savdosi cheklangan — chiqarmaslik')])]:
        out+=f'<label>{label}<select name="{k}" class="form-input">'+''.join(f'<option value="{v}" {"selected" if p.get(k)==v else ""}>{n}</option>' for v,n in choices)+'</select></label>'
    out+='</details><div class="editor-actions"><button name="intent" value="draft" class="btn-primary">Qoralamani saqlash</button><button name="intent" value="preview" class="btn-secondary">Oldindan ko‘rish</button><button name="intent" value="publish" class="btn-primary">Saytga chiqarish</button></div></form></section><div class="editor-extras">'
    if product:
        for step,anchor in [(3,'photos'),(4,'variants'),(5,'review')]:
            section=render_section(db,product,{**params,'step':str(step)},token,cats)
            section=re.sub(r'^<nav.*?</nav>','',section,flags=re.S)
            out+=f'<div id="{anchor}">'+section+'</div>'
    else:out+='<p>Qoralama saqlangach shu yerda surat va variant bo‘limlari ochiladi.</p>'
    return out+'</div>'


def save(h,session,user,form,pid,db_path,require,audit,sync):
    errors={};intent=form.get('intent','draft');drafts=session.setdefault('product_drafts',{})
    key=form.get('draft_key','')
    if not pid and key in drafts:pid=drafts[key]
    try:
        with sqlite3.connect(db_path) as db:
            db.row_factory=sqlite3.Row;db.execute('BEGIN IMMEDIATE');require(db,user,'products.manage')
            old=db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone() if pid else None
            if pid and not old:raise ValueError('Mahsulot topilmadi.')
            if old and str(old['revision'])!=form.get('revision'):return h.send_json(409,{'errors':{'_form':'Kartochka boshqa oynada o‘zgardi. Nusxangizni saqlab, sahifani yangilang.'}})
            if form.get('autosave')=='1' and old and old['active']:return h.send_json(409,{'errors':{'_form':'Sotuvdagi kartochkani qo‘lda saqlang.'}})
            cid=int(form.get('category_id') or 0);cat=db.execute('SELECT * FROM categories WHERE id=? AND active=1',(cid,)).fetchone()
            if not cat:errors['category_id']='Faol kategoriyani tanlang.'
            if cat:commerce.ensure_category_change(db,old,cid)
            name=form.get('name','').strip();description=form.get('description','').strip();unit=form.get('unit','').strip()
            if len(name)>200:errors['name']='Nom 200 belgidan oshmasin.'
            if intent=='publish' and len(name)<3:errors['name']='Mahsulot nomini to‘ldiring (kamida 3 belgi).'
            if intent not in ('draft','preview','publish','save'):errors['_form']='Saqlash amalini tanlang.'
            if len(unit)>40:errors['unit']='Birlik 40 belgidan oshmasin.'
            if len(description)>5000:errors['description']='Tavsif 5000 belgidan oshmasin.'
            values={k:form.get(k,'').strip() for k in CODE_FIELDS}
            if values['mxik'] and not re.fullmatch(r'[0-9]{17}',values['mxik']):errors['mxik']='MXIK 17 ta raqamdan iborat bo‘lsin.'
            if values['mxik_status'] not in ('unverified','reviewed'):errors['mxik_status']='Tekshiruv holatini tanlang.'
            if values['trade_state'] not in ('review','allowed','documents','blocked'):errors['trade_state']='Savdo holatini tanlang.'
            if any(len(v)>1000 for v in values.values()):errors['_form']='Kod ma’lumoti 1000 belgidan oshmasin.'
            if values['mxik_status']=='reviewed' and (not values['mxik'] or not values['mxik_name'] or not values['mxik_unit'] or not values['mxik_source'].startswith('https://tasnif.soliq.uz/')):errors['mxik_source']='Kod, rasmiy nom/birlik va tasnif.soliq.uz havolasini kiriting.'
            if values['tax_rate'] and (not re.fullmatch(r'(?:\d{1,2}|100)(\.\d{1,2})?',values['tax_rate']) or float(values['tax_rate'])>100):errors['tax_rate']='Tasdiqlangan 0–100 foiz stavkani kiriting yoki bo‘sh qoldiring.'
            try:props=commerce.attributes(db,cid,'product',{k[5:]:v for k,v in form.items() if k.startswith('attr:')},partial=True) if cat else '{}'
            except ValueError as exc:
                field=next((f for f in commerce.fields_for(db,cid,'product') if str(exc).startswith(f['label'])),None)
                errors['attr:'+field['key'] if field else '_form']=str(exc);props='{}'
            if intent=='publish' and cat:
                for field in commerce.fields_for(db,cid,'product'):
                    if field['required'] and not form.get('attr:'+field['key'],'').strip():errors['attr:'+field['key']]=field['label']+' — to‘ldirish shart.'
            if errors:return h.send_json(422,{'errors':errors})
            now=int(time.time());source=form.get('source','').strip()[:300]
            active=old['active'] if old else 0
            if intent=='draft':active=0
            if old:
                db.execute('UPDATE catalog_products SET name=?,description=?,unit=?,source=?,category=?,category_id=?,attributes_json=?,active=?,revision=revision+1,updated_at=? WHERE id=?',(name or 'Yangi qoralama',description,unit or 'dona',source,cat['name'],cid,props,active,now,pid))
            else:
                pid=db.execute("INSERT INTO catalog_products(name,slug,category,category_id,description,unit,source,price,image,active,attributes_json,revision,created_at,updated_at) VALUES(?,?,?,?,?,?,?,100,'/assets/photo-pending.svg',0,?,1,?,?)",(name or 'Yangi qoralama','mahsulot-'+secrets.token_hex(8),cat['name'],cid,description,unit or 'dona',source,props,now,now)).lastrowid
                db.execute("INSERT INTO product_variants(product_id,size,color,stock,reserved,active) VALUES(?,'Standart','Asosiy',0,0,0)",(pid,))
            db.execute('UPDATE catalog_products SET '+','.join(k+'=?' for k in CODE_FIELDS)+' WHERE id=?',(*values.values(),pid))
            brand=json.loads(props).get('brend',json.loads(props).get('brand',''));db.execute('UPDATE catalog_products SET brand=? WHERE id=?',(brand,pid))
            current=db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone()
            if intent=='publish' or active:
                from catalog_wizard import readiness
                problems=readiness(db,current)
                if problems:raise ValueError(' '.join(problems))
                db.execute('UPDATE catalog_products SET active=1 WHERE id=?',(pid,))
            commerce.validate_live_attributes(db)
            audit(db,user['id'],'product.'+('autosave' if form.get('autosave')=='1' else intent),'product',pid,dict(old) if old else None,dict(db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone()),'Operator mahsulot formasini saqladi')
            revision=current['revision']
        sync()
        if key and len(key)<=100:
            if len(drafts)>30:drafts.clear()
            drafts[key]=pid
        return h.send_json(200,{'id':pid,'revision':revision,'url':'/admin/products?edit='+str(pid),'published':bool(active or intent=='publish')})
    except ValueError as exc:return h.send_json(422,{'errors':{'_form':str(exc)}})
