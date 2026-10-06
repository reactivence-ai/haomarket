# Suratlar va mahsulot kartasi — 2026-10-06

Joriy sinov: http://127.0.0.1:51747/

Katalog: http://127.0.0.1:51747/katalog?q=DEMO

Operator: http://127.0.0.1:51747/admin/products

[Desktop/mobil ekranlar va video](PHOTO_REFRESH_GALLERY.html), [surat manbalari va litsenziyalar](PHOTO_SOURCES.md).

## Natija va chegaralar

**Bajarildi:** umumiy menyu, oq/qora/lime ranglar, shior, banner shakli va kategoriya karuseli saqlandi. Katalog kartasida katta surat, sevimlilar, ixcham nom, narx va variant/savat amali bor. Faqat mavjud sharhlardan hisoblangan reyting ko‘rsatiladi. Mahsulot galereyasida kichik suratni bosish → asosiy surat; asosiy suratni bosish → katta galereya. Eski alohida kattalashtirish va matnli o‘tkazish tugmalari olib tashlandi. Modal ikonkalari, Escape va mobil surish ishlaydi.

**Suratlar qisman tayyor:** 4 mahsulotda aynan bir buyumning 2 xil rakursi; kastryulkada 1 foto. 2 mahsulot uchun mos juftlik topilmadi. Jami **9 ta litsenziyali namuna fotosurat** mavjud operatorning haqiqiy brauzer formalaridan almashtirildi. SQL/API orqali surat yozuvlari almashtirilmadi. `confirmed=0` saqlandi: fotosurat litsenziyasi borligi uni haqiqiy sotilayotgan zaxira fotosi deb tasdiqlamaydi.

| ID / mahsulot | Yangi fotosurat | Holat |
|---|---:|---|
| 236 — DEMO Moviy futbolka | 2 | Old va orqa rakurs, bir ko‘k futbolka |
| 237 — DEMO Sport krossovkasi | 2 | Bir North Star krossovkasining turli rakurslari; namuna |
| 238 — DEMO Stol karnayi | 0 | Mos simli karnay juftligi topilmadi; JBL Bluetooth suratlari qo‘yilmadi |
| 239 — DEMO Qopqoqli kastryulka | 1 | Ikkinchi mos rakurs kutilmoqda; boshqa qopqoq/tutqichli idish bir mahsulot deb olinmadi |
| 240 — DEMO Kubiklar jamlanmasi | 0 | Bir xil jamlanmaning ikki rakursi topilmadi; turli LEGO jamlanmalari birlashtirilmadi |
| 241 — DEMO Atir flakoni | 2 | Bir yashil shisha flakon, yig‘ilgan va qopqog‘i yechilgan holat |
| 242 — DEMO Tozalagich idishi | 2 | Bir sariq purkagich idishning ikki rakursi; tarkib/brend tasdiqlanmagan |

Eski chizmalar/fayllar o‘chirilmagan. Faqat yangi sinov nusxasining `licensed_photos_only` taqdimot qoidasi ularni xaridor ko‘rinishida yashiradi. 238/240 da “Surat tayyorlanmoqda”, 239 da bir surat chiqadi. Ushbu mahsulotlarda ikki suratli galereya talabi **bajarilmadi**.

Banner oxirgi mos beshlikni **242 → 241 → 239 → 237 → 236** tartibida ko‘rsatadi. Asosiy fotosurat to‘liq sig‘diriladi (`contain`), kichik katalog rasmini cho‘zish yo‘q; shior uchun alohida o‘qiladigan maydon saqlandi. Foto ichiga matn qo‘shilmadi. “Sinov namunasi” belgisi tashqarida. Faqat DB yo‘liga bog‘langan lokal preview, loopback URL va Click 0/0 shartlarida demo surat chiqadi. Ommaviy assortiment filtri o‘zgarmadi.

## Amalda tekshirildi

