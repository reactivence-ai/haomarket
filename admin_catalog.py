"""Universal catalogue controls embedded in the existing staff panel."""
import html
import json
import re
import secrets
import sqlite3
import time
import unicodedata
from pathlib import Path
import commerce
from admin_workflow import pagination, query

e=lambda value:html.escape(str(value if value is not None else ''),quote=True)

PRESETS=[('Brend','text','product'),('O‘lcham','text','variant'),('Rang','text','variant'),('Material','text','product'),('Hajm','number','variant'),('Og‘irlik','number','product')]

def attribute_key(label):
    clean=''.join(c for c in unicodedata.normalize('NFKD',label.lower()) if not unicodedata.combining(c))
    clean=re.sub(r"['‘’ʻʼ`]+",'',clean)
    clean=re.sub('[^a-z0-9]+','_',clean).strip('_')[:40]
    if not clean or not clean[0].isalpha():clean='x_'+clean
    return clean


def field(name,label,value='',kind='text',required=False):
    return f'<label>{e(label)}<input class="form-input" name="{e(name)}" type="{kind}" value="{e(value)}" {"required" if required else ""}></label>'


def attr_fields(db,cid,scope,values):
    content=''
    for item in commerce.fields_for(db,cid,scope):
        key=item['key'];value=values.get(key,'');required='required' if item['required'] else ''
        label=item['label']+(' ('+item.get('unit','')+')' if item.get('unit') else '')
        if item['kind'] in ('choice','multichoice'):
            multiple=item['kind']=='multichoice';selected=value.split(', ') if multiple else [value]
            options=('' if multiple else '<option value="">Tanlang</option>')+''.join(f'<option {"selected" if v in selected else ""}>{e(v)}</option>' for v in json.loads(item['choices']))
            content+=f'<label>{e(label)}<select class="form-input" name="attr:{e(key)}" {"multiple size=4" if multiple else ""} {required}>{options}</select></label>'
            if multiple:content+='<small>Bir nechta javob tanlash mumkin. Kompyuterda Ctrl/Cmd bilan, telefonda tanlov oynasidan belgilang.</small>'
        else:content+=field('attr:'+key,label,value,'number' if item['kind']=='number' else 'text',bool(required)).replace('type="number"','type="number" step="any"')
    return content


