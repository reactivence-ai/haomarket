# Yetti toifa: haqiqiy brauzer formalaridagi qabul — 2026-10-06

**Bajarildi va brauzerda tekshirildi.** Sinov: http://127.0.0.1:51197/. Alohida nusxa: `.audit/action-browser-20261006-131744/haomarket.db`. Microsoft Edge/CDP haqiqiy sahifa/formalari va tugmalar; mahsulot, kategoriya, surat, variant, kirim va buyurtmalar SQL yoki to‘g‘ridan-to‘g‘ri API bilan yaratilmagan. SQL faqat ushbu oqimdagi yozuvlarni o‘qib solishtirishga ishlatildi. Mustaqil avtomatik regressiya testlari boshqa vaqtinchalik bazalarda ishladi.

Mavjud product_admin, operator, warehouse, superadmin va customer hisoblari ishlatildi. Yangi hisob/rol yo‘q; parollar o‘zgarmadi. Asl bazaning 14 jadvali va 64211 manba nusxaning 27 jadvali zaxira bilan bir xil. Sinov bazasida users yozuvlari manba bilan bir xil. Ikkala Click bayrog‘i 0; haqiqiy to‘lov yo‘q.

## Natijalar

| Toifa | Mahsulot ID/nomi | Suratlar soni | Admin/operator/omborchi | Galereya/savat/buyurtma | Havola |
|---|---|---|---|---|---|
| Kiyim | 236 — DEMO Moviy futbolka | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #29 yetkazildi | http://127.0.0.1:51197/mahsulot/mahsulot-7f25161bf3e3f305-236 |
| Oyoq kiyim | 237 — DEMO Sport krossovkasi | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #30 yetkazildi | http://127.0.0.1:51197/mahsulot/mahsulot-d2cde943db238c8a-237 |
| Elektronika | 238 — DEMO Stol karnayi | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #31 yetkazildi | http://127.0.0.1:51197/mahsulot/mahsulot-97bc495bc886d905-238 |
| Uy va oshxona buyumi | 239 — DEMO Qopqoqli kastryulka | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #32 yetkazildi | http://127.0.0.1:51197/mahsulot/mahsulot-17d8bfe5a5263807-239 |
| Oyinchoq | 240 — DEMO Kubiklar jamlanmasi | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #33 yetkazildi | http://127.0.0.1:51197/mahsulot/mahsulot-7972af8e90fc96f3-240 |
| Kosmetika yoki atir | 241 — DEMO Atir flakoni | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #34 yetkazildi | http://127.0.0.1:51197/mahsulot/mahsulot-f0273f19b61ea3f6-241 |
| Maishiy kimyo | 242 — DEMO Tozalagich idishi | 2, DEMO, tasdiqlanmagan | Brauzerda PASS / PASS / PASS | Galereya, sevimlilar, savat PASS; buyurtma #35 yetkazildi | http://127.0.0.1:51197/mahsulot/mahsulot-a60d73b52cb08352-242 |

Har kategoriyada mahsulotga tegishli bitta va variantga tegishli bitta majburiy xususiyat yaratildi. Operatorning formasida shu maydonlar chiqdi. Har mahsulotda 2 variant, noyob SKU va narx; MXIK/shtrix-kod bo‘sh, huquqiy holat `review`. Bo‘sh qiymatlar taxminan to‘ldirilmadi.

Har mahsulot uchun kod orqali chizilgan old/orqa yoki yuqori ko‘rinishlar PNGga brauzerda chiqarilib, operatorning fayl tanlash formasidan yuklandi. 21 manba tasviri turli SHA-256ga ega; galereyada qolgan ikkita fayl ham bir-biridan farq qiladi. Asosiy surat tanlash, qayta tartiblash, suratni almashtirish va qayta ochish tekshirildi. Barcha 14 galereya yozuvi `confirmed=0`; eski almashtirilgan fayllar saqlandi. Bular haqiqiy mahsulot fotosi yoki sertifikat emas.

## Buyurtma, miqdor va to‘lov