- Microsoft Edge/CDP, haqiqiy forma, fayl inputi va tugmalar: 9 almashtirish; 4 juftlikda ikkinchi suratni asosiy qilish va birinchisini qaytarish; saqlangandan keyin saytning asosiy surati to‘g‘ri.
- 1280/360/390 px: yetti mahsulot sahifasi, mavjud galereyalar, kichik surat, kattalashtirish/yopish; 4 juftlikda mobil galereya va modal surish; modal keyingi ikonka va Escape.
- Yetti mahsulot: mavjud variantni tanlash, savatga bittadan qo‘shish, sevimlilarni olib tashlash/qayta qo‘shish. Surat yangilanishi variant/narx/qoldiq/rezerv va eski buyurtmalarni buzmagan.
- Bosh sahifa/katalog/savatning 3 kenglikdagi ekranlari; gorizontal chiqish aniqlanmadi. 1280 va 390 px da har 5 soniyalik ikki to‘liq aylanish real vaqt videosiga yozildi. Har ikkisida kuzatilgan indekslar: `0,1,2,3,4,0,1,2,3,4,0`. Reduced-motion holatida avtomatik siljish to‘xtadi.
- 360 px da ham ikki to‘liq aylanish kuzatildi; barcha 5 CTA 1280/360/390 px da bosib tekshirildi. 9 rasm HTTP 200 va `image/webp`, JavaScript exception yo‘q. Qo‘shimcha dalil: `browser-1791278577591/result.json`.
- Brauzer dalillari: `.audit/action-browser-20261006-135812/photo-flow.json`; birinchi video `browser-1791278276270`, yakuniy galereya/ekranlar `browser-1791278481945`.

## Avtomatik tekshiruvlar

**25 test PASS:** presentation/home/card — 13; banner saralash va ommaviy cheklovlar — 3; katalog/variant/buyurtma regressiyasi — 6; rasm yuklash/almashtirish/huquq/MIME — 3. Testlar vaqtinchalik baza nusxalarida, mavjud hisoblar bilan bajarildi. Fotosuratga almashtirilgan demo yozuvlarning konfiguratsiyasiz nusxada ham yashirilishi alohida regressiya bilan tasdiqlandi.

Tekshiruv vaqtida keng matn almashtirish reyting qatorini checkoutga ham kiritgani aniqlandi; ortiqcha qatorlar olib tashlandi va 6 regressiya testi qayta PASS bo‘ldi. Yakuniy diff faqat mahsulot reytingiga tegishli. Galereya JS va mijoz CSS fayllari kontent hash bilan yuklanadi.

## Saqlangan ma’lumotlar

Yangi nusxa: `.audit/action-browser-20261006-135812/haomarket.db`. Zaxira: `.audit/photo-backup-1791277091/`; server yangilanishidan oldin ham nusxa olindi. Asl bazaning 14 jadvali va 51197 manba nusxaning 27 jadvali zaxiralar bilan bir xil. Yangi nusxada users, variants, orders, items, payments, warehouse_tasks, status_history va inventory_movements o‘zgarmagan. Dalil: `photo-integrity.json`. Eski buyurtmalar #29–35 saqlandi; bu safar yangi buyurtma bajarilmadi. Yangi hisob/rol yo‘q. Click 0/0; haqiqiy to‘lov yuborilmadi.

## Manba o‘rganish va ochiq ishlar

[Uzum rasmiy katalogining indekslangan tarkibi](https://uzum.uz/uz/onlineuz) ko‘rib chiqildi: surat/nom/reyting/narx ketma-ketligi andoza bo‘ldi. [Jonli sayt](https://uzum.uz/uz) avtomatlashtirilgan ulanishga CAPTCHA qaytardi; jonli Uzum mahsulot galereyasi tekshirildi deb hisoblanmaydi. HAO galereyasi foydalanuvchi talabiga binoan amalga oshirildi; Uzum chegirma, muddatli to‘lov yoki yetkazish va’dalari ko‘chirilmadi.

**Ma’lumot kutilmoqda:** 238 va 240 uchun bir buyumning kamida ikki fotosi; 239 uchun ikkinchi rakurs; har bir haqiqiy sotiladigan SKUga mos fotosurat va huquq dalili. Mavjud suratlar ommaviy reklama uchun tasdiqlanmagan namuna. Purkagichning original faylini qayta olish Wikimedia 429 chekloviga tushdi; avval yuklangan mos sifatli rasm saqlandi, kattalashtirib yangi detal yasalmadi.

**Tekshirilmadi:** jismoniy telefon; haqiqiy savdo/Click provider sinovi; jonli Uzum galereyasi bilan to‘liq vizual taqqoslash. Oldingi biznes/production/sessiya/PWA/SMTP ochiq bandlar saqlanadi.

O‘zgargan funksional fayllar: `storefront.py`, `presentation.py`, `home_products.py`, `server.py`, `assets/gallery.js`, `assets/customer-restored.css`, `assets/home-restored.css`. Tekshiruv vositalari: `tools/browser_photo_refresh.mjs`, `tools/browser_photo_extra.mjs`, `tools/test_browser.mjs`, `tools/test_photo_storefront.py`, `tools/test_presentation.py`; manba tayyorlash vositalari va ushbu hisobotlar.
