"""Step rendering inside the existing product endpoint; no separate panel."""
import json
import commerce

STEPS=['Kategoriya','Asosiy ma’lumotlar','Suratlar','Variantlar va narx','Ko‘rib chiqish va saytga joylash']

def readiness(db,p):
    errors=[]
    import presentation
    demo=bool(presentation.preview_images(db,p['id']))
    if p['trade_state'] not in ('allowed','documents') and (not demo or p['trade_state']=='blocked'):errors.append('Savdoga ruxsat tekshiruvini yakunlang.')
    if p['trade_state'] in ('allowed','documents') and not p['trade_evidence'].strip():errors.append('Savdo ruxsati tekshiruvining asosi yoki zarur hujjat dalilini kiriting.')
    if not p['category_id'] or not db.execute('SELECT 1 FROM categories WHERE id=? AND active=1',(p['category_id'],)).fetchone():errors.append('Faol kategoriyani tanlang.')
    if not p['description'].strip():errors.append('Mahsulot tavsifini kiriting.')
    if not demo and not db.execute('SELECT 1 FROM product_images WHERE product_id=? AND confirmed=1',(p['id'],)).fetchone():errors.append('Mahsulotga mos va foydalanish huquqi tasdiqlangan surat kerak.')
    variants=db.execute('SELECT * FROM product_variants WHERE product_id=? AND active=1',(p['id'],)).fetchall()
    if not variants:errors.append('Kamida bitta sotiladigan variantni tayyorlang.')
    for v in variants:
        if not v['sku']:errors.append('Har bir sotiladigan variantga SKU kiriting.')
        if v['price'] is None:errors.append('Har bir sotiladigan variant narxini kiriting.')
        try:commerce.attributes(db,p['category_id'],'variant',json.loads(v['attributes_json']))
        except ValueError as exc:errors.append(str(exc))
    try:commerce.attributes(db,p['category_id'],'product',json.loads(p['attributes_json']))
    except ValueError as exc:errors.append(str(exc))
    return errors


def render(db,product,params,token,cats):
    from product_editor import render as editor
    return editor(db,product,params,token,cats)

