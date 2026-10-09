# 2026-10-09 — rasmlar, ixcham banner va kartalar

Amaldagi sayt: http://192.168.19.100:63473/
Katalog: http://192.168.19.100:63473/katalog
Mahsulot: http://192.168.19.100:63473/mahsulot/yumshoq-paypoq-22

[Oldin/keyin va barcha ekranlar](RESPONSIVE_IMAGES_GALLERY.html).

## Amalga oshirildi

- Operator bitta original yuklaydi. Original `.media-originals/` ichida aynan kelgan baytlari bilan saqlanadi; bu katalog HTTP orqali tarqatilmaydi va Gitga kirmaydi. Avvalgi normallashtirilgan WebP yo‘li va amaldagi yuklash/almashtirish formasi saqlangan.
- Pillow yordamida EXIF yo‘nalishi to‘g‘rilanadi, alfa kanali va proporsiya saqlanadi. WebP nusxalar 320/640/960/1280/1600 px chegaralarida yaratiladi. Original kichik bo‘lsa, uning tabiiy kengligidan kattalashtirilmaydi. Masalan, 641 px original uchun 320/640/641 mavjud; sun’iy 960 px yo‘q.
- 116 mavjud faylga ham nusxalar tayyorlandi. Original fayllar almashtirilmadi/o‘chirilmadi; oldin yo‘qotilgan original upload yoki shaffoflikni qayta tikladik degan da’vo yo‘q. Eski faylning mavjud nusxasi manba sifatida ishlatildi.
- Hero, home/katalog kartalari, galereya, kichik suratlar va modalda `srcset/sizes`; `width/height` va belgilangan rasm maydoni bor. Modal kattaroq ko‘rinish uchun o‘z `sizes` qiymatidan foydalanadi.
- Nusxa manzili fayl tarkibi hashiga bog‘liq. Surat almashtirilganda yangi URL, eski fayl saqlanadi. O‘zgargan CSS/JS versiyasi sahifa yangilanganda olinadi.
- Banner mobil 350 px, desktop 420 px; qisqa ekranlarda 320/360 px. `contain`, proporsiya saqlanadi; suratning tabiiy balandligi bannerni uzaytirmaydi. Shior, lime CTA, menyu, fon/gradient va kategoriya ustma-ust joylashuvi saqlandi. Karusel JS va tanlash qoidasi o‘zgarmadi.
- Bosh sahifa/katalog kartalari bir xil 4:5 rasm maydoni va `contain`; rasmsiz karta ham shu joyni egallaydi. Tor ekranda ikki ustun va kamida 44 px xarid amali saqlandi.

## Amalda tekshirildi

| Band | Holat | Dalil |
|---|---|---|
| 360/390/640/1280/1920 px: home, katalog, mahsulot, modal | PASS — Edge brauzeri | 15 sahifa tekshiruvi; gorizontal chiqish yo‘q, suratlar yuklangan, karta nisbati 0.8; [natija](.audit/action-browser-20261008-160951/browser-1791540547131/result.json) |
| Brauzer mos nusxani yuklashi | PASS — Network Resource Timing/currentSrc | 390 px, karta 172 CSS px: DPR1 → `320.webp`, 33 818 transfer bayt; DPR2 → `640.webp`, 129 648 transfer bayt. Kesh o‘chirilgan, haqiqiy `img` network yozuvlari. Shu natijaning `network` bo‘limi |
| 5 mahsulot, 5 surat/havola, ikki to‘liq aylanish | PASS — haqiqiy LAN DOM | 22→20→19→18→17. 1280 va360 px da har biri ikki aylanish; 10 ta haqiqiy Ctrl-click bilan mahsulot URLi ochildi. [Natija](.audit/action-browser-20261008-160951/browser-1791540374116/result.json) |
| Kartadan variant → savat | PASS — brauzer | #22, variant43, miqdor1, savat hisoblagichi1. Yuqoridagi natijaning `cart` bo‘limi |
| Tik/kvadrat/keng surat | PASS — brauzer | Mavjud sinov kolleksiyasidagi #236 tik, #237 keng, #238 ikkinchi surat kvadrat. 360/1280 px, contain, kichik surat tanlash. Asosiy assortimentga qo‘shilmadi. [Natija](.audit/action-browser-20261008-160951/browser-1791540547137/result.json) |
| Qisqa ekran | PASS — brauzer | 450 px ekran balandligida hero320/360; shior va CTA kategoriya ustida. Shu natijaning `short` bo‘limi |
| Mavjud operator orqali upload/almashtirish | PASS — alohida DB nusxasida haqiqiy forma | #236, yangi rasm50. Original baytlari teng; almashtirish yangi URL; eski fayl saqlandi; confirmed0. Narx, variant, qoldiq, mahsulot holati o‘zgarmadi. [Natija](.audit/action-browser-20261009-150614/browser-1791540421526/result.json) |
| Tegishli avtomatik testlar | PASS — 20 ta | 5 responsive pipeline, 4 banner selection, 9 presentation, 2 gallery/card contract. `tools/test_responsive_images.py`, `tools/test_banner_selection.py`, `tools/test_presentation.py`; photo_storefront ichidan faqat gallery/card testlari |
| Ma’lumotlar saqlanishi | PASS | [Jadval/hash/env dalili](.audit/action-browser-20261008-160951/responsive-preservation.json): mahsulot, kategoriya, xususiyat, variant, rasm, hisob, buyurtma va ombor jadvallari boshlang‘ich zaxiraga teng; 116 original fayl hash teng. Root asl DB va oldingi89 upload ham tekshirildi |
| Haqiqiy telefon | TEKSHIRILMAGAN | Yuqoridagilar Edge ekran/DPR emulyatsiyasi. Telefon orqali foydalanuvchi qabuli kerak |

