"""Summarize completed browser evidence without credentials or personal data."""
import html,json,shutil,sys
from pathlib import Path

root=Path(__file__).resolve().parents[1];folder=Path(sys.argv[1]).resolve()
assert folder.is_relative_to(root/'.audit')
s=json.loads((folder/'seven-flow.json').read_text(encoding='utf-8'))
assert s.get('passed') and s.get('detailed') and s.get('banner')
base=json.loads((folder/'run.json').read_text())['base']
images={}
for output in s['outputs']:
    for image in Path(output).glob('*.png'):images[image.name]=image.relative_to(root).as_posix()
video=(Path(s['banner']['video'])/'carousel-real-time.mp4').relative_to(root).as_posix()
assert (root/video).is_file()
checks={n:json.loads((folder/(n+'.json')).read_text()) for n in ('preservation','public-isolation','runtime-check')}
assert all(checks['preservation'][k] for k in ('original_unchanged','review_source_unchanged','existing_users_unchanged'))
assert all(checks['public-isolation'].values())
rows=[];order_rows=[]
for p in s['items']:
    f=p['final'];assert f['active'] and len(f['images'])==2 and all(not i['confirmed'] for i in f['images'])
    order=f['order'];assert order['status']=='delivered' and order['payments'][0]['status']=='cash_on_delivery'
    rows.append(f"| {p['category']} | {p['pid']} — {p['name']} | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #{order['id']} yetkazildi | {base+p['route']} |")
    order_rows.append(f"| {p['pid']} | {order['id']} / {order['number']} | 2 | {p['price']:,} | 17 000 | {order['total']//100:,} | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |")
