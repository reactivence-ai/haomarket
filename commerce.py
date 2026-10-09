"""Universal catalogue and stock domain operations; callers own transactions and permissions."""
import csv
import hashlib
import io
import json
import math
import re
import secrets
import sqlite3
import time
from pathlib import Path


def migrate(db):
    db.execute('CREATE TABLE IF NOT EXISTS warehouse_tasks(order_id INTEGER PRIMARY KEY REFERENCES orders(id),assigned_by INTEGER REFERENCES users(id),assigned_to INTEGER REFERENCES users(id),created_at INTEGER NOT NULL,updated_at INTEGER NOT NULL)')
    # Historical handoffs gain one queue record, with no invented employee or time.
    db.execute("INSERT OR IGNORE INTO warehouse_tasks(order_id,created_at,updated_at) SELECT id,updated_at,updated_at FROM orders WHERE status IN ('warehouse','packing','shipped','delivered')")
    additions={
        'catalog_products':{'category_id':'INTEGER','brand':"TEXT NOT NULL DEFAULT ''",'unit':"TEXT NOT NULL DEFAULT 'dona'",'attributes_json':"TEXT NOT NULL DEFAULT '{}'",'revision':'INTEGER NOT NULL DEFAULT 0','mxik':"TEXT NOT NULL DEFAULT ''",'mxik_name':"TEXT NOT NULL DEFAULT ''",'mxik_unit':"TEXT NOT NULL DEFAULT ''",'mxik_source':"TEXT NOT NULL DEFAULT ''",'mxik_status':"TEXT NOT NULL DEFAULT 'unverified'",'trade_state':"TEXT NOT NULL DEFAULT 'review'",'trade_evidence':"TEXT NOT NULL DEFAULT ''",'tax_rate':"TEXT NOT NULL DEFAULT ''"},
        'product_variants':{'sku':'TEXT','price':'INTEGER','active':'INTEGER NOT NULL DEFAULT 1','label':"TEXT NOT NULL DEFAULT ''",'attributes_json':"TEXT NOT NULL DEFAULT '{}'",'barcode':"TEXT NOT NULL DEFAULT ''"},
        'order_items':{'codes_json':"TEXT NOT NULL DEFAULT '{}'",'sku':'TEXT','attributes_json':"TEXT NOT NULL DEFAULT '{}'",'variant_label':"TEXT NOT NULL DEFAULT ''"},
        'payments':{'paid_at':'INTEGER'},
        'orders':{'fiscal_status':"TEXT NOT NULL DEFAULT 'not_configured'"},
        'inventory_movements':{'stock_delta':'INTEGER','reserved_delta':'INTEGER','operation_key':'TEXT'},
    }
    for table,columns in additions.items():
        existing={r[1] for r in db.execute('PRAGMA table_info('+table+')')}
        for name,definition in columns.items():
            if name not in existing:db.execute(f'ALTER TABLE {table} ADD COLUMN {name} {definition}')
    db.execute('CREATE UNIQUE INDEX IF NOT EXISTS variant_sku_unique ON product_variants(sku) WHERE sku IS NOT NULL')
    db.execute('''CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY,name TEXT NOT NULL,parent_id INTEGER REFERENCES categories(id),active INTEGER NOT NULL DEFAULT 1)''')
    db.execute('''CREATE TABLE IF NOT EXISTS category_attributes(id INTEGER PRIMARY KEY,category_id INTEGER NOT NULL REFERENCES categories(id),key TEXT NOT NULL,label TEXT NOT NULL,kind TEXT NOT NULL,scope TEXT NOT NULL,required INTEGER NOT NULL DEFAULT 0,choices TEXT NOT NULL DEFAULT '[]',UNIQUE(category_id,key,scope))''')
    if 'unit' not in {r[1] for r in db.execute('PRAGMA table_info(category_attributes)')}:
        db.execute("ALTER TABLE category_attributes ADD COLUMN unit TEXT NOT NULL DEFAULT ''")
    db.execute('''CREATE TABLE IF NOT EXISTS product_images(id INTEGER PRIMARY KEY,product_id INTEGER NOT NULL,path TEXT NOT NULL,position INTEGER NOT NULL DEFAULT 0,confirmed INTEGER NOT NULL DEFAULT 0,created_at INTEGER NOT NULL)''')
    image_columns={r[1] for r in db.execute('PRAGMA table_info(product_images)')}
    for key,definition in {'evidence':"TEXT NOT NULL DEFAULT ''",'confirmed_by':'INTEGER','confirmed_at':'INTEGER'}.items():
        if key not in image_columns:db.execute(f'ALTER TABLE product_images ADD COLUMN {key} {definition}')
    db.execute('''CREATE TABLE IF NOT EXISTS operation_receipts(key TEXT PRIMARY KEY,actor_id INTEGER NOT NULL,kind TEXT NOT NULL,payload_hash TEXT NOT NULL,result TEXT NOT NULL,created_at INTEGER NOT NULL)''')
    db.execute('''CREATE TABLE IF NOT EXISTS returns(id INTEGER PRIMARY KEY,order_item_id INTEGER NOT NULL,quantity INTEGER NOT NULL,restock INTEGER NOT NULL,reason TEXT NOT NULL,actor_id INTEGER NOT NULL,created_at INTEGER NOT NULL)''')
    db.execute('''CREATE TABLE IF NOT EXISTS payment_events(id INTEGER PRIMARY KEY,payment_id INTEGER NOT NULL,old_status TEXT,new_status TEXT NOT NULL,amount INTEGER NOT NULL,actor_id INTEGER,reference TEXT NOT NULL,created_at INTEGER NOT NULL)''')
    db.execute("CREATE UNIQUE INDEX IF NOT EXISTS payment_refund_once ON payment_events(payment_id,reference) WHERE new_status='refunded'")