def attribute_editor(cid,item,token,failed=None):
    values=dict(item) if item else dict(key='',label='',kind='text',scope='product',required=0,choices='[]')
    values['choices']=','.join(json.loads(values['choices']))
    errors={}
    if failed and str(failed['cid'])==str(cid) and failed['values'].get('id','')==str(values.get('id','')):
        values.update(failed['values']);values['required']=failed['values'].get('required')=='1';errors=failed['errors']
    def hint(key):return f'<small role="alert" class="text-red-700">{e(errors[key])}</small>' if key in errors else ''
    def select(key,label,options):
        current=values[key];extra=f'<option selected value="{e(current)}">{e(current) or "Tanlang"}</option>' if current not in dict(options) else ''
        return f'<label>{label}<select class="form-input" name="{key}">{extra}'+''.join(f'<option value="{value}" {"selected" if value==current else ""}>{name}</option>' for value,name in options)+'</select></label>'+hint(key)
    content=f'<form action="/admin/categories/{cid}/attributes" method="post" class="grid gap-3">{token}'
    if item:content+=f'<input type="hidden" name="id" value="{e(values["id"])}">'
    if not item:content+='<label>Tayyor xususiyatdan tanlash<select class="form-input" data-attribute-preset><option value="">O‘zim nomlayman</option>'+''.join(f'<option value="{e(name)}" data-kind="{kind}" data-scope="{scope}">{e(name)}</option>' for name,kind,scope in PRESETS)+'</select></label>'
    content+=hint('_form')+f'<input type="hidden" name="key" value="{e(values["key"])}">'+hint('key')
    content+=field('label','Xususiyat nomi',values['label'],required=True)+'<small>Masalan: Brend. Siz maydonni belgilaysiz; Nike, 42, qora kabi mahsulot qiymatlarini operator kiritadi. Ichki kalit avtomatik yaratiladi.</small>'+hint('label')
    content+=select('kind','Javob turi',[('text','Matn'),('number','Son'),('choice','Bitta javob tanlash'),('multichoice','Bir nechta javob tanlash')])+select('scope','Nimaga tegishli?',[('product','Barcha variantlar uchun umumiy ma’lumot'),('variant','Har bir variant uchun alohida ma’lumot')])
    content+=field('unit','Xususiyat birligi (ixtiyoriy)',values.get('unit',''))+'<small>Masalan: kg, ml, cm. Raqamni operator kiritadi; birlik avtomatik taxmin qilinmaydi.</small>'+hint('unit')
    content+=f'<label><input type="checkbox" name="required" value="1" {"checked" if values["required"] else ""}>Operator to‘ldirishi shart</label>'
    content+=f'<div data-attribute-choices {"hidden" if values["kind"] not in ("choice","multichoice") else ""}>'+field('choices','Ruxsat etilgan javoblar (vergul bilan)',values['choices'])+'<small>Bu ro‘yxatdagi mumkin bo‘lgan javoblar; mahsulot uchun javobni operator tanlaydi.</small>'+hint('choices')+'</div>'
    content+=field('reason','Izoh (ixtiyoriy)',values.get('reason',''))+hint('reason')+f'<button class="btn-secondary">{"Xususiyatni saqlash" if item else "Xususiyat qo‘shish"}</button></form>'
    return f'<details {"open" if errors else ""}><summary>{e(values["label"])} — tahrirlash</summary>{content}</details>' if item else content


