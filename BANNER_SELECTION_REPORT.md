# Tanlangan mahsulotli fon banneri — 2026-10-06

Bu hisobot `0b1cdac` dagi banner ko‘rinishini almashtiradi. Kategoriya karuseli, mahsulot kartalari va menyu o‘zgarmagan.

## Joriy manzillar

- http://127.0.0.1:64211/ — asosiy sinov ko‘rinishi. Banner tanlovi bo‘sh: mavjud arxiv demo suratlar reklama sifatida chiqarilmaydi. Oq-yashil “Uslubingiz. Yangi kayfiyat.” shiori va katalog havolasi ko‘rinadi.
- http://127.0.0.1:64211/kirish?next=/admin/categories — mavjud kategoriya admini yoki shu vakolatli superadmin. “Bosh sahifa banneri — mahsulotlarni tanlash” bo‘limi.
- http://127.0.0.1:63994/ — faqat yozuvli QA nusxasi. 237/238 mavjud sun’iy mahsulotlar va o‘zimiz yaratgan sinov grafikalarida funksional tekshiruv. Haqiqiy tovar reklamasi emas; bu tanlov 64211 yoki asl bazaga ko‘chirilmagan.
- [Desktop/mobil suratlar va ekran yozuvi](BANNER_SELECTION_GALLERY.html).

## Bajarildi

- Alohida oq rasm kartasi, mahsulot nomi/narxi/tavsifi va ko‘rinadigan strelka/nuqta/pauza olib tashlandi. Mahsulot rasmi butun banner qatlamida, yumshoq qora gradient ortida. `object-fit: contain` suratni cho‘zmaydi va kesmaydi. Mobil matn pastda, surat yuqorida; oq-yashil eski shior saqlangan.
- Mahsulot bo‘lsa “Mahsulotni ko‘rish” aynan faol slaydga boradi. Tanlov bo‘lmasa yolg‘on mahsulot havolasi chiqarilmaydi, “Katalogni ko‘rish” ko‘rinadi.
- Faqat admin tanlagan faol, asosiy assortimentdagi va yuklangan tasdiqlangan suratli mahsulotlar. Arxiv demo, sinov belgili, nofaol, huquq dalili yo‘q, tasdiqlanmagan yoki fayli yo‘q mahsulotlar bloklanadi. Suratning mavjud `confirmed`, `evidence`, `confirmed_by`, `confirmed_at` ma’lumotlari saqlanadi.
- Mavjud `/admin/categories` ichidagi forma mahsulotni tanlaydi/chiqaradi/tartiblaydi. `categories.manage` vakolati serverda tekshiriladi. Yangi panel, hisob yoki rol yo‘q. `home_banner` jadvali faqat nusxalarda yaratildi; tanlov, tartib, mas’ul va vaqt saqlanadi. Oldingi/yangi tanlov `banner.selection` auditiga yoziladi; ayni tanlov takror yuborilganda audit takrorlanmaydi.
- Almashish 5 soniya, opacity o‘tishi 0,8 soniya. Hover/fokus/yashirin tabda pauza; chiqishda davom etadi. Reduced-motion avtomatik harakat va animatsiyani o‘chiradi. Klaviatura va surish saqlangan, ko‘rinadigan yangi boshqaruv yo‘q.

## Tekshirildi

- **Brauzer, 63994:** mavjud operator 238 ni faol qildi; kategoriya admini 238 → 237 tartibini saqladi. Reload tanlovni saqladi. Tartib 237 → 238 qilib o‘zgardi; bittasi chiqarildi; yakunda boshlang‘ich QA tanlovi qayta saqlandi.
- **Brauzer:** 320/360/390/430/768/1280 px — gorizontal chiqish yo‘q, CTA banner ichida, surat contain, ko‘rinadigan boshqaruvlar 0. Desktop 1280 va mobil 390 da `[0,1,0,1,0]`: har biri ikki to‘liq aylanish.
- **Brauzer:** har ikki slayddagi haqiqiy tugma bosilib mos mahsulot sahifasi ochildi. Reduced-motion 5,5 soniya kuzatildi, slayd o‘zgarmadi. Operator/omborchi/xaridor POSTlari 403; JavaScript xatosi 0.
- **Brauzer, 64211:** tanlovsiz, demosiz shiorning olti kengligi tekshirildi. Bu yerda aylanish tekshirildi deyilmaydi — slayd yo‘q.
- **Avtomatik:** 2 yangi banner testi va 5 moslashtirilgan home testi — 7 PASS. Vakolat, tanlash/chiqarish, saqlanish, noto‘g‘ri tartib, demo, nofaollik, tasdiq bekor qilinishi, yo‘q fayl, idempotent migratsiya va audit tekshirildi.
- **Saqlanish:** asl bazaning barcha 14 jadvali o‘zgarmagan. 64211 dagi mavjud 26 jadval qatorlari oldingi zaxira bilan teng; faqat bo‘sh `home_banner` qo‘shilgan. QA hisoblari asl nusxadagi hisoblar bilan teng. Har ikki serverda Clickning ikkala bayrog‘i 0.

Dalillar: `.audit/action-browser-20261006-124859/browser-1791273080115/result.json`; `.audit/action-browser-20261006-113741/browser-1791273098864/result.json`. QA videosi 199 haqiqiy kadr, 48 soniya; 4x nusxa alohida belgilangan. Zaxira/saqlanish: `.audit/banner-style-backup-1791272797/`.

## Qolgan ma’lumot / qabul

Asosiy assortimentning haqiqiy mahsulot surati va foydalanish huquqi dalili kutilmoqda. Operator mavjud mahsulotning “Suratlar” bo‘limida shu ma’lumotni saqlab tasdiqlaydi; admin banner formasida mahsulotni tanlaydi, tartibini kiritadi va saqlaydi. Mavjud demo suratni avtomatik tasdiqlash bajarilmadi. Haqiqiy mahsulot fotosining yakuniy kompozitsiyasi o‘sha foto berilgach ko‘riladi; hozirgi video faqat lokal grafik bilan funksional dalil. Jismoniy telefon tekshirilmadi. Production/sessiya, biznes shartlari, PWA o‘rnatish va Click provider bo‘yicha oldingi ochiq bandlar saqlanadi.

O‘zgargan fayllar: `banner_selection.py`, `commerce.py`, `admin_catalog.py`, `home_restore.py`, `home_products.py`, `assets/home-restored.css`, `assets/product-hero.js`; tegishli `tools/test_banner_selection.py`, `tools/test_home_products.py`, `tools/browser_banner_selected.mjs`, `tools/test_browser.mjs`; ushbu hisobot, galereya va `FINAL_STATUS.md`.