def fields_for(db, category_id, scope):
    chain=[];seen=set()
    while category_id:
        if category_id in seen:raise ValueError('Kategoriya daraxtida sikl')
        seen.add(category_id)
        row=db.execute('SELECT id,parent_id FROM categories WHERE id=?',(category_id,)).fetchone()
        if not row:raise ValueError('Kategoriya topilmadi')
        chain.append(row[0]);category_id=row[1]
    fields={}
    for cid in reversed(chain):
        for r in db.execute('SELECT key,label,kind,required,choices,unit FROM category_attributes WHERE category_id=? AND scope=?',(cid,scope)):
            fields[r[0]]=dict(zip(('key','label','kind','required','choices','unit'),r))
    return list(fields.values())


def attributes(db, category_id, scope, values, partial=False):
    if not isinstance(values,dict) or len(values)>40:raise ValueError('Xususiyatlar noto‘g‘ri')
    schema=fields_for(db,category_id,scope);known={f['key'] for f in schema}
    if set(values)-known:raise ValueError('Kategoriya uchun noma’lum xususiyat')
    result={}
    for field in schema:
        value=str(values.get(field['key'],'')).strip()
        if not value:
            if field['required'] and not partial:raise ValueError(field['label']+' majburiy')
            continue
        if len(value)>300:raise ValueError('Xususiyat juda uzun')
        if field['kind']=='number':
            try:number=float(value)
            except ValueError:raise ValueError(field['label']+' son bo‘lishi kerak')
            if not math.isfinite(number):raise ValueError('Cheksiz son qabul qilinmaydi')
        if field['kind']=='choice' and value not in json.loads(field['choices']):raise ValueError(field['label']+' tanlovi noto‘g‘ri')
        if field['kind']=='multichoice':
            selected=[v.strip() for v in value.split(',') if v.strip()]
            allowed=json.loads(field['choices'])
            if not selected or len(selected)!=len(set(selected)) or any(v not in allowed for v in selected):raise ValueError(field['label']+' tanlovlari noto‘g‘ri')
            value=', '.join(v for v in allowed if v in selected)
        result[field['key']]=value
    return json.dumps(result,ensure_ascii=False,sort_keys=True)


def ensure_category_change(db,old,cid):
    """Reject destructive remapping; never silently discard persisted properties."""
    if not old or old['category_id']==cid:return
    pairs=[('product',old['attributes_json'])]+[('variant',r[0]) for r in db.execute('SELECT attributes_json FROM product_variants WHERE product_id=?',(old['id'],))]
    for scope,raw in pairs:
        try:attributes(db,cid,scope,json.loads(raw or '{}'),partial=True)
        except ValueError as exc:raise ValueError('Kategoriya almashtirilmadi: eski mahsulot yoki variant xususiyatlari yangi bo‘limga mos emas. Eski qiymatlar saqlandi. Avval ularni tekshiring. '+str(exc))


def variant_label(row):
    row=dict(row)
    values=list(json.loads(row.get('attributes_json') or '{}').values());label=row.get('label') or ''
    detail=' / '.join(v for v in values if v not in label)
    return ' · '.join(v for v in (label,detail) if v) or f"{row['size']} / {row['color']}"