def page(h,session,user,path,db_path,attribute_error=None,variant_error=None,media_error=None):
    params=query(h);token=f'<input type="hidden" name="_token" value="{session["csrf"]}">'
    if variant_error:params.update(edit=str(variant_error['pid']),variant_error=variant_error)
    if media_error:params.update(edit=str(media_error['pid']),media_error=media_error)
    content='<main class="container-page admin-main"><script src="/assets/admin-catalog.js" defer></script>'
    with sqlite3.connect(db_path) as db:
        db.row_factory=sqlite3.Row
        cats=db.execute('SELECT * FROM categories ORDER BY name').fetchall()
        if path=='/admin/categories':
            if attribute_error:content+='<p role="alert">Xususiyat saqlanmadi. Quyidagi maydonlarni tekshiring; kiritilgan qiymatlar saqlandi.</p>'
            content+='<h1>Kategoriyalar va xususiyatlar</h1><p>Mahsulot va variant xususiyatlari alohida. Ichki kategoriya ota kategoriya maydonlarini meros oladi.</p>'
            for cat in [None]+cats:
                cid=cat['id'] if cat else '';name=cat['name'] if cat else ''
                options='<option value="">Asosiy kategoriya</option>'+''.join(f'<option value="{c["id"]}" {"selected" if cat and cat["parent_id"]==c["id"] else ""}>{e(c["name"])}</option>' for c in cats if c['id']!=cid)
                content+=f'<details class="mt-6" {"open" if attribute_error and attribute_error["cid"]==cid else ""}><summary>{e(name or "Yangi kategoriya")}</summary><form action="/admin/categories" method="post" class="grid gap-3">{token}<input type="hidden" name="id" value="{cid}">{field("name","Nomi",name,required=True)}<label>Qaysi bo‘lim ichida?<select class="form-input" name="parent_id">{options}</select></label><label>Holat<select name="active" class="form-input"><option value="1">Faol</option><option value="0" {"selected" if cat and not cat["active"] else ""}>Arxiv</option></select></label>{field("reason","Izoh (ixtiyoriy)")}<button class="btn-primary">Saqlash</button></form>'
                if cat:
                    from category_templates import TEMPLATES
                    content+=f'<form action="/admin/categories/{cid}/template" method="post">{token}<label>Blanka namunasi<select name="template">'+''.join(f'<option value="{key}">{value[0]}</option>' for key,value in TEMPLATES.items())+'</select></label><p>Namuna maydonlari ixtiyoriy qo‘shiladi; keraklilarini tahrirlab majburiy qiling. Eski maydon/qiymatlar almashtirilmaydi.</p><button class="btn-secondary">Yetishmagan maydonlarni qo‘shish</button></form>'
                    content+=''.join(attribute_editor(cid,item,token,attribute_error) for item in db.execute('SELECT * FROM category_attributes WHERE category_id=?',(cid,)))
                    content+='<h3>Xususiyatlar</h3><ul>'+''.join(f'<li>{e(f["label"])}: {"Umumiy ma’lumot" if f["scope"]=="product" else "Har bir variant uchun"}; {"operator to‘ldirishi shart" if f["required"] else "ixtiyoriy"}</li>' for f in db.execute('SELECT * FROM category_attributes WHERE category_id=?',(cid,)))+'</ul>'
                    content+=attribute_editor(cid,None,token,attribute_error)
                content+='</details>'
        elif path=='/admin/import':
            content+='<h1>Mahsulot importi</h1><p>200 qatorgacha, nol qoldiq va arxiv holatida. Avval tekshiring, keyin tasdiqlang. SKU takrorlanmaydi.</p><p>CSV ustunlari:</p><pre>name,category_id,sku,price,brand,unit,source,description,attributes,variant_attributes</pre>'
            content+=f'<form action="/admin/import/preview" method="post" class="grid gap-3">{token}<label>CSV matni<textarea class="form-input" name="csv" required rows="12"></textarea></label><button class="btn-primary">Tekshirish va oldindan ko‘rish</button></form>'
            preview=session.get('import_preview')
            if preview:
                content+='<h2>Tekshiruv natijasi</h2>'
                if preview['errors']:content+='<ul role="alert">'+''.join(f'<li>Qator {r["line"]}: {e(r["error"])}</li>' for r in preview['errors'])+'</ul>'
                else:
                    content+='<ul>'+''.join(f'<li>{e(r["name"])} · {e(r["sku"])} · {r["price"]//100:,} so‘m</li>' for r in preview['rows'])+'</ul>'
                    content+=f'<form action="/admin/import/confirm" method="post">{token}<input type="hidden" name="key" value="{preview["key"]}">{field("reason","Izoh (ixtiyoriy)")}<button class="btn-primary">Importni tasdiqlash</button></form>'
        else:
            content+='<h1>Mahsulotlar</h1><p><a href="/admin/import">Ommaviy import</a></p>'
            q=params.get('q','').strip()[:100];state=params.get('active','');category=params.get('category_id','')
            where=' WHERE (p.name LIKE ? OR p.brand LIKE ? OR EXISTS(SELECT 1 FROM product_variants v WHERE v.product_id=p.id AND v.sku LIKE ?))';args=['%'+q+'%']*3
            if state in ('0','1'):where+=' AND p.active=?';args.append(int(state))
            if category.isdigit():where+=' AND p.category_id=?';args.append(int(category))
            count=db.execute('SELECT COUNT(*) FROM catalog_products p'+where,args).fetchone()[0];offset,pager=pagination(params,count)
            category_options='<option value="">Barcha kategoriyalar</option>'+''.join(f'<option value="{c["id"]}" {"selected" if str(c["id"])==category else ""}>{e(c["name"])}</option>' for c in cats)
            if not params.get('edit'):content+=f'<form class="admin-filters" method="get">{field("q","Nom / brend / SKU",q)}<label>Kategoriya<select class="form-input" name="category_id">{category_options}</select></label><label>Holat<select class="form-input" name="active"><option value="">Barchasi</option><option value="1" {"selected" if state=="1" else ""}>Faol</option><option value="0" {"selected" if state=="0" else ""}>Arxiv</option></select></label><button class="btn-primary">Qidirish</button><a class="btn-secondary" href="/admin/products?edit=new">Yangi mahsulot</a></form>'
            products=db.execute('SELECT p.* FROM catalog_products p'+where+' ORDER BY id DESC LIMIT 20 OFFSET ?',[*args,offset]).fetchall()
            products=[commerce.public_product(db,p) for p in products]
            if not params.get('edit'):
                content+=f'<form method="post" action="/admin/products/bulk/preview">{token}<div class="admin-orders">'+''.join(f'<article class="admin-card"><label><input type="checkbox" name="product_{p["id"]}" value="1"> Arxivlash uchun tanlash</label><h2>{e(p["name"])}</h2><p>#{p["id"]} · {e(p["category"])} · {p["price"]//100:,} so‘m · {"Faol" if p["active"] else "Arxiv"}</p><a class="btn-secondary" href="/admin/products?edit={p["id"]}">Tahrirlash</a></article>' for p in products)+'</div><button class="btn-secondary">Arxivlashdan oldin tekshirish</button></form>'+pager
                if not products:content+='<p class="admin-empty">Mahsulot topilmadi.</p>'
            else:content+='<a class="btn-secondary" href="/admin/products">Ro‘yxatga qaytish</a>'
            edit=params.get('edit','')
            if edit:
                product=db.execute('SELECT * FROM catalog_products WHERE id=?',(int(edit),)).fetchone() if edit.isdigit() else None
                if edit!='new' and not product:raise ValueError('Mahsulot topilmadi')
                from catalog_wizard import render
                content+=render(db,product,params,token,cats)
        content+='</main>'
    return h.send_html(h.admin_shell('Katalog boshqaruvi',content,user,session),session,status=422 if attribute_error or variant_error or media_error else 200)


