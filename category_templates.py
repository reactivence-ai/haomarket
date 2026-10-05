"""Editable starting schemas, never automatic product values or legal approval."""
TEMPLATES={
 'clothing':('Kiyim',[('material','Material','product'),('rang','Rang','variant'),('olcham','O‘lcham','variant'),('audience','Jins / yosh guruhi','product')]),
 'electronics':('Elektronika',[('brend','Brend','product'),('model','Model','product'),('specification','Texnik xususiyat','product'),('warranty','Kafolat shartlari','product'),('serial','Seriya / IMEI (tegishli bo‘lsa)','variant')]),
 'food':('Oziq-ovqat',[('ingredients','Tarkib','product'),('weight','Vazn / hajm','variant'),('manufacturer','Ishlab chiqaruvchi','product'),('storage','Saqlash sharti','product'),('expiry','Yaroqlilik muddati','product')]),
 'cosmetics':('Kosmetika va maishiy kimyo',[('ingredients','Tarkib','product'),('volume','Hajm','variant'),('usage','Foydalanish','product'),('precautions','Ehtiyot choralari','product')]),
 'toys':('O‘yinchoqlar',[('age','Yosh','product'),('material','Material','product'),('safety','Xavfsizlik ma’lumoti','product')]),
 'household':('Uy-ro‘zg‘or',[('material','Material','product'),('dimensions','O‘lchamlar','variant'),('capacity','Sig‘im','variant'),('contents','Komplekt','product')])}


def apply(db,cid,key):
    import commerce
    if key not in TEMPLATES or not db.execute('SELECT 1 FROM categories WHERE id=?',(cid,)).fetchone():raise ValueError('Blanka yoki kategoriya topilmadi.')
    known={f['key'] for scope in ('product','variant') for f in commerce.fields_for(db,cid,scope)}
    added=[]
    for name,label,scope in TEMPLATES[key][1]:
        if name in known:continue
        db.execute("INSERT INTO category_attributes(category_id,key,label,kind,scope,required,choices) VALUES(?,?,?,'text',?,0,'[]')",(cid,name,label,scope));added.append(name)
    return added