def validate_live_attributes(db):
    """Schema changes must not silently invalidate products that remain on sale."""
    for product in db.execute('SELECT id,category_id,attributes_json FROM catalog_products WHERE active=1 AND category_id IS NOT NULL').fetchall():
        attributes(db,product['category_id'],'product',json.loads(product['attributes_json']))
        for variant in db.execute('SELECT attributes_json FROM product_variants WHERE product_id=? AND active=1',(product['id'],)):
            attributes(db,product['category_id'],'variant',json.loads(variant['attributes_json']))


def price_for(product,variant):
    return variant['price'] if variant['price'] is not None else product.get('base_price',product['price'])


def public_product(db, row):
    p=dict(row)
    if p['category_id']:
        category=db.execute('SELECT name FROM categories WHERE id=?',(p['category_id'],)).fetchone()
        if category:p['category']=category[0]
    p['base_price']=p['price']
    minimum=db.execute('SELECT MIN(COALESCE(price,?)) FROM product_variants WHERE product_id=? AND active=1',(p['price'],p['id'])).fetchone()[0]
    if minimum is not None:p['price']=minimum
    p['available']=db.execute('SELECT COALESCE(SUM(stock-reserved),0) FROM product_variants WHERE product_id=? AND active=1',(p['id'],)).fetchone()[0]
    photo=db.execute('SELECT path FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id LIMIT 1',(p['id'],)).fetchone()
    import presentation
    preview=presentation.media(db,p) if not photo else None
    p['presentation_image']=bool(preview)
    p['image']=photo[0] if photo else preview or '/assets/photo-pending.svg'
    if not presentation.image_exists(p['image']):
        p['image']='/assets/photo-pending.svg';p['presentation_image']=False
    demo=presentation.preview_images(db,p['id'])
    p['demo_preview']=bool(demo)
    if demo:p['image']=demo[0]['path'];p['presentation_image']=False
    return p


def operation(db,key,actor,kind,payload):
    if not re.fullmatch(r'[A-Za-z0-9_-]{16,100}',key):raise ValueError('Amal kaliti noto‘g‘ri; sahifani yangilang')
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    old=db.execute('SELECT actor_id,kind,payload_hash,result FROM operation_receipts WHERE key=?',(key,)).fetchone()
    if old:
        if old[:3]!=(actor,kind,digest):raise ValueError('Amal kaliti boshqa so‘rov uchun ishlatilgan')
        return old[3],digest
    return None,digest


def finish_operation(db,key,actor,kind,digest,result):
    db.execute('INSERT INTO operation_receipts VALUES(?,?,?,?,?,?)',(key,actor,kind,digest,str(result),int(time.time())))


def normalize_image(data):
    from PIL import Image, UnidentifiedImageError
    import warnings
    if not data or len(data)>8*1024*1024:raise ValueError('Rasm 8 MB dan oshmasin')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error',Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as image:
                if image.format not in ('JPEG','PNG','WEBP') or getattr(image,'n_frames',1)!=1 or image.width*image.height>20_000_000:raise ValueError('Faqat JPEG/PNG/WebP, 20 MP gacha')
                import responsive_images
                image.load();image=responsive_images.oriented(image);image.thumbnail((2000,2000))
                output=io.BytesIO();image.save(output,format='WEBP',quality=88)
                return output.getvalue()
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError,Image.DecompressionBombWarning):raise ValueError('Rasm fayli buzilgan yoki ruxsat etilmagan')


