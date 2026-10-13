> 2026-10-13 yangilanish: [mobil checkpoint va keyingi bosqich](MOBILE_NEXT_ACCEPTANCE.md). Haqiqiy telefondagi **ko‘rinish qabul qilindi**; xarid/PWA install qabuli emas. Sun’iy19-oktabr demo muddati olib tashlandi. Panel/HTTPS demo/worker update-offline PASS; Windows OS va telefon PWA install OCHIQ. Runtime `5a87e4b`, https://haomarket.uz/; Click0/0. Quyidagi oldingi sanali natijalar tarixiy.

# Ishlayotgan HTTPS demo karusel — 2026-10-12

**BAJARILDI / DEMO KARUSEL PASS:** https://haomarket.uz/ da #19 → #18 → #17 → #19 avtomatik aylanyapti. Bu static preview emas. Ishlayotgan kod versiyasi **`84f7327`**; real server PID **15096**, port59305, tunnel PID14832. Runtime kod SHA256 va versiya: `.audit/demo-carousel/runtime.json`.

**HAQIQIY TOVAR/FOTO/LITSENZIYA TASDIG‘I BERILMAGAN. HAQIQIY TELEFON QABULI OCHIQ.**

## Alohida qayd etilgan vaqtinchalik ruxsat

Foydalanuvchining ushbu chatdagi2026-10-12 topshirig‘i: “Avvalgi ruxsatim doirasida #17, #18, #19 mavjud suratlarini sinov bannerida vaqtinchalik demo namunasi sifatida ishlat.” Topshiriq bu haqiqiy tovar surati yoki foto/litsenziya tasdig‘i emasligini va tasdiq maydonlarini o‘zgartirmaslikni aniq aytdi.

Ruxsat `.audit/https-review/banner-demo-permission.json`da **presentation/foto tasdiqlaridan alohida** saqlandi. `mode:temporary_demo_only`, `not_photo_or_license_approval:true`. Scope faqat HTTPS origin `https://haomarket.uz`, aniq `.audit/https-review/haomarket.db`, #17/#18/#19 identifikatorlari va original rasm SHA256lari. Har IDda DB name/image/created_at, sidecar original_path/path/hash va haqiqiy fayl hashiga moslik tekshiriladi. Surat hashlari avvalgi [qaror hisobotidagi](BANNER_DECISION_REPORT.md) hashlarga teng.

Vaqtinchalik davr7 kun: **2026-10-19T15:29:27+05:00** gacha (Toshkent vaqti). Bu foto huquqi yoki sotuv ruxsatining muddati emas; faqat demo opt-in muddati. Faylni olib tashlash yoki `enabled:false` qilish demo branchni keyingi server renderida yopadi. Boshqa audit nusxaga nusxalash helperi bu ruxsatni avtomatik ko‘chirmaydi; ruxsat DBga bog‘langan.

`public_demo_banner.py` maxsus banner branchini tekshiradi; global preview, katalog/readiness, haqiqiy foto/sotuv/litsenziya tasdiqlarini o‘zgartirmaydi. Public demo uchun HTTPS/CookieSecure, Click0/0, seed0, ruxsatning faol/muddati, ID va fayl bog‘lanishlari talab qilinadi. Faol va oddiy assortiment shartlari, kompozitsiya tekshiruvi, immutable created_at bo‘yicha eng yangi5 tagacha tanlash, takroriy IDni chiqarib tashlash saqlangan. Moslari3 ta; aynan `[19,18,17]`, sonni to‘ldirish yo‘q.

## Dizayn va brauzer tekshiruvi

`home_products.py`, `home_restore.py`, mavjud hero CSS/JS, asosiy CSS/JS va kartalar CSSi o‘zgarmadi (before/after SHA256 mos). Qo‘shimcha narx, tavsif, karusel strelkasi, nuqta yoki yangi matn yo‘q. Mavjud sarlavha, gradient, “Mahsulotni ko‘rish” tugmasi saqlangan. Suratda crop bo‘lishi mavjud cover dizaynining bir qismi.

Tashqi HTTPS’da haqiqiy Headless Microsoft Edge/CDP,1280×900 va390×900:

| Tekshiruv | Natija |
|---|---|
| Haqiqiy server javobidagi slaydlar | PASS: `[19,18,17]`,3 noyob ID; static HTML almashtirish/injection yo‘q. |
| Avtomatik aylanish va oxirgi → birinchi | PASS: ikkala viewportda19→18→17→19. Alohida untouched siklda click, swipe yoki klaviatura boshqaruvi bo‘lmagan; o‘tish vaqtlari quyida. |
| Tugma haqiqatan bosilishi | PASS: har3 mahsulotda, ikkala o‘lchamda jami6 real Ctrl-click. Ochilgan yangi tab to‘liq yuklanishi, path, title va mahsulot h1 tekshirildi; href bilan cheklanilmadi. |
| Rasm to‘liq maydonni qoplashi | PASS: `object-fit:cover`; picture/image boxlari hero bilan1px ichida teng. PK1185×420, mobil358×350. |
| Mavjud matn/dizayn | PASS: sarlavha saqlangan, copy children faqatH1/A, qo‘shimcha karusel control0, gorizontal overflow0. |
| HTTPS surat baytlari | PASS: har6 banner currentSrc200 va lokal responsive fayl baytlari aynan teng; SHA256 resultda. |
| Browser errors | PASS: bo‘sh `[]`. |
| Haqiqiy telefon | OCHIQ:390px Edge emulyatsiyasi. Foydalanuvchi jismoniy telefonda tasdiqlamaguncha PASS emas. |