def render_section(db,product,params,token,cats):
    from admin_catalog import e,field,attr_fields
    p=dict(product) if product else dict(id=None,name='',category='',brand='',unit='dona',source='',description='',price=100,active=0,category_id=None,attributes_json='{}')
    edit=str(p['id']) if product else 'new'
    step=int(params.get('step','2' if product or params.get('form_category') else '1')) if params.get('step','1').isdigit() else 1
    step=max(1,min(5,step));step=2 if not product and step>2 else step
    cid=int(params['form_category']) if params.get('form_category','').isdigit() else p['category_id']
    route='/admin/products?edit='+edit
    out='<nav class="admin-pagination" aria-label="Mahsulot yaratish bosqichlari">'
    for i,label in enumerate(STEPS,1):
        out+=(f'<a href="{route}&step={i}" {"aria-current=step" if i==step else ""}>{i}. {label}</a>' if product or i<=2 else f'<span>{i}. {label}</span>')
    out+=f'</nav><section class="admin-card"><h2>{step}. {STEPS[step-1]}</h2>'
    action='/admin/products'+('/'+edit if product else '')
    if step==1:
        options='<option value="">Kategoriyani tanlang</option>'+''.join(f'<option value="{c["id"]}" {"selected" if c["id"]==cid else ""}>{e(c["name"])}</option>' for c in cats if c['active'])
        out+=f'<p>Admin tayyorlagan bo‘limni tanlang. Keyingi bosqichda shu bo‘lim maydonlari ochiladi.</p><form method="get"><input type="hidden" name="edit" value="{edit}"><input type="hidden" name="step" value="2"><label>Kategoriya<select class="form-input" name="form_category" required onchange="this.form.requestSubmit()">{options}</select></label><button class="btn-primary">Davom etish</button></form>'
    elif step==2:
        if not cid and not product:return out+'<p>Avval kategoriyani tanlang.</p><a href="'+route+'&step=1">Kategoriyaga qaytish</a></section>'
        out+=f'<form action="{action}" method="post" class="grid gap-3">{token}<input type="hidden" name="wizard" value="1"><input type="hidden" name="category_id" value="{cid or ""}"><input type="hidden" name="active" value="{p["active"] if product else 0}">'
        fields=[('name','Mahsulot nomi'),('unit','O‘lchov birligi'),('source','Manba / yetkazib beruvchi')]
        # A schema-defined brand has one operator input, not two competing values.
        if not any(f['key'] in ('brend','brand') for f in commerce.fields_for(db,cid,'product')):fields.insert(1,('brand','Brend'))
        if product and not cid:fields.append(('category','Saqlangan eski kategoriya'))
        for key,label in fields:out+=field(key,label,p[key],required=key in ('name','unit'))
        out+=f'<label>Tavsif<textarea class="form-input" name="description" required>{e(p["description"])}</textarea></label>'+attr_fields(db,cid,'product',json.loads(p['attributes_json']))
        out+=f'<input type="hidden" name="price" value="{p["price"]//100}"><p>Narxni “Variantlar va narx” bosqichida kiritasiz. Yangi kartochka avval qoralama sifatida saqlanadi.</p><button class="btn-primary">Saqlash va suratlarga o‘tish</button></form>'
    elif step==3:
        out+='<p>Mahsulotning haqiqiy suratini yuklang. Demo avtomatik tasdiqlanmaydi; manba va foydalanish huquqini qayd eting.</p>'
        failed=params.get('media_error')
        if failed:out+='<p role="alert" data-media-error>Surat saqlanmadi: '+e(failed['message'])+' Tartib va manba qaydi formada saqlandi. Yuklash uchun to‘g‘ri rasm faylini qayta tanlang.</p>'
        photos=db.execute('SELECT * FROM product_images WHERE product_id=? ORDER BY position,id',(p['id'],)).fetchall()
        if not any(img['confirmed'] for img in photos):out+='<p role="status" class="admin-card">Surat kerak: mahsulotga mos rasm va foydalanish huquqini tekshiring. Saqlangan eski yoki namuna rasm avtomatik tasdiqlanmaydi.</p>'
        primary=next((img['id'] for img in photos if img['confirmed']),None)
        for img in photos:
            if img['id']==primary:out+='<p><strong>Asosiy surat</strong></p>'
            retry=bool(failed and str(img['id'])==failed['iid'])
            if retry:img={**dict(img),**{k:failed['values'][k] for k in ('position','evidence')},'confirmed':failed['values']['confirmed']=='1'}
            out+=f'<article class="admin-card"><img src="{e(img["path"])}" alt="Surat ko‘rinishi" width="160" height="160"><form method="post" enctype="multipart/form-data" action="/admin/products/{edit}/images/{img["id"]}">{token}<label>Suratni almashtirish (ixtiyoriy)<input type="file" name="image_file" accept="image/png,image/jpeg,image/webp"></label><small>Almashtirilganda tasdiq bekor qilinadi; eski fayl saqlanadi.</small>{field("position","Tartib",img["position"],"number")}{field("evidence","Manba va foydalanish huquqi",img["evidence"])}<label><input type="checkbox" name="confirmed" value="1" {"checked" if img["confirmed"] else ""}>Mosligi va foydalanish huquqi tasdiqlangan</label><label><input type="checkbox" name="primary" value="1" {"checked" if retry and failed['values']['primary']=='1' else ""}>Asosiy surat</label><button class="btn-secondary">Suratni saqlash</button></form></article>'
            if not p['active']:out+=f'<form method="post" action="/admin/products/{edit}/images/{img["id"]}">{token}<button class="btn-secondary" name="remove" value="1">Galereyadan olib tashlash</button><small>Fayl va amallar tarixi saqlanadi.</small></form>'
        out+=f'<form action="/admin/products/{edit}/images" method="post" enctype="multipart/form-data">{token}<label>JPEG / PNG / WebP, 8 MB gacha<input name="image_file" type="file" accept="image/jpeg,image/png,image/webp" required></label><button class="btn-primary">Surat yuklash</button></form><a class="btn-secondary" href="{route}&step=4">Variantlar va narxga o‘tish</a>'
    elif step==4:
        out+='<p>Rang, o‘lcham va boshqa farqlarni har bir variantda kiriting. Har variantga noyob SKU va narx bering. Qoldiqni omborchi kiritadi.</p>'
        variants=db.execute('SELECT * FROM product_variants WHERE product_id=? ORDER BY id',(p['id'],)).fetchall()
        failed=params.get('variant_error')
        if failed:out+='<p role="alert">Variant saqlanmadi: '+e(failed['message'])+' Kiritilgan qiymatlar saqlandi.</p>'
        for v in variants+[None]:
            retry=bool(failed and str(v['id'] if v else '')==failed['values'].get('id',''))
            if retry:
                values=failed['values'];v={**(dict(v) if v else {'id':'','size':'','color':''}),**values,'attributes_json':json.dumps({k[5:]:val for k,val in values.items() if k.startswith('attr:')})}
                v['price']=int(values['price'])*100 if values.get('price','').isdigit() else None
                v['active']=values.get('active')=='1'
            out+=f'<details {"open" if retry or len(variants)==1 and v else ""}><summary>{e(commerce.variant_label(v) if v else "Yangi variant qo‘shish")}</summary><form method="post" action="/admin/products/{edit}/variants" class="grid gap-3">{token}<input type="hidden" name="id" value="{v["id"] if v else ""}">'
            out+=field('sku','SKU',v['sku'] or '' if v else '',required=True)+field('label','Variant nomi (ixtiyoriy)',v['label'] if v else '')
            out+='<small>SKU — shu variantning ichki kodi. Masalan: FUTBOLKA-QORA-42. Har variant kodi boshqa bo‘lsin.</small>'
            out+=field('barcode','Shtrix-kod (SKU va MXIKdan alohida)',v['barcode'] if v else '')
            out+='<small>Shtrix-kod — mahsulot qutisi yoki yorlig‘idagi kod. Bo‘lmasa bo‘sh qoldiring; SKU yoki MXIKni uning o‘rniga ko‘chirmang.</small>'
            price_value=failed['values'].get('price','') if retry else v['price']//100 if v and v['price'] is not None else ''
            out+=attr_fields(db,cid,'variant',json.loads(v['attributes_json']) if v else {})+field('price','Narx (so‘m)',price_value,kind='text' if retry and price_value and not str(price_value).isdigit() else 'number',required=True)
            out+=f'<label>Sotuv holati<select name="active"><option value="1">Sotiladi</option><option value="0" {"selected" if v and not v["active"] else ""}>Arxiv</option></select></label><button class="btn-primary">Variantni saqlash</button></form></details>'
        out+=f'<a class="btn-secondary" href="{route}&step=5">Kartochkani ko‘rib chiqish</a>'
    else:
        errors=readiness(db,p)
        out+=f'<h3>{e(p["name"])}</h3><p>{e(p["description"])}</p><p>Holat: {"Saytda" if p["active"] else "Qoralama / arxiv"}</p>'
        for f in commerce.fields_for(db,cid,'product'):out+=f'<p>{e(f["label"])}: {e(json.loads(p["attributes_json"]).get(f["key"],""))}</p>'
        for photo in db.execute('SELECT path FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id',(p['id'],)):out+=f'<img src="{e(photo[0])}" alt="Tasdiqlangan surat" width="120" height="120">'
        for v in db.execute('SELECT * FROM product_variants WHERE product_id=?',(p['id'],)):out+=f'<p>{e(commerce.variant_label(v))} · SKU {e(v["sku"])} · {(v["price"] if v["price"] is not None else p["price"])//100:,} so‘m · {"Sotiladi" if v["active"] else "Arxiv"}</p>'
        if errors:out+='<ul role="alert">'+''.join('<li>'+e(error)+'</li>' for error in errors)+'</ul>'
        out+=f'<form method="post" action="{action}">{token}<input type="hidden" name="publish" value="1"><input type="hidden" name="active" value="1"><button class="btn-primary" {"disabled" if errors else ""}>Saytga joylash</button></form>'
        if p['active']:out+=f'<a href="/mahsulot/{e(p["slug"])}-{edit}">Saytdagi kartochkani ochish</a><form method="post" action="{action}">{token}<input type="hidden" name="active" value="0"><button class="btn-secondary">Arxivlash</button></form>'
    return out+'</section>'