def preview_import(db,text):
    if len(text.encode())>100000:raise ValueError('Import 100 KB dan oshmasin')
    reader=csv.DictReader(io.StringIO(text));required={'name','category_id','sku','price','brand','unit','source','description','attributes','variant_attributes'}
    if not reader.fieldnames or set(reader.fieldnames)!=required or len(reader.fieldnames)!=len(required):raise ValueError('CSV ustunlari: '+','.join(sorted(required)))
    rows=[];errors=[];seen=set()
    for line,row in enumerate(reader,2):
        if line>201:raise ValueError('Bir importda 200 qatorgacha')
        try:
            if None in row or any(v is None for v in row.values()):raise ValueError('Ustunlar yetishmaydi')
            name=row['name'].strip();cid=int(row['category_id']);price=int(row['price'])*100;sku=row['sku'].strip()
            if not 3<=len(name)<=200 or not 100<=price<=10**14 or not re.fullmatch(r'[A-Za-z0-9_.-]{1,64}',sku):raise ValueError('Nom/SKU/narx noto‘g‘ri')
            if sku in seen or db.execute('SELECT 1 FROM product_variants WHERE sku=?',(sku,)).fetchone():raise ValueError('SKU takrorlangan')
            cat=db.execute('SELECT name FROM categories WHERE id=? AND active=1',(cid,)).fetchone()
            if not cat:raise ValueError('Faol kategoriya topilmadi')
            if not row['unit'].strip() or any(len(row[k])>n for k,n in [('unit',40),('brand',100),('source',300),('description',5000)]):raise ValueError('Matn chegarasi yoki birlik noto‘g‘ri')
            props=attributes(db,cid,'product',json.loads(row['attributes'] or '{}'))
            varprops=attributes(db,cid,'variant',json.loads(row['variant_attributes'] or '{}'))
            rows.append({**row,'name':name,'category_id':cid,'category':cat[0],'sku':sku,'price':price,'attributes':props,'variant_attributes':varprops})
            seen.add(sku)
        except (ValueError,TypeError) as exc:errors.append({'line':line,'error':str(exc)})
    if not rows and not errors:errors.append({'line':1,'error':'Import bo‘sh'})
    return rows,errors


def move_stock(db,actor,vid,kind,quantity,reason,key,expected,audit,sync):
    payload={'variant':vid,'kind':kind,'quantity':quantity,'reason':reason,'expected':expected}
    replay,digest=operation(db,key,actor,'stock',payload)
    if replay is not None:return replay
    row=db.execute('SELECT * FROM product_variants WHERE id=?',(vid,)).fetchone()
    if not row or kind not in ('receipt','adjustment') or not 1<=len(reason)<=500 or quantity==0 or abs(quantity)>100000 or (kind=='receipt' and quantity<0):raise ValueError('Ombor amali noto‘g‘ri')
    if row['stock']!=expected:raise ValueError('Qoldiq o‘zgargan; sahifani yangilang')
    total=row['stock']+quantity
    if not row['reserved']<=total<=100000:raise ValueError('Qoldiq rezervdan past yoki chegaradan yuqori')
    db.execute('UPDATE product_variants SET stock=? WHERE id=?',(total,vid))
    db.execute('INSERT INTO inventory_movements(product_id,variant_id,change_qty,reason,reference,actor_id,created_at,stock_delta,reserved_delta,operation_key) VALUES(?,?,?,?,?,?,?,?,?,?)',(row['product_id'],vid,quantity,kind+': '+reason,'manual',actor,int(time.time()),quantity,0,key))
    sync(db,row['product_id'])
    audit(db,actor,'stock.'+kind,'variant',vid,{'stock':row['stock'],'reserved':row['reserved']},{'stock':total,'reserved':row['reserved']},reason)
    finish_operation(db,key,actor,'stock',digest,total)
    return total


def return_goods(db,actor,item_id,quantity,restock,reason,key,audit,sync):
    payload={'item':item_id,'quantity':quantity,'restock':restock,'reason':reason}
    replay,digest=operation(db,key,actor,'return',payload)
    if replay is not None:return int(replay)
    item=db.execute('SELECT oi.*,o.status,o.number FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE oi.id=?',(item_id,)).fetchone()
    if not item or item['status'] not in ('shipped','delivered') or not 1<=quantity<=100000 or restock not in (0,1) or not 1<=len(reason)<=500:raise ValueError('Qaytarish amali noto‘g‘ri')
    returned=db.execute('SELECT COALESCE(SUM(quantity),0) FROM returns WHERE order_item_id=?',(item_id,)).fetchone()[0]
    if returned+quantity>item['quantity']:raise ValueError('Jo‘natilgan miqdordan ortiq qaytarib bo‘lmaydi')
    row=db.execute('SELECT * FROM product_variants WHERE id=?',(item['variant_id'],)).fetchone()
    if not row:raise ValueError('Tarixiy variant topilmadi')
    if row['stock']+quantity*restock>100000:raise ValueError('Ombor chegarasi oshadi')
    now=int(time.time())
    rid=db.execute('INSERT INTO returns(order_item_id,quantity,restock,reason,actor_id,created_at) VALUES(?,?,?,?,?,?)',(item_id,quantity,restock,reason,actor,now)).lastrowid
    db.execute('UPDATE product_variants SET stock=stock+? WHERE id=?',(quantity*restock,row['id']))
    db.execute('INSERT INTO inventory_movements(product_id,variant_id,change_qty,reason,reference,actor_id,created_at,stock_delta,reserved_delta,operation_key) VALUES(?,?,?,?,?,?,?,?,?,?)',(item['product_id'],row['id'],quantity*restock,'return: '+reason,item['number'],actor,now,quantity*restock,0,key))
    sync(db,item['product_id'])
    audit(db,actor,'stock.return','return',rid,None,payload,reason)
    finish_operation(db,key,actor,'return',digest,rid)
    return rid