def handle(h,session,user,path,form,db_path,require,audit,sync):
    match=re.fullmatch(r'/admin/categories/(\d+)/attributes',path)
    try:return handle_write(h,session,user,path,form,db_path,require,audit,sync)
    except (ValueError,sqlite3.IntegrityError) as exc:
        media=re.fullmatch(r'/admin/products/(\d+)/images(?:/(\d+))?',path)
        if media:
            values={key:form.get(key,'') for key in ('position','evidence','confirmed','primary')}
            return page(h,session,user,'/admin/products',db_path,media_error={'pid':int(media[1]),'iid':media[2],'values':values,'message':str(exc) if isinstance(exc,ValueError) else 'Surat ma’lumotini saqlab bo‘lmadi.'})
        variant=re.fullmatch(r'/admin/products/(\d+)/variants',path)
        if variant:
            message='Bu SKU boshqa variantda mavjud. Noyob SKU kiriting.' if isinstance(exc,sqlite3.IntegrityError) else str(exc)
            return page(h,session,user,'/admin/products',db_path,variant_error={'pid':int(variant[1]),'values':form,'message':message})
        if not match:raise
        errors=getattr(exc,'errors',{'_form':str(exc)})
        if isinstance(exc,sqlite3.IntegrityError):errors={'key':'Bu kategoriya va doirada bunday kalit mavjud. Boshqa kalit tanlang yoki mavjud xususiyatni tahrirlang.'}
        return page(h,session,user,'/admin/categories',db_path,{'cid':int(match[1]),'values':form,'errors':errors})


class AttributeErrors(ValueError):
    def __init__(self,errors):self.errors=errors;super().__init__('Xususiyat maydonlarini tekshiring')