| Mahsulot | Buyurtma | Miqdor | Dona narxi, so‘m | Sinov yetkazish | Yakuniy summa, so‘m | Qolgan A/B variant | Rezerv | To‘lov |
|---|---|---|---|---|---|---|---|---|
| 236 | 29 / HAO-2755214839 | 2 | 25,000 | 17 000 | 67,000 | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |
| 237 | 30 / HAO-275552A995 | 2 | 30,000 | 17 000 | 77,000 | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |
| 238 | 31 / HAO-2755595482 | 2 | 35,000 | 17 000 | 87,000 | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |
| 239 | 32 / HAO-275641981E | 2 | 40,000 | 17 000 | 97,000 | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |
| 240 | 33 / HAO-275665ED10 | 2 | 45,000 | 17 000 | 107,000 | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |
| 241 | 34 / HAO-275690EFE3 | 2 | 50,000 | 17 000 | 117,000 | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |
| 242 | 35 / HAO-275715AEAB | 2 | 55,000 | 17 000 | 127,000 | 4 / 3 | 0 | Naqd to‘lov kutilmoqda |

Omborchi A variantga 6, B variantga 3 dona kiritdi. Savat 1→2; buyurtmada A variantning 2 donasi rezervlandi. Operator barcha buyurtmalarni mavjud omborchi ID 11 ga tayinladi. Tarix: `new → warehouse → packing → shipped → delivered`. Xaridor profilida har bosqich ko‘rildi: Yig‘ilyapti → Qadoqlandi → Jo‘natildi → Yetkazildi. Jo‘natishda qoldiq 6→4, rezerv 2→0; B variant 3 bo‘lib qoldi. Yetkazish to‘lov tasdig‘iga aylanmadi.

Superadminning audit qidiruv formasi orqali har mahsulotning kategoriya, mahsulot, kirim va buyurtma yozuvlari ochildi; mas’ul ID, vaqt, amal va oldingi/yangi qiymatlar ko‘rindi. Mahsulot administratorining mahsulot yaratishi, operatorning kategoriya/kirim amali va omborchining mahsulot tahriri serverda 403 bilan rad etildi (yaroqli sessiya/CSRF bilan salbiy so‘rovlar).

## Banner va mobil

Banner ID tartibi: **242, 241, 240, 239, 238**. So‘nggi kiritilgan beshlik, tahrirlash sanasi emas. Ko‘rinish o‘zgarmadi: katta fon surat, oq-yashil shior va joriy mahsulotga CTA, narx/nom/ko‘rinadigan o‘tkazish tugmalari yo‘q. 1280 va 390 pxda 5 soniyalik ikki to‘liq aylanish qayd etildi: `0,1,2,3,4,0,1,2,3,4,0`. Beshta CTA haqiqiy bosilib mos mahsulot sahifasi ochildi. Reduced-motion holatida 5,5 soniyada slayd o‘zgarmadi.

Desktop 1280, mobil emulyatsiya 360/390 px: kategoriya, mahsulot blankasi, suratlar, variantlar, katalog, mahsulot va savatda gorizontal chiqish yo‘q. Mobil o‘lchamda operatorning surat yuklash/almashtirish formasi bajarildi. Xaridorda galereya tugmasi, kattalashtirish, yopish va touch surish ishladi; ikki surat ochilganda yuklandi, barcha 14 joriy rasm URLi HTTP 200 `image/*`. Yakuniy variant tanlovlari 4/3 dona qoldiqni ko‘rsatdi.

Demo ko‘rinishi faqat `HAO_DEMO_PREVIEW=1`, loopback BASE_URL, Click 0/0 va aynan `.audit` bazasiga bog‘langan `demo_preview_ids` bilan ishlaydi. Oddiy/ommaviy konfiguratsiyada yetti IDning barchasi asosiy katalog/bannerga kirmasligi alohida tekshirildi. Tasdiq va savdo ruxsati yozuvlari o‘zgartirilmadi.

## Tuzatishlar va avtomatik tekshiruv

