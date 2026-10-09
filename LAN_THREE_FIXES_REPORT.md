# Uchta xaridor muammosi — 2026-10-09

**Aynan tekshirilgan manzil:** http://192.168.19.100:63473/

## 1. Banner — PASS, haqiqiy LAN sahifasida

`b14c261`da ikki ortiqcha cheklov qolgan edi: `banner_selection.eligible()` faqat tasdiqlangan uploadni qabul qilgan, `home_products.banner()` esa kartada ishlayotgan `presentation_image`ni ham chiqarib tashlagan. Shu sabab kartalardagi mos arxiv suratlari bo‘lsa ham hero bo‘sh qolgan. Maxsus banner fotosi yo‘qligi ularni namoyish qilishga to‘sqinlik qilmasligi kerak edi.

Tuzatish: faqat opt-in lokal sinov muhitida, aynan shu nusxa bazasiga bog‘langan sidecardagi mahsulot→eski rasm→mavjud fayl mosligi tekshiriladi va karta fotosi hero uchun ham ishlatiladi. Asosiy assortiment/test ajratilishi saqlanadi. Production uchun bu namoyish istisnosi ishlamaydi. Rasmning confirmed/huquq/sotuv holati o‘zgartirilmadi; yangi rasm yoki mahsulot yaratilmagan.

Joriy beshlik:

| ID | Mahsulot | Joriy CTA |
|---|---|---|
| 22 | Yumshoq paypoq | `/mahsulot/yumshoq-paypoq-22` |
| 20 | Yumshoq qishki sharf | `/mahsulot/yumshoq-qishki-sharf-20` |
| 19 | Paxtali beysbolka | `/mahsulot/paxtali-beysbolka-19` |
| 18 | Klassik charm kamar | `/mahsulot/klassik-charm-kamar-18` |
| 17 | Minimalistik bel sumkasi | `/mahsulot/minimalistik-bel-sumkasi-17` |

Saralash `created_at,id` bo‘yicha; tahrir sanasi hisobga olinmaydi. Mavjudlari5dan kam bo‘lsa, faqat mavjudlari olinadi. Shior, CTA, oq yumaloq menyu, ranglar, banner CSS va kategoriya karuseli o‘zgarmadi.

**Brauzer dalili:** `.audit/action-browser-20261008-160951/browser-1791536831482/result.json`. Desktop1280 va tor360px — har birida5ta haqiqiy slaydning **ikki to‘liq aylanishi**,11 holat namunasi. Besh xil rasm URLi, yuklanish, ID va CTA mosligi tekshirildi. Har kenglikdagi beshta haqiqiy CTA Ctrl-click bilan ochildi va ochilgan brauzer tabining mahsulot URLi tekshirildi — **10ta bosish**. DOMga mahsulot/slayd/rasm kiritilmadi; bu oldingi sun’iy engine testi emas. JavaScript exception0.

## 2. Takroriy/test kartalar — PASS, URLlar ajratildi

Joriy serverdan tekshirilgan natija:

| To‘liq URL | FINAL synthetic / Acceptance category |
|---|---|
| http://192.168.19.100:63473/ | Yo‘q |
| http://192.168.19.100:63473/katalog | Yo‘q |
| http://192.168.19.100:63473/katalog?collection=tests | Bor — alohida sinov sahifasi |

Skrinshot faylining manzil satri ushbu sessiyada mavjud emas; foydalanuvchining oldingi tab URLi ko‘rildi deb da’vo qilinmaydi. Ammo aytilgan ikkala yozuv joriy serverda aynan uchinchi URLda birga qayta hosil qilindi.

Oddiy katalogdagi “Sinov yozuvlari” havolasi olib tashlandi. Bosh sahifa/oddiy katalog/menu havolalarida `collection=tests` yo‘q; alohida test sahifasidan asosiy assortimentga qaytish havolasi bor. Hech bir yozuv o‘chirilmagan. Bir sahifada takroriy mahsulot IDsi yo‘q; o‘xshash surat/nomli haqiqiy mahsulotlar birlashtirilmagan. Oldingi aniq-ID/manba belgilari saqlangan.

## 3. Tugallanmagan kartalar — mavjud fayllar tiklandi

| ID | Tekshiruv va natija |
|---|---|
| 1 — Klassik oq ko‘ylak | Arxivdagi aynan o‘sha `hao-0001.webp` ochilib, oq ko‘ylak ekanligi ko‘rildi. Eski mahsulot sahifasi va saqlangan yo‘l bilan mos; namoyish sidecarida tiklandi. Tasdiq holati o‘zgarmadi |
| 22 — Yumshoq paypoq | Oldingi mos PNG bog‘lanishi saqlandi; hero/karta/mahsulot/savatda shu fayl ishlaydi |
| 23 — Sinov premium hudisi | Bog‘langan `hao-0001.webp` aslida oq ko‘ylak. Hudiga noto‘g‘ri surat ko‘rsatilmaydi; teng o‘lchamli “Surat tayyorlanmoqda”. Mahsulot saqlandi, nomiga qarab yashirilmadi |
| 225 — butsa | `photo-pending.svg`, product_images yozuvi yo‘q. Mos surat mavjud emas; placeholder saqlandi. Qoldiqsiz xarid tugmasi disabled |

Rasm maydoni/nom/narx/amallar bir xil karta shablonida; rasmsiz kartalar balandlikni buzmaydi. Desktop va360px da bosh sahifa/katalog ko‘rildi, gorizontal chiqish yo‘q. **Bitta haqiqiy oqim PASS:** katalogdagi22 karta → mahsulot →43 variant tanlash → savat. Hisoblagich1, paypoq savatda ko‘rindi. Yangi buyurtma/to‘lov yaratilmagan.

## Test, saqlash va ochiq mazmun

- **13 tegishli avtomatik test PASS:**4 banner (yangi lokal arxiv rasm chegarasi va renderer regressiyasi, sana/faollik/beshlik) +9 presentation. Dalil `.audit/actions-6d032416e6a2`. Aloqasiz eski to‘lov/ombor testlari qayta bajarilmadi.
- Kod: `.audit/final-work`; LAN ko‘prigi63473 → loopback56514 → `.audit/action-browser-20261008-160951/haomarket.db`. Jarayon muhiti bilan tasdiqlandi. Click0/0. Stop skripti uchun yangi server PIDsi yozildi.
- Zaxira: fixture ichida `before-hero-fix-1791536658/` (DB, code.zip, presentation.json). `three-fixes-preservation.json`: mahsulot/kategoriya/variant/rasm/hisob/buyurtma/ombor jadvallari teng. Asl baza va oldingi manba nusxa o‘zgarmadi;89 eski rasm hash tekshiruvi PASS. Suratlar tasdiqlanmadi va fayllar qayta yozilmadi.
- **Tashqi mazmun kutilmoqda:**23 uchun mos hudi surati,225 uchun butsa surati. Bu kartalar o‘rniga begona rasm qo‘yilmaydi. Haqiqiy telefon sinovi **TEKSHIRILMAGAN**; dalillar Edge desktop va viewport emulyatsiyasi.

[19 ta haqiqiy LAN ekran dalili](LAN_THREE_FIXES_GALLERY.html). Ushbu ish faqat banner/katalog/kartalar uchligiga tegishli; keyingi paket boshlanmadi.