def handle_write(h,session,user,path,form,db_path,require,audit,sync):
    reason=form.get('reason','').strip() or 'Katalog formasida saqlash'
    permission='categories.manage' if path.startswith('/admin/categories') else 'products.manage'
    upload=None
    if path.endswith('/images') or ('/images/' in path and form.get('image_file')):
        require_read=sqlite3.connect(db_path)
        try:require(require_read,user,permission)
        finally:require_read.close()
        upload=commerce.normalize_image(form.get('image_file',b''))
    with sqlite3.connect(db_path) as db:
        db.execute('BEGIN IMMEDIATE');require(db,user,permission)
        if path=='/admin/categories/banner':
            return h.send_error(410,'Banner selection is automatic')
        if path=='/admin/import/preview':
            text=form.get('csv','');rows,errors=commerce.preview_import(db,text)
            session['import_preview']={'rows':rows,'errors':errors,'text':text,'key':secrets.token_urlsafe(24),'expires':time.time()+900}
            return h.redirect('/admin/import')
        if not 1<=len(reason)<=500:
            if re.fullmatch(r'/admin/categories/\d+/attributes',path):raise AttributeErrors({'reason':'Sababni kiriting (1–500 belgi).'})
            raise ValueError('Sabab majburiy (500 belgigacha)')
        template_match=re.fullmatch(r'/admin/categories/(\d+)/template',path)
        if template_match:
            from category_templates import apply
            cid=int(template_match[1]);added=apply(db,cid,form.get('template',''))
            audit(db,user['id'],'category.template','category',cid,None,{'added':added},reason)
            return h.redirect('/admin/categories')
        if path=='/admin/categories':
            cid=int(form['id']) if form.get('id','').isdigit() else None
            parent=int(form['parent_id']) if form.get('parent_id','').isdigit() else None
            name=form.get('name','').strip();active=int(form.get('active','1'))
            if not 1<=len(name)<=100 or active not in (0,1):raise ValueError('Kategoriya noto‘g‘ri')
            if parent:
                seen={cid};walk=parent
                while walk:
                    if walk in seen:raise ValueError('Kategoriya sikliga ruxsat yo‘q')
                    seen.add(walk);row=db.execute('SELECT parent_id FROM categories WHERE id=?',(walk,)).fetchone()
                    if not row:raise ValueError('Ota kategoriya topilmadi')
                    walk=row[0]
            old=db.execute('SELECT * FROM categories WHERE id=?',(cid,)).fetchone() if cid else None
            if cid and not old:raise ValueError('Kategoriya topilmadi')
            if cid:db.execute('UPDATE categories SET name=?,parent_id=?,active=? WHERE id=?',(name,parent,active,cid))
            else:cid=db.execute('INSERT INTO categories(name,parent_id,active) VALUES(?,?,?)',(name,parent,active)).lastrowid
            commerce.validate_live_attributes(db)
            audit(db,user['id'],'category.save','category',cid,dict(old) if old else None,{'name':name,'parent_id':parent,'active':active},reason)
            return h.redirect('/admin/categories')
        match=re.fullmatch(r'/admin/categories/(\d+)/attributes',path)
        if match:
            cid=int(match[1]);key=form.get('key','').strip();kind=form.get('kind','');scope=form.get('scope','');label=form.get('label','').strip();choices=[s.strip() for s in form.get('choices','').split(',') if s.strip()]
            aid=int(form['id']) if form.get('id','').isdigit() else None
            old=db.execute('SELECT * FROM category_attributes WHERE id=? AND category_id=?',(aid,cid)).fetchone() if aid else None
            if old:
                if key and key!=old['key']:raise AttributeErrors({'key':'Saqlangan qiymatlarni himoyalash uchun ichki kalit o‘zgartirilmaydi. Xususiyat nomini tahrirlang.'})
                key=old['key']
            elif not key:key=attribute_key(label)
            errors={}
            if not db.execute('SELECT 1 FROM categories WHERE id=?',(cid,)).fetchone():errors['_form']='Kategoriya topilmadi. Kategoriyalar ro‘yxatini yangilang.'
            if not re.fullmatch(r'[a-z][a-z0-9_]{0,39}',key):errors['key']='Kalitni kichik lotin harfi bilan boshlang; faqat a–z, 0–9 va _ (1–40 belgi). Misol: brend.'
            if not 1<=len(label)<=100:errors['label']='Xususiyat nomini kiriting (1–100 belgi). Misol: Brend.'
            if kind not in ('text','number','choice','multichoice'):errors['kind']='Matn, Son, Bitta yoki Bir nechta javob turini tanlang.'
            if scope not in ('product','variant'):errors['scope']='Nimaga tegishli maydonidan umumiy yoki variant ma’lumotini tanlang.'
            if len(choices)>50 or (kind in ('choice','multichoice') and not choices):errors['choices']='Tanlov uchun 1–50 ta qiymatni vergul bilan ajratib kiriting.'
            if len(choices)!=len(set(choices)):errors['choices']='Tanlov javoblari takrorlanmasin.'
            unit=form.get('unit',old['unit'] if old else '').strip()
            if len(unit)>40:errors['unit']='Birlik 40 belgidan oshmasin.'
            if db.execute('SELECT 1 FROM category_attributes WHERE category_id=? AND key=? AND scope=? AND id!=?',(cid,key,scope,int(form['id']) if form.get('id','').isdigit() else -1)).fetchone():errors['key']='Bu kategoriya va doirada bunday kalit mavjud. Mavjud xususiyatni tahrirlang yoki boshqa kalit kiriting.'
            for existing_scope in ('product','variant'):
                for existing in commerce.fields_for(db,cid,existing_scope):
                    if old and existing['key']==old['key'] and existing_scope==old['scope']:continue
                    if existing['key']==key or attribute_key(existing['label'])==attribute_key(label):errors.setdefault('label','Bunday xususiyat kategoriya yoki yuqori bo‘limda mavjud. Mavjud maydonni tahrirlang.')
            if errors:raise AttributeErrors(errors)
            aid=int(form['id']) if form.get('id','').isdigit() else None
            old=db.execute('SELECT * FROM category_attributes WHERE id=? AND category_id=?',(aid,cid)).fetchone() if aid else None
            if aid and not old:raise ValueError('Xususiyat topilmadi')
            values=(key,label,kind,scope,int(form.get('required')=='1'),json.dumps(choices,ensure_ascii=False))
            if aid:db.execute('UPDATE category_attributes SET key=?,label=?,kind=?,scope=?,required=?,choices=? WHERE id=?',(*values,aid))
            else:aid=db.execute('INSERT INTO category_attributes(category_id,key,label,kind,scope,required,choices) VALUES(?,?,?,?,?,?,?)',(cid,*values)).lastrowid
            db.execute('UPDATE category_attributes SET unit=? WHERE id=?',(unit,aid))
            commerce.validate_live_attributes(db)
            audit(db,user['id'],'attribute.update' if old else 'attribute.create','attribute',aid,dict(old) if old else None,dict(db.execute('SELECT * FROM category_attributes WHERE id=?',(aid,)).fetchone()),reason)
            return h.redirect('/admin/categories')
        if path=='/admin/import/confirm':
            preview=session.get('import_preview')
            if not preview or preview['expires']<time.time() or form.get('key')!=preview['key'] or preview['errors']:raise ValueError('Import tekshiruvini qayta bajaring')
            key=preview['key'];payload={'text':preview['text'],'reason':reason}
            replay,digest=commerce.operation(db,key,user['id'],'import',payload)
            if replay is not None:return h.redirect('/admin/products')
            rows,errors=commerce.preview_import(db,preview['text'])
            if errors:raise ValueError('Import ma’lumotlari o‘zgargan; qayta tekshiring')
            ids=[]
            for row in rows:
                now=int(time.time())
                pid=db.execute('INSERT INTO catalog_products(name,slug,category,category_id,price,image,active,created_at,updated_at,brand,unit,source,description,attributes_json) VALUES(?,?,?,?,?,?,0,?,?,?,?,?,?,?)',(row['name'],'import-'+secrets.token_hex(12),row['category'],row['category_id'],row['price'],'/assets/photo-pending.svg',now,now,row['brand'],row['unit'],row['source'],row['description'],row['attributes'])).lastrowid
                db.execute('INSERT INTO product_variants(product_id,size,color,stock,reserved,sku,price,label,attributes_json) VALUES(?,?,?,0,0,?,?,?,?)',(pid,'Standart','Asosiy',row['sku'],row['price'],row['sku'],row['variant_attributes']))
                sync(db,pid);ids.append(pid)
                db.execute('UPDATE catalog_products SET revision=1 WHERE id=?',(pid,))
                audit(db,user['id'],'product.import','product',pid,None,{'name':row['name'],'sku':row['sku'],'active':0},reason)
            commerce.finish_operation(db,key,user['id'],'import',digest,json.dumps(ids))
            return h.redirect('/admin/products')
        match=re.fullmatch(r'/admin/products/(\d+)/(variants|images)(?:/(\d+))?',path)
        if not match:raise ValueError('Amal topilmadi')
        pid=int(match[1]);product=db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone()
        if not product:raise ValueError('Mahsulot topilmadi')
        if match[2]=='variants':
            if form.get('active','1') not in ('0','1'):raise ValueError('Sotuv holatini tanlang.')
            if form.get('price') and not re.fullmatch(r'[0-9]+',form['price']):raise ValueError('Narxni butun so‘mda, faqat raqam bilan kiriting.')
            vid=int(form['id']) if form.get('id','').isdigit() else None;sku=form.get('sku','').strip();label=form.get('label','').strip();active=int(form.get('active','1'));price=int(form['price'])*100 if form.get('price') else None
            props=commerce.attributes(db,product['category_id'],'variant',{k[5:]:v for k,v in form.items() if k.startswith('attr:')})
            label=label or ' / '.join(json.loads(props).values()) or 'Standart'
            if not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}',sku) or not 1<=len(label)<=200 or active not in (0,1) or (price is not None and not 100<=price<=10**14):raise ValueError('Variant nomi/SKU/narxi noto‘g‘ri')
            props=commerce.attributes(db,product['category_id'],'variant',{k[5:]:v for k,v in form.items() if k.startswith('attr:')})
            old=db.execute('SELECT * FROM product_variants WHERE id=? AND product_id=?',(vid,pid)).fetchone() if vid else None
            if vid and not old:raise ValueError('Variant topilmadi')
            if old:db.execute('UPDATE product_variants SET sku=?,label=?,price=?,active=?,attributes_json=? WHERE id=?',(sku,label,price,active,props,vid))
            else:vid=db.execute('INSERT INTO product_variants(product_id,size,color,sku,label,price,active,attributes_json) VALUES(?,?,?,?,?,?,?,?)',(pid,'Variant-'+secrets.token_hex(6),'',sku,label,price,active,props)).lastrowid
            barcode=form.get('barcode',old['barcode'] if old else '').strip()
            if barcode and not re.fullmatch(r'[A-Za-z0-9.-]{4,64}',barcode):raise ValueError('Shtrix-kod 4–64 harf/raqamdan iborat bo‘lsin.')
            db.execute('UPDATE product_variants SET barcode=? WHERE id=?',(barcode,vid))
            audit(db,user['id'],'variant.save','variant',vid,dict(old) if old else None,{'sku':sku,'barcode':barcode,'label':label,'price':price,'active':active,'attributes':json.loads(props)},reason)
        elif match[3]:
            iid=int(match[3]);old=db.execute('SELECT * FROM product_images WHERE id=? AND product_id=?',(iid,pid)).fetchone()
            if not old:raise ValueError('Rasm topilmadi')
            if form.get('remove')=='1':
                if product['active']:raise ValueError('Suratni olib tashlashdan oldin mahsulotni qoralamaga o‘tkazing.')
                db.execute('DELETE FROM product_images WHERE id=?',(iid,))
                audit(db,user['id'],'image.remove','image',iid,dict(old),None,reason)
                return h.redirect('/admin/products?edit='+str(pid)+'#photos')
            position=int(form.get('position','0'));confirmed=int(form.get('confirmed')=='1' and upload is None)
            if not 0<=position<=1000:raise ValueError('Rasm tartibi noto‘g‘ri')
            evidence=form.get('evidence',old['evidence']).strip()
            if len(evidence)>500 or (confirmed and len(evidence)<3):raise ValueError('Tasdiq uchun mahsulotga moslik va foydalanish huquqi dalili majburiy')
            image_file=(Path(h.root_path)/old['path'].lstrip('/')).resolve()
            if confirmed and (not image_file.is_relative_to((Path(h.root_path)/'assets').resolve()) or not image_file.is_file()):raise ValueError('Tasdiqlanadigan rasm fayli topilmadi')
            order_before=[list(r) for r in db.execute('SELECT id,position FROM product_images WHERE product_id=? ORDER BY id',(pid,))]
            if form.get('primary')=='1':
                others=db.execute('SELECT id FROM product_images WHERE product_id=? AND id!=? ORDER BY position,id',(pid,iid)).fetchall()
                for index,item in enumerate(others,1):db.execute('UPDATE product_images SET position=? WHERE id=?',(index,item['id']))
                position=0
            when=old['confirmed_at'] if confirmed and old['confirmed'] and evidence==old['evidence'] else int(time.time()) if confirmed else None
            actor=old['confirmed_by'] if when==old['confirmed_at'] else user['id'] if confirmed else None
            new_path=old['path'];replacement=None
            if upload is not None:
                directory=Path(h.root_path)/'assets/products/uploads';directory.mkdir(parents=True,exist_ok=True)
                replacement=directory/(secrets.token_hex(20)+'.webp')
                import responsive_images
                responsive_images.store_upload(h.root_path,replacement,form['image_file'],upload)
                new_path='/assets/products/uploads/'+replacement.name
            try:
                db.execute('UPDATE product_images SET path=?,position=?,confirmed=?,evidence=?,confirmed_at=?,confirmed_by=? WHERE id=?',(new_path,position,confirmed,evidence,when,actor,iid))
                order_after=[list(r) for r in db.execute('SELECT id,position FROM product_images WHERE product_id=? ORDER BY id',(pid,))]
                audit(db,user['id'],'image.confirm','image',iid,{**dict(old),'gallery_order':order_before},{'path':new_path,'position':position,'confirmed':confirmed,'evidence':evidence,'confirmed_by':actor,'confirmed_at':when,'gallery_order':order_after},reason)
                db.commit()
            except Exception:
                if replacement:replacement.unlink(missing_ok=True)
                raise
        else:
            if db.execute('SELECT COUNT(*) FROM product_images WHERE product_id=?',(pid,)).fetchone()[0]>=20:raise ValueError('Mahsulotga 20 tagacha rasm')
            directory=Path(h.root_path)/'assets/products/uploads';directory.mkdir(parents=True,exist_ok=True)
            filename=secrets.token_hex(20)+'.webp';target=directory/filename
            import responsive_images
            responsive_images.store_upload(h.root_path,target,form['image_file'],upload)
            try:
                iid=db.execute('INSERT INTO product_images(product_id,path,position,created_at) VALUES(?,?,?,?)',(pid,'/assets/products/uploads/'+filename,100,int(time.time()))).lastrowid
                audit(db,user['id'],'image.upload','image',iid,None,{'product_id':pid,'confirmed':0},reason)
                db.commit()
            except Exception:
                target.unlink(missing_ok=True);raise
        return h.redirect('/admin/products?edit='+str(pid)+'&step='+('4' if match[2]=='variants' else '3'))