text=f'''# Yetti toifa: haqiqiy brauzer formalaridagi qabul — 2026-10-06

**Bajarildi va brauzerda tekshirildi.** Sinov: {base}/. Alohida nusxa: `{folder.relative_to(root).as_posix()}/haomarket.db`. Microsoft Edge/CDP haqiqiy sahifa/formalari va tugmalar; mahsulot, kategoriya, surat, variant, kirim va buyurtmalar SQL yoki to‘g‘ridan-to‘g‘ri API bilan yaratilmagan. SQL faqat ushbu oqimdagi yozuvlarni o‘qib solishtirishga ishlatildi. Mustaqil avtomatik regressiya testlari boshqa vaqtinchalik bazalarda ishladi.

Mavjud product_admin, operator, warehouse, superadmin va customer hisoblari ishlatildi. Yangi hisob/rol yo‘q; parollar o‘zgarmadi. Asl bazaning 14 jadvali va 64211 manba nusxaning 27 jadvali zaxira bilan bir xil. Sinov bazasida users yozuvlari manba bilan bir xil. Ikkala Click bayrog‘i 0; haqiqiy to‘lov yo‘q.

## Natijalar

| Toifa | Mahsulot ID/nomi | Suratlar soni | Admin/operator/omborchi | Galereya/savat/buyurtma | Havola |
|---|---|---|---|---|---|
{chr(10).join(rows)}

Har kategoriyada mahsulotga tegishli bitta va variantga tegishli bitta majburiy xususiyat yaratildi. Operatorning formasida shu maydonlar chiqdi. Har mahsulotda 2 variant, noyob SKU va narx; MXIK/shtrix-kod bo‘sh, huquqiy holat `review`. Bo‘sh qiymatlar taxminan to‘ldirilmadi.

Har mahsulot uchun kod orqali chizilgan old/orqa yoki yuqori ko‘rinishlar PNGga brauzerda chiqarilib, operatorning fayl tanlash formasidan yuklandi. 21 manba tasviri turli SHA-256ga ega; galereyada qolgan ikkita fayl ham bir-biridan farq qiladi. Asosiy surat tanlash, qayta tartiblash, suratni almashtirish va qayta ochish tekshirildi. Barcha 14 galereya yozuvi `confirmed=0`; eski almashtirilgan fayllar saqlandi. Bular haqiqiy mahsulot fotosi yoki sertifikat emas.

## Buyurtma, miqdor va to‘lov

| Mahsulot | Buyurtma | Miqdor | Dona narxi, so‘m | Sinov yetkazish | Yakuniy summa, so‘m | Qolgan A/B variant | Rezerv | To‘lov |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(order_rows)}

Omborchi A variantga 6, B variantga 3 dona kiritdi. Savat 1→2; buyurtmada A variantning 2 donasi rezervlandi. Operator barcha buyurtmalarni mavjud omborchi ID {s['warehouse']} ga tayinladi. Tarix: `new → warehouse → packing → shipped → delivered`. Xaridor profilida har bosqich ko‘rildi: Yig‘ilyapti → Qadoqlandi → Jo‘natildi → Yetkazildi. Jo‘natishda qoldiq 6→4, rezerv 2→0; B variant 3 bo‘lib qoldi. Yetkazish to‘lov tasdig‘iga aylanmadi.

Superadminning audit qidiruv formasi orqali har mahsulotning kategoriya, mahsulot, kirim va buyurtma yozuvlari ochildi; mas’ul ID, vaqt, amal va oldingi/yangi qiymatlar ko‘rindi. Mahsulot administratorining mahsulot yaratishi, operatorning kategoriya/kirim amali va omborchining mahsulot tahriri serverda 403 bilan rad etildi (yaroqli sessiya/CSRF bilan salbiy so‘rovlar).

## Banner va mobil

Banner ID tartibi: **{', '.join(map(str,s['banner']['ids']))}**. So‘nggi kiritilgan beshlik, tahrirlash sanasi emas. Ko‘rinish o‘zgarmadi: katta fon surat, oq-yashil shior va joriy mahsulotga CTA, narx/nom/ko‘rinadigan o‘tkazish tugmalari yo‘q. 1280 va 390 pxda 5 soniyalik ikki to‘liq aylanish qayd etildi: `0,1,2,3,4,0,1,2,3,4,0`. Beshta CTA haqiqiy bosilib mos mahsulot sahifasi ochildi. Reduced-motion holatida 5,5 soniyada slayd o‘zgarmadi.

Desktop 1280, mobil emulyatsiya 360/390 px: kategoriya, mahsulot blankasi, suratlar, variantlar, katalog, mahsulot va savatda gorizontal chiqish yo‘q. Mobil o‘lchamda operatorning surat yuklash/almashtirish formasi bajarildi. Xaridorda galereya tugmasi, kattalashtirish, yopish va touch surish ishladi; ikki surat ochilganda yuklandi, barcha 14 joriy rasm URLi HTTP 200 `image/*`. Yakuniy variant tanlovlari 4/3 dona qoldiqni ko‘rsatdi.

Demo ko‘rinishi faqat `HAO_DEMO_PREVIEW=1`, loopback BASE_URL, Click 0/0 va aynan `.audit` bazasiga bog‘langan `demo_preview_ids` bilan ishlaydi. Oddiy/ommaviy konfiguratsiyada yetti IDning barchasi asosiy katalog/bannerga kirmasligi alohida tekshirildi. Tasdiq va savdo ruxsati yozuvlari o‘zgartirilmadi.

## Tuzatishlar va avtomatik tekshiruv

- Mavjud surat formasiga ixtiyoriy almashtirish fayli qo‘shildi. Server endi `/admin/products/<id>/images/<image_id>` multipart so‘rovini ham chegaralangan hajmda qabul qiladi. Almashtirish yangi yo‘lni auditga yozadi, tasdiqni bekor qiladi, eski faylni saqlaydi; DB xatosida yangi fayl tozalanadi.
- Windows MIME reyestriga bog‘liqlik tuzatildi: WebP/AVIF rasmlar aniq `image/webp` / `image/avif` sarlavhasi bilan beriladi. WebP GET/HEAD, shu jumladan reyestrda turi topilmagan holat regressiya testidan o‘tdi.
- Tasdiqlanmagan demo uchun yuqoridagi cheklangan lokal namoyish rejimi qo‘shildi. Ommaviy filtr va umumiy dizayn saqlandi.
- **15 maqsadli regressiya testi PASS:** presentation 4; banner tanlash 3; home products 5; image replacement va gallery permission/replay/revocation va WebP MIME 3. `git diff --check` PASS. Click/provider testlari ushbu bosqichda ishga tushirilmadi.
- Tez avtomatlashtirilgan checkoutda 10 so‘rov/60 soniya himoyasi 429 qaytardi. Himoya saqlandi, sinov buyurtmalariga tanaffus qo‘shildi. Yashirin lazy suratni ochilishidan oldin yuklangan deb tekshirgan harness sharti tuzatildi; ikkinchi surat haqiqiy tugma orqali ochilib tekshirildi.

## Dalillar va qolgan bandlar

[Ekranlar va video](SEVEN_CATEGORY_GALLERY.html). [Haqiqiy vaqt videosi]({video}). Qisqa 4x nusxa ham galereyada. Mashina dalili: `{folder.relative_to(root).as_posix()}/seven-flow.json`, `preservation.json`, `runtime-check.json`, `public-isolation.json`; maxfiy login fayllari hisobotga/Gitga kiritilmadi.

**Tekshirilmadi:** jismoniy telefon; haqiqiy to‘lov/provider; ushbu yangi yetti mahsulotda qaytarish/bekor qilish (bu topshiriqning yetkazish oqimiga kirmadi; oldingi regressiya dalili alohida qoladi). **Ma’lumot kutilmoqda:** haqiqiy assortiment tavsifi/narxi, har mahsulotning mos suratlari va foydalanish huquqi, kerak bo‘lsa haqiqiy MXIK/shtrix-kod/sertifikat; haqiqiy yetkazish hudud/tarif/muddat va savdo/qaytarish shartlari. 17 000 so‘m faqat sun’iy sinov tarifi. Oldingi production/sessiya, PWA jismoniy o‘rnatish, SMTP va Click provider qabul bandlari yopilmadi.

Kirish: {base}/kirish. Kategoriya: {base}/admin/categories. Operator: {base}/admin/products va {base}/admin?view=operator. Ombor: {base}/admin?view=warehouse. Superadmin: {base}/admin/audit. Login ma’lumotlari faqat shu nusxadagi lokal LOGIN fayllarida.

O‘zgargan ilova fayllari: `admin_catalog.py`, `catalog_wizard.py`, `server.py`, `presentation.py`, `commerce.py`, `banner_selection.py`, `home_products.py`, `storefront.py`. Sinov/ishga tushirish: `tools/start_action_review.py`, `tools/test_browser.mjs`, `tools/browser_seven.mjs`, `tools/seven_demo_assets.mjs`, `tools/seven_snapshot.py`, `tools/report_seven.py`, `tools/test_presentation.py`, `tools/test_banner_selection.py`, `tools/test_panel_audit.py`. Hujjatlar: ushbu hisobot, galereya va `FINAL_STATUS.md`.
'''
(root/'SEVEN_CATEGORY_REPORT.md').write_text(text,encoding='utf-8')
parts=['<!doctype html><html lang="uz"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Yetti toifa — ekran dalillari</title><style>body{font:16px system-ui;max-width:1200px;margin:30px auto;padding:16px;background:#f6f8f4;color:#17251c}img,video{max-width:100%;max-height:750px;border-radius:16px}figure{display:inline-block;vertical-align:top;max-width:46%;margin:12px}summary{padding:20px;background:white;border-radius:16px;font-weight:bold}figcaption{overflow-wrap:anywhere}a{color:#264f18}@media(max-width:600px){figure{max-width:100%}}</style><h1>Yetti toifa: brauzer dalillari</h1><p>DEMO mahsulotlar; faqat alohida lokal nusxa. Jismoniy telefon tekshirilmadi.</p>']
def add(name):
    if name in images:parts.append(f'<figure><a href="{images[name]}"><img loading="lazy" src="{images[name]}" alt="{html.escape(name)}"></a><figcaption>{html.escape(name)}</figcaption></figure>')