Untouched avtomatik sikl intervali (observer birinchi slayd yuklangach o‘rnatilgani uchun birinchi interval5sdan qisqaroq):
- 1280px:19→18→17→19, intervallar [4770, 5007, 5010]ms; `manual_interaction:false`, `last_to_first:true`.
- 390px:19→18→17→19, intervallar [4743, 5008, 5008]ms; `manual_interaction:false`, `last_to_first:true`.

Karuselning mavjud5s autoplay kodi o‘zgartirilmagan. Tugmani tekshirishdagi pointer/fokus hoverga bog‘liq mavjud pauza/resume xatti-harakatini saqlaydi; qo‘shimcha untouched sikl aynan avtomatik almashishni alohida isbotlaydi.

| Ko‘rinayotgan mahsulot | Tugma ochgan haqiqiy sahifa | PK skrin | Mobil skrin |
|---|---|---|---|
| #19 Paxtali beysbolka | https://haomarket.uz/mahsulot/paxtali-beysbolka-19 | [PK](.audit/https-review/browser-1791801424905/hero-1280-19.png) | [Mobil](.audit/https-review/browser-1791801424905/hero-390-19.png) |
| #18 Klassik charm kamar | https://haomarket.uz/mahsulot/klassik-charm-kamar-18 | [PK](.audit/https-review/browser-1791801424905/hero-1280-18.png) | [Mobil](.audit/https-review/browser-1791801424905/hero-390-18.png) |
| #17 Minimalistik bel sumkasi | https://haomarket.uz/mahsulot/minimalistik-bel-sumkasi-17 | [PK](.audit/https-review/browser-1791801424905/hero-1280-17.png) | [Mobil](.audit/https-review/browser-1791801424905/hero-390-17.png) |

Oxirgi→birinchi qaytish: [PK](.audit/https-review/browser-1791801424905/hero-1280-automatic-loop.png), [mobil](.audit/https-review/browser-1791801424905/hero-390-automatic-loop.png). [Barcha skrinlar galereyasi](DEMO_CAROUSEL_GALLERY.html). [Yakuniy HTTPS browser result](.audit/https-review/browser-1791801424905/result.json), [browser errors](.audit/https-review/browser-1791801424905/browser-errors.json). Dastlabki CTA/cover brauzer testi `.audit/https-review/browser-1791801230512`da ham PASS; keyingi yakuniy test untouched siklni qo‘shdi. Olti haqiqiy slayd skrinlari va qaytish skrinlari vizual ko‘rildi.

## Ma’lumotlar saqlanishi va testlar

- Original, manba review va ishlayotgan HTTPS biznes DBlaridagi barcha jadvallar oldingi preservation snapshotga teng. `product_images`, tasdiq/dalil maydonlari, admin audit va mahsulotlar o‘zgarmadi. #17–#19 uchun foto tasdiq yozuvi yaratilmagan.
- Presentation sidecar hamda336 media/private original/responsive fayl hashlariga teng — jami337 fayl. Tiklangan21 mahsulot surati qayta o‘zgartirilmadi.
- Yangi permission fayli alohida; asl va manba DBga yozuv yo‘q. Savat, buyurtma yoki to‘lov yozuvi yaratilmagan.
- Demo scope/guard regressiyasi5/5, mavjud banner tanlovi4/4, kompozitsiya/max5/takrorsiz tanlov2/2, presentation bundle4/4 — **15/15 PASS**. Noto‘g‘ri host/HTTPS/cookie/Click/seed, noto‘g‘ri DB/ID/identity/hash, yo‘q/bekor qilingan/muddati tugagan ruxsat va test/inactive mahsulot rad etilishi tekshirildi. Umumiy tekshiruv o‘chirilmagan.
- Managed `--check` PASS:336 media fayli, demo IDs17/18/19. Shu exact test env bilan server stop marker orqali tartibli qayta ishga tushirildi; yangi PID15096. Tunnel almashtirilmadi.
- Tashqi `/healthz` HTTPS200 va `{"status":"ok"}`, TLS verifikatsiya saqlangan. Click0/0 ishlayotgan aniq PID environmentida tekshirildi.

[Final preservation](.audit/demo-carousel/final.json), [design baseline](.audit/demo-carousel/design-before.json), [runtime/permission hash](.audit/demo-carousel/runtime.json). Ignored private ruxsat nusxasi `.audit/demo-carousel/permission.json`da; maxfiy env/DB/media commitga qo‘shilmaydi.

## Alohida yakuniy holatlar

**Bajarilgan:** ishlayotgan uch slaydli vaqtinchalik demo karusel, ruxsatning alohida scope qaydi, unchanged dizayn va ma’lumotlar.

**Tekshirilgan/PASS:** tashqi HTTPS PK/mobil autoplay,19→18→17→19 loop,6 real mahsulot tugmasi, cover va responsive baytlar, health,15 regressiya.

**Ochiq:** haqiqiy tovar/foto/litsenziya hujjatlari tasdiqlanmagan; foydalanuvchi tasdig‘igacha jismoniy telefon qabuli bajarilmagan. Demo karusel PASS bu ikki bandga PASS bermaydi.

Server va tunnel ishlayotgan holatda qoldirildi, Click o‘chiq. Ushbu vazifadan boshqa ishga o‘tilmadi.