def confirm_cash(db,actor,order_id,reason,key,audit):
    replay,digest=operation(db,key,actor,'cash',{'order':order_id,'reason':reason})
    if replay is not None:return
    order=db.execute('SELECT * FROM orders WHERE id=?',(order_id,)).fetchone()
    payment=db.execute('SELECT * FROM payments WHERE order_id=? ORDER BY id DESC LIMIT 1',(order_id,)).fetchone()
    if not order or not payment or payment['provider']!='cash' or payment['status']!='cash_on_delivery' or order['status']!='delivered' or payment['amount']!=order['total'] or not 1<=len(reason)<=500:raise ValueError('Naqd pul faqat yetkazilgan, hali to‘lanmagan buyurtmada tasdiqlanadi')
    now=int(time.time())
    db.execute("UPDATE payments SET status='paid',paid_at=?,updated_at=? WHERE id=?",(now,now,payment['id']))
    db.execute('INSERT INTO payment_events(payment_id,old_status,new_status,amount,actor_id,reference,created_at) VALUES(?,?,?,?,?,?,?)',(payment['id'],payment['status'],'paid',payment['amount'],actor,reason,now))
    audit(db,actor,'payment.cash','payment',payment['id'],{'status':payment['status']},{'status':'paid','amount':payment['amount']},reason)
    finish_operation(db,key,actor,'cash',digest,payment['id'])


def confirm_refund(db,actor,kind,identifier,reason,key,audit):
    replay,digest=operation(db,key,actor,'refund',{'kind':kind,'id':identifier,'reason':reason})
    if replay is not None:return
    if not 1<=len(reason)<=500:raise ValueError('Qaytarilgan pul dalili / sababi majburiy')
    if kind=='return':
        returned=db.execute('SELECT r.*,oi.order_id,oi.unit_price FROM returns r JOIN order_items oi ON oi.id=r.order_item_id WHERE r.id=?',(identifier,)).fetchone()
        if not returned:raise ValueError('Qaytarish topilmadi')
        payment=db.execute("SELECT * FROM payments WHERE order_id=? AND provider='cash' AND status='paid' ORDER BY id DESC LIMIT 1",(returned['order_id'],)).fetchone()
        amount=returned['quantity']*returned['unit_price'];reference='return:'+str(identifier)
    else:
        payment=db.execute("SELECT pay.* FROM payments pay JOIN orders o ON o.id=pay.order_id WHERE pay.id=? AND pay.provider='cash' AND pay.status='refund_pending' AND o.status='cancelled'",(identifier,)).fetchone()
        amount=payment['amount'] if payment else 0;reference='cancel:'+str(identifier)
    if not payment:raise ValueError('Tasdiqlangan naqd to‘lov topilmadi; provayder refundi alohida bajariladi')
    refunded=db.execute("SELECT COALESCE(SUM(amount),0) FROM payment_events WHERE payment_id=? AND new_status='refunded'",(payment['id'],)).fetchone()[0]
    if db.execute("SELECT 1 FROM payment_events WHERE payment_id=? AND new_status='refunded' AND reference=?",(payment['id'],reference)).fetchone() or amount+refunded>payment['amount']:raise ValueError('Qaytarilgan summa takror yoki to‘lovdan ortiq')
    now=int(time.time());status='refunded' if amount+refunded==payment['amount'] else payment['status']
    db.execute('INSERT INTO payment_events(payment_id,old_status,new_status,amount,actor_id,reference,created_at) VALUES(?,?,?,?,?,?,?)',(payment['id'],payment['status'],'refunded',amount,actor,reference,now))
    db.execute('UPDATE payments SET status=?,updated_at=? WHERE id=?',(status,now,payment['id']))
    audit(db,actor,'payment.refund','payment',payment['id'],{'refunded':refunded},{'refunded':refunded+amount,'status':status},reason)
    finish_operation(db,key,actor,'refund',digest,payment['id'])