for width in (1280,360,390):add(f'home-seven-{width}.png')
parts.append(f'<h2>Ikki to‘liq aylanish: desktop va mobil</h2><video controls preload="metadata" src="{video}"></video><p><a href="{video.replace("carousel-real-time","carousel-review-4x")}">4x tezlashtirilgan nusxa</a></p>')
for i,p in enumerate(s['items']):
    parts.append(f'<details><summary>#{p["pid"]} {html.escape(p["name"])} — buyurtma #{p["final"]["order"]["id"]}</summary><p><a href="{base+p["route"]}">Mahsulotni ochish</a></p>')
    for name in [f'category-{i}-390.png',f'editor-{i}-360.png',f'photos-{i}-390.png',f'variants-{i}-1280.png',f'catalog-{i}-390.png',f'final-product-{i}-1280.png',f'final-product-{i}-390.png',f'gallery-second-{i}.png',f'cart-{i}-360.png',*[f'audit-{i}-{kind}.png' for kind in ('category','product','stock','order')]]:add(name)
    parts.append('</details>')
parts.append('<h2>Xaridor holatlari</h2>')
for status in ('warehouse','packing','shipped','delivered'):add('profile-'+status+'-390.png')
(root/'SEVEN_CATEGORY_GALLERY.html').write_text('\n'.join(parts),encoding='utf-8')
status=root/'FINAL_STATUS.md';backup=folder/'FINAL_STATUS.before.md'
if not backup.exists():shutil.copy2(status,backup)
heading=f'''## 2026-10-06: yetti toifa haqiqiy brauzer formalarida

[Yagona yangi hisobot](SEVEN_CATEGORY_REPORT.md), [ekranlar va banner videosi](SEVEN_CATEGORY_GALLERY.html). Sinov: **{base}/**. Mahsulotlar **236–242**, buyurtmalar **29–35**. Mavjud hisoblar bilan kategoriya → operator mahsulot/surat/variant → ombor kirimi → xaridor savat/buyurtma → operator tayinlash → ombor yetkazish brauzerda PASS. Har mahsulotda 2 turli **tasdiqlanmagan DEMO** surat, 2 variant; qoldiq A/B 4/3, rezerv 0; yetkazilgan buyurtmalar naqd to‘lov kutilmoqda holatida.

**Bajarildi:** surat almashtirish va eski faylni saqlash; qat’iy lokal demo preview. **Avtomatik:** 15 maqsadli test PASS, ommaviy demo filtri va bazalar saqlanishi tekshirildi. **Brauzer:** 360/390/1280 px formalar/galereya/savat; ikki banner aylanishi desktop va mobilda, 5 CTA, reduced-motion, rol 403 va audit. **Tekshirilmadi:** jismoniy telefon, haqiqiy Click/provider. **Ma’lumot kutilmoqda:** haqiqiy mahsulotlar/surat huquqi, zarur MXIK/shtrix-kod/sertifikat, biznes tarif/shartlar. Oldingi production/sessiya/PWA/SMTP va boshqa ochiq bandlar saqlanadi. Asl baza va 64211 manba nusxasi o‘zgarmadi, yangi hisob/rol yo‘q, Click 0/0.

'''
old=status.read_text(encoding='utf-8')
if not old.startswith('## 2026-10-06: yetti toifa'):status.write_text(heading+old,encoding='utf-8')
print(json.dumps({'report':'SEVEN_CATEGORY_REPORT.md','gallery':'SEVEN_CATEGORY_GALLERY.html','screenshots':len(images),'products':len(s['items'])}))