Brauzerning oxirgi responsive, shapes, carousel va upload yurishlarida JavaScript/HTTP500 xatolari qayd etilmadi (`browser-errors.json`: `[]`).

## Chegara va saqlash tartibi

LAN proksi → `127.0.0.1:56514`; jarayon PID4844, DB `.audit/action-browser-20261008-160951/haomarket.db`. Har ikki Click bayrog‘i0; env jarayon xotirasidan tekshirildi, maxfiy qiymatlar chiqarilmadi. Upload amallari alohida `.audit/action-browser-20261009-150614/haomarket.db` da bajarildi. Yangi hisob/rol yo‘q.

Original upload zaxirasiga `.media-originals/` ham kiritilishi kerak. `assets/products/responsive/` qayta yaratiladigan kesh; `python -B tools/prepare_responsive_images.py` oldingi suratlar uchun nusxalarni tayyorlaydi va manba hashlarini tekshiradi. Yangi uploadlar bu ishni avtomatik bajaradi. Bu fayllar `.gitignore`da; deployda original va joriy uploads birga saqlansin.

Sinov yordamchisini dastlab ulashda rejim registratsiyasidagi kodlash xatosi sabab eski keng test boshlanib, faqat bo‘sh kategoriya42 va xususiyat73/74 yaratgan; mahsulot yaratilmagan. Bu aynan shu yurishning yozuvlari ekanligi ID/audit/zaxira orqali tekshirilib, zaxiradan so‘ng olib tashlandi. Oldindan mavjud yozuvlar o‘zgarmadi. Audit dalili saqlandi. Bu muvaffaqiyatsiz urinish PASS hisoblanmadi. Shuningdek, keng `unittest discover` eski meros testlarini mos bo‘lmagan fixture bilan yig‘di va to‘xtatildi; eski photo banner mocki ham amaldagi shartga mos emas. Yakuniy PASS yuqorida nomlangan 20 tegishli test va amaldagi brauzer dalillariga tegishli; butun loyiha suite’i qayta qabul qilindi degani emas.

## Qolganlari

- Jismoniy telefon, uning brauzeri va haqiqiy DPR/tarmoqda ko‘rish — tekshirilmagan.
- #23 hudi va #225 butsa uchun mos surat hanuz kutilmoqda; boshqa mahsulot surati biriktirilmadi.
- Click/provider, production, PWA install va oldingi biznes ma’lumotlari haqidagi ochiq bandlar o‘z holida; bu topshiriqda kengaytirilmadi.

O‘zgargan kod: `responsive_images.py`, `commerce.py`, `admin_catalog.py`, `storefront.py`, `home_products.py`, `home_restore.py`, `server.py`, `assets/home-restored.css`, `assets/product-cards.css`, `assets/gallery.js`, `.gitignore`. Yordamchi/test fayllar: `tools/prepare_responsive_images.py`, `tools/test_responsive_images.py`, `tools/browser_responsive*.mjs`, `tools/test_browser.mjs`. Holat va ushbu hisobot/galereya yangilandi.