- Mavjud surat formasiga ixtiyoriy almashtirish fayli qo‘shildi. Server endi `/admin/products/<id>/images/<image_id>` multipart so‘rovini ham chegaralangan hajmda qabul qiladi. Almashtirish yangi yo‘lni auditga yozadi, tasdiqni bekor qiladi, eski faylni saqlaydi; DB xatosida yangi fayl tozalanadi.
- Windows MIME reyestriga bog‘liqlik tuzatildi: WebP/AVIF rasmlar aniq `image/webp` / `image/avif` sarlavhasi bilan beriladi. WebP GET/HEAD, shu jumladan reyestrda turi topilmagan holat regressiya testidan o‘tdi.
- Tasdiqlanmagan demo uchun yuqoridagi cheklangan lokal namoyish rejimi qo‘shildi. Ommaviy filtr va umumiy dizayn saqlandi.
- **15 maqsadli regressiya testi PASS:** presentation 4; banner tanlash 3; home products 5; image replacement va gallery permission/replay/revocation va WebP MIME 3. `git diff --check` PASS. Click/provider testlari ushbu bosqichda ishga tushirilmadi.
- Tez avtomatlashtirilgan checkoutda 10 so‘rov/60 soniya himoyasi 429 qaytardi. Himoya saqlandi, sinov buyurtmalariga tanaffus qo‘shildi. Yashirin lazy suratni ochilishidan oldin yuklangan deb tekshirgan harness sharti tuzatildi; ikkinchi surat haqiqiy tugma orqali ochilib tekshirildi.

## Dalillar va qolgan bandlar

[Ekranlar va video](SEVEN_CATEGORY_GALLERY.html). [Haqiqiy vaqt videosi](.audit/action-browser-20261006-131744/browser-1791275609946/carousel-real-time.mp4). Qisqa 4x nusxa ham galereyada. Mashina dalili: `.audit/action-browser-20261006-131744/seven-flow.json`, `preservation.json`, `runtime-check.json`, `public-isolation.json`; maxfiy login fayllari hisobotga/Gitga kiritilmadi.

**Tekshirilmadi:** jismoniy telefon; haqiqiy to‘lov/provider; ushbu yangi yetti mahsulotda qaytarish/bekor qilish (bu topshiriqning yetkazish oqimiga kirmadi; oldingi regressiya dalili alohida qoladi). **Ma’lumot kutilmoqda:** haqiqiy assortiment tavsifi/narxi, har mahsulotning mos suratlari va foydalanish huquqi, kerak bo‘lsa haqiqiy MXIK/shtrix-kod/sertifikat; haqiqiy yetkazish hudud/tarif/muddat va savdo/qaytarish shartlari. 17 000 so‘m faqat sun’iy sinov tarifi. Oldingi production/sessiya, PWA jismoniy o‘rnatish, SMTP va Click provider qabul bandlari yopilmadi.

Kirish: http://127.0.0.1:51197/kirish. Kategoriya: http://127.0.0.1:51197/admin/categories. Operator: http://127.0.0.1:51197/admin/products va http://127.0.0.1:51197/admin?view=operator. Ombor: http://127.0.0.1:51197/admin?view=warehouse. Superadmin: http://127.0.0.1:51197/admin/audit. Login ma’lumotlari faqat shu nusxadagi lokal LOGIN fayllarida.

O‘zgargan ilova fayllari: `admin_catalog.py`, `catalog_wizard.py`, `server.py`, `presentation.py`, `commerce.py`, `banner_selection.py`, `home_products.py`, `storefront.py`. Sinov/ishga tushirish: `tools/start_action_review.py`, `tools/test_browser.mjs`, `tools/browser_seven.mjs`, `tools/seven_demo_assets.mjs`, `tools/seven_snapshot.py`, `tools/report_seven.py`, `tools/test_presentation.py`, `tools/test_banner_selection.py`, `tools/test_panel_audit.py`. Hujjatlar: ushbu hisobot, galereya va `FINAL_STATUS.md`.
