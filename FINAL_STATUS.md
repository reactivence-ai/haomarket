> 2026-10-13 yangilanish: [mobil checkpoint va keyingi bosqich](MOBILE_NEXT_ACCEPTANCE.md). Haqiqiy telefondagi **ko‘rinish qabul qilindi**; xarid/PWA install qabuli emas. Sun’iy19-oktabr demo muddati olib tashlandi. Panel/HTTPS demo/worker update-offline PASS; Windows OS va telefon PWA install OCHIQ. Runtime `5a87e4b`, https://haomarket.uz/; Click0/0. Quyidagi oldingi sanali natijalar tarixiy.

> 2026-10-12: [HTTPS rasm tiklash hisoboti](HTTPS_PHOTO_RECOVERY.md). Yo?qolgan DB-bound presentation sidecar tiklandi:21 mahsulot surati va aniq test IDlari; tashqi1280/390 katalog/mahsulot/savat PASS. Runtime3d4d0fa, server59305 ishlamoqda. Hero0 slayd ? tashqi namoyish/tasdiq siyosati ochiq; #23/#225 mos suratlari va haqiqiy telefon qayta qabuli ochiq. Click0/0.

> 2026-10-10: tashqi HTTPS xarid qabuli yakunlandi. [HTTPS_PURCHASE_ACCEPTANCE.md](HTTPS_PURCHASE_ACCEPTANCE.md): HTTP308, desktop1280/mobil390 real Edge oqimi, buyurtmalar43/44, Secure sessiya va logout PASS. Profil chiqish tugmasi tiklandi. Waitress59305/PID5464 va tunnel ishlamoqda; Click0/0. Haqiqiy telefon, reboot/boot, monitoring, Click provider va #23/#225 materiallari ochiq.

## 2026-10-10: mavjud tunnel tiklandi

Mavjud haomarket tunnel + Waitress59305/PID8756 yangi `.audit/https-review/haomarket.db` sinov nusxasiga ulandi. Kod1e03534 (4f346d2 kodini o‘z ichiga oladi). Apex/www, katalog, health va tekshirilgan rasmlar/static200;1033 yo‘q. WWW uchun zaxiradan keyin faqat origin Host moslandi. Jarayonlar ochiq qoldirilgan, LAN/asl ma’lumotlar saqlangan, Click0/0. HTTP→HTTPS redirect, to‘liq tashqi login/checkout va reboot/monitoring hali ochiq. [Dalillar va aniq stop buyruqlari](TUNNEL_RESTORE_REPORT.md).

## 2026-10-10: tashqi HTTPS tekshiruvi

12:33 Asia/Tashkent: edge sertifikati/TLS PASS; domen, HTTP redirect, katalog va statiklar FAIL (bevosita530/Cloudflare1033). HAO tunnelida0 faol ulanish; lokal YAML origin59305, u port yopiq. Domenning amaldagi ilova PID/kod/bazasi tasdiqlanmadi. Login/savat/checkout va mixed content TEKSHIRILMADI. Hech qanday routing/server/config almashtirilmadi. [Aniq dalillar, qo‘llanmagan farq va bitta birinchi amal](HTTPS_ACCEPTANCE_REPORT.md).

## 2026-10-10: serverni ishlatish va kuzatish

`f062efd`dan keyingi ish: Windows test task + cheklangan supervisor, duplicate process himoyasi, private loglar va `/healthz`. Alohida taskda start/stop, server crashidan2.5s da tiklanish; health/diagnostika4 test va restart-budget2 test PASS. Haqiqiy reboot/logon, foydalanuvchisiz boot va tashqi HTTPS hali tekshirilmadi. Asosiy LAN/domen/tunnel, dizayn, baza/rasmlar saqlandi; Click0/0, #23/#225 materiallari ochiq.

[Yagona joriy hisobot, uzoq sinov natijalari, buyruqlar va qolgan talablar](SERVER_OPERATIONS_REPORT.md). Quyidagi yozuvlar oldingi bosqich tarixidir.

**Uzoq lokal sinov PASS:** 8 client / 601.11s / 5167 request; xato0, p95 1859ms, server Working Set37.61→57.34MiB (peak62.32).72 buyurtma=72 rezerv, takroriy buyurtma/to‘lov va summa xatosi0. Test server/tasklar to‘xtatilgan; eski LAN saqlangan. Bu hosting sig‘imi yoki real reboot/HTTPS qabuli emas.

## 2026-10-10: Waitress HTTP server - joriy holat

**BAJARILDI:** Waitress 3.0.2 + mavjud Handler uchun WSGI adapter; doimiy sessiya navbati, aniq proxy IPga ishonch, alohida LAN/HTTPS konfiguratsiya va managed stop.

**AMALDA TEKSHIRILDI:** 6 HTTP regressiya, 9 durable-runtime guruh, Edge login/savat/restart/profil/checkout; 8 parallel client, 30.91s, 418 request, p95 1437ms, p99 1938ms, HTTP/transport xatosi0. SQLite yozuv toqnashuvi, takroriy buyurtma, drain/restart va proxy spoof rad etilishi alohida nusxalarda sinaldi. Bu hosting sigimi emas.

**OCHIQ:** real HTTPS/proxy/sertifikat, OS service/autostart, monitoring/private disk ACL/backup va uzun production yuklama/DoS qabuli. #23/#225 materiallari, real telefon/PWA va biznes shartlari ochiq; Click tanaffusda. Tasdiqlangan dizayn saqlandi.

Yangi lokal server: http://127.0.0.1:61418/ . Asosiy LAN63473/origin56514 almashtirilmadi. Quyidagi avvalgi HTTP transport ochiq qaydlari tarixiy; joriy lokal holat [HTTP_SERVER_ACCEPTANCE.md](HTTP_SERVER_ACCEPTANCE.md), buyruqlar va rollback [HTTP_SERVER_RUNBOOK.md](HTTP_SERVER_RUNBOOK.md) da. Production deployment PASS emas.

---

## 2026-10-10: doimiy sessiya va kirish cheklovi

**PASS (alohida nusxa):** haqiqiy process restartidan keyin login/savat/profil/checkout; logout/expiry/parol/blok/rol revocation; restartda saqlanadigan10/60s cheklov, real61s expiry va14 parallel HTTP urinish.4 process counter va stable-key/revoke/cleanup2 testi, avvalgi2 revocation testi,6 konfiguratsiya holati o‘tdi. Edge brauzerida login→savat→restart→profil/checkout qayta ochildi;1280/390px dalillar. Jismoniy telefon emas.

**Amalga oshirildi:** alohida private SQLite sessiya/limit/key, managed LAN/HTTPS-staging konfiguratsiya tekshiruvi, maxfiy qiymatsiz cheklangan log, tartibli stop. **Production PASS emas:** mavjud http.server transporti, tashqi HTTPS/proxy/client-IP/yuklama va OS service qabuli ochiq. Eski LAN63473/56514 jarayonlari va foydalanuvchi sessiyalariga tegilmadi; yangi backend hozir faqat50945 sinovida. Click0/0, #23/#225 materiallari ochiq. Ma’qullangan mobil dizayn saqlandi.

[Aniq natijalar va chegaralar](DURABLE_RUNTIME_REPORT.md) · [ishga tushirish/to‘xtash](RUNTIME_RUNBOOK.md). Kelishilgan buyurtma oqimi o‘zgartirilmadi.

## Buyurtma va xodimlar jarayoni — 2026-10-10

Boshlang‘ich commit2261a53. Foydalanuvchi **hozirgi mobil ko‘rinishni ma’qulladi**. Bu vizual qabul qaydi; barcha jismoniy telefon funksiyalari yoki PWA o‘rnatilishi PASS degani emas. Bosh sahifa, banner, kartalar, menyu va HAO + MARKET saqlanadi.

[Bandma-band yakuniy holat, kod/DB dalili va keyingi ochiq ish](ORDER_STAFF_CLOSURE.md).

## 2026-10-10: mahsulot kartalari va operator orqali kiritish

**PASS:** 23 asosiy mahsulot havolasi; yangi nusxada 22 qoldiqli mahsulot → variant/savat, #225 stock0 cheklovi. Mavjud admin/operator/omborchi bilan haqiqiy formalarda kategoriya42 → mahsulot251 → ikki turli surat/asosiy/tartib → ikki variant/narx → har variantga5 kirim → qayta tahrirlash → xaridor galereya → M×2=50000 so‘m. Sinov IDlari oddiy katalogdan ajratilgan. 1280/390px dalillar; haqiqiy telefon tekshirilmadi.

**Tuzatildi:** buzilgan rasm almashtirish formani yo‘qotardi; endi422 forma ichida, tartib/manba/checkbox qiymatlari saqlanadi, eski rasm DBda qoladi. Fayl qayta tanlanadi. 3 tegishli avtomatik regressiya PASS; ikki yakuniy browser-run errors0. Bosh sahifa/dizayn/Click saqlandi.

**MA’LUMOT KUTILMOQDA:** #23 hudiga mos surat va kelib chiqish maqomi; #225 butsa suratlari/model/tavsif/variant/kirim miqdori. Barcha23 uchun tavsif/SKU/tuzilmali kategoriya va haqiqiy kontent tasdig‘i ro‘yxatlangan. Mahsulotlar yashirilmadi. Oldingi production/sessiya, real telefon/PWA, biznes shartlari va Click provider qabuli ochiq; bu safar qayta tekshirilmagan.

[Hisobot va aniq URLlar](CATALOG_ENTRY_ACCEPTANCE_REPORT.md) · [yagona materiallar ro‘yxati](CATALOG_MISSING_MATERIALS.md) · [desktop/mobil ekranlar](CATALOG_ENTRY_GALLERY.html).

## 2026-10-10: desktop header — HAO + MARKET

LAN63473 → mavjud origin56514. `home_restore.navigation()` har so‘rovda `index.html` headerini o‘qiydi. Undagi desktop span `HAOMARKET` → `MARKET`; yashil HAO, CSS va mobil yashirish qoidasi o‘zgarmadi. Oldingi HTTP javobida eski matn bor edi (`Cache-Control: no-store`); kesh deb taxmin qilinmadi. Server restarti kerak bo‘lmadi.

**PASS:** aynan LAN URL oddiy brauzer reloadidan so‘ng1280px da yashil HAO + MARKET;390px da avvalgidek faqat HAO. Service worker nazorati yo‘q, JS/HTTP500 xatosi0. [Natija](.audit/action-browser-20261008-160951/browser-1791604688342/result.json), [desktop](.audit/action-browser-20261008-160951/browser-1791604688342/header-1280.png), [mobil](.audit/action-browser-20261008-160951/browser-1791604688342/header-390.png).

## 2026-10-09: bannerga moslik filtri — eng oxirgi qoida

Avval moslik, keyin yaratilgan vaqt bo‘yicha eng yangi5tagacha. Hozir **19 Paxtali beysbolka,18 Klassik charm kamar,17 Minimalistik bel sumkasi**. Paypoq faqat bannerdan chiqarildi; katalogda qolgan. Sharf va eski tik kiyim suratlari keng kesilishga mos emas; son3ta bo‘lgani uchun nomos mahsulot qo‘shilmadi. Qo‘lda tanlash jarayoni yo‘q.

6 tegishli avtomatik test PASS; LAN1280/390px barcha3 slayd/6 CTA/avtomatik qaytish tekshirildi. [Mezonlar va dalillar](BANNER_ELIGIBILITY_REPORT.md), [desktop/mobil skrinshotlar](BANNER_ELIGIBILITY_GALLERY.html). Dizayn, boshqa bo‘limlar, baza, original rasmlar va Click saqlandi. Jismoniy telefon tekshirilmagan.

## 2026-10-09: hero to‘liq maydonni qoplaydi — oxirgi talab

Faqat hero `picture/img` qatlamlari to‘liq kenglik/balandlik va `cover`ga o‘tkazildi; desktop/mobil fokuslari moslandi. Oldingi hero uchun `contain` talabi shu yangi topshiriq bilan almashtirildi; kartalarning `contain` holati saqlandi. 350/420px balandlik, menyu, kategoriya va karusel JS o‘zgarmadi.

**PASS:** haqiqiy LANda1280/390px, barcha5 slayd, 10 haqiqiy CTA bosishi, rasm yuklanishi/to‘liq qoplash va avtomatik boshiga qaytish. JavaScript/HTTP500 xatosi0. [Hisobot](HERO_COVER_REPORT.md), [10 skrinshot](HERO_COVER_GALLERY.html). **TEKSHIRILMAGAN:** jismoniy telefon. Asl baza/rasmlar va Click sozlamalariga tegilmadi.

## 2026-10-09: rasmlar avtomatik moslashuvi — joriy natija

LAN: **http://192.168.19.100:63473/**. [Bajarilgan ishlar, test va chegaralar](RESPONSIVE_IMAGES_REPORT.md), [oldin/keyin desktop va mobil ekranlar](RESPONSIVE_IMAGES_GALLERY.html).

**PASS:** original uploadni saqlash, EXIF/alfa, kattalashtirmasdan 320/640/960/1280/1600 nusxalar; 116 oldingi fayl hashlarining saqlanishi; responsive hero/karta/galereya. Edge brauzerida 360/390/640/1280/1920 px va DPR1/2 Network dalili; hero350/420px, qisqa ekranda320/360px; 4:5 kartalar. Mavjud5 mahsulotda ikki aylanish, 10 haqiqiy havola bosishi, #22 variant43→savat1. Alohida DB nusxasida mavjud operator formasi bilan upload/almashtirish PASS. **20 tegishli avtomatik test PASS**; bu to‘liq loyiha suite’i qayta qabul qilindi degani emas.

Asl baza, mavjud mahsulot/rasm/tasdiq/hisoblar saqlandi; Click0/0. **TEKSHIRILMAGAN:** jismoniy telefon. **Kutilmoqda:** #23 va#225 mos suratlari, oldingi biznes/production/PWA/Click tashqi qabul bandlari. Ular ushbu rasm vazifasida yopilmadi.

## 2026-10-09: uchta xaridor muammosi — tuzatish va haqiqiy LAN qabuli

**http://192.168.19.100:63473/** — [joriy sabab/tuzatish/dalil](LAN_THREE_FIXES_REPORT.md), [desktop/tor ekranlar](LAN_THREE_FIXES_GALLERY.html).

**PASS:** hero22/20/19/18/17, besh xil mavjud surat;1280 va360px da ikki to‘liq aylanish va10 haqiqiy CTA bosishi. Oddiy home/catalog/menu sinov kolleksiyasini ochmaydi; FINAL/Acceptance faqat `collection=tests` da. #1 oq ko‘ylakning mos arxiv rasmi tiklandi; #22 variant43→savat→hisoblagich1.13 tegishli avtomatik test PASS. Tasdiqlash holatlari, asl DB/rasmlar/hisoblar saqlandi; Click0/0.

Oldingi “hero uchun0ta mos surat / bloklangan” qaydi bu lokal preview uchun **bartaraf etildi**: karta suratini hero’da namoyish qilishga ortiqcha to‘sqinlik qilgan ikkita kod sharti tuzatildi. Bu suratlarni haqiqiy sotuv uchun tasdiqlash emas. #23 hudi va#225 butsa suratlari kutilmoqda; rasmsiz kartalar tartibli placeholder bilan ishlaydi. Haqiqiy telefon sinovi tekshirilmadi. Faqat shu uch muammo ustida ishlandi.


## 2026-10-09: xaridor ko‘rinishi — joriy natija

LAN: **http://192.168.19.100:63473/**. [Sabablar va har band dalili](CUSTOMER_CLEANUP_REPORT.md), [48 sinov yozuvi inventari](CUSTOMER_TEST_INVENTORY.md), [desktop/mobil ekranlar](CUSTOMER_CLEANUP_GALLERY.html).

**PASS:** sinov kolleksiyasini asosiy assortimentdan ajratish; avtomatik brauzer yangi IDlarini qayd qilish; umumiy karta shabloni va teng rasm maydoni; #22 paypoqning mavjud arxiv fayli; sevimlilar,360/390/640/768/1280px variant→savat va hisoblagich; variantsiz sinov kartasi, qoldiqsiz225, admin rasm ogohlantirishi.16 avtomatik test PASS. Mahsulot/kategoriya/variant/rasm/hisob/buyurtma jadvallari saqlangan, Click0/0.

**Hero — surat kutilmoqda:** eski250/249/248/247/246 turli IDlar bo‘lsa ham aynan bir xil rasmni ko‘rsatgan. Endi testlar chiqarilgan; asosiy assortimentda tasdiqlangan mos banner surati0. Oddiy sahifadagi ikki aylanish PASS emas. JSning o‘zi alohida nazorat DOM namunasida1280/390px, ikki to‘liq aylanishdan o‘tdi. Jismoniy telefon va uchta foydalanuvchi skrinshoti bilan bevosita taqqoslash tekshirilmadi. Oldingi tashqi ma’lumot/PWA/production bandlari ochiq.


## 2026-10-08: telefon sinoviga tayyor

LAN: http://192.168.19.100:63473/ ? [tarmoq, firewall, PWA cheklovi va stop tartibi](PHONE_ACCEPTANCE_READY.md). Tayyorgarlik PASS; haqiqiy telefon qabuli **TEKSHIRILMAGAN**. Yangi alohida nusxa, mavjud hisoblar, Click0/0; dizayn va asl ma’lumotlar saqlandi. Oldingi 63472 serveri hozir ishlamaydi.

## 2026-10-08: naqd to‘lov, sessiya va PWA — joriy qabul

**Joriy sinov: http://127.0.0.1:63472/**. [Yagona yangi hisobot va PASS/FAIL/TEKSHIRILMAGAN jadvali](REMAINING_ACCEPTANCE_REPORT.md), [desktop/mobil ekran dalillari](REMAINING_ACCEPTANCE_GALLERY.html). Boshlang‘ich `929ab32`/`43abec9` ishlari takroran yaratilmagan.

**PASS:** mavjud hisoblar bilan Edge formalarida #40 yetkazish→naqd pul→qisman/to‘liq tovar va pul qaytarish; takroriy so‘rovlar, taqiqlangan endpointlar, rol/bloklash eski/yangi sessiyada, oxirgi superadmin, DB/hisobot/audit tengligi. 50 000 so‘m qabul, 25 000+25 000 qaytarildi; yakuniy stock2/reserved0. Qisman refund summasi va bir soniyali statuslar ko‘rinish tartibi tuzatildi. **6 tegishli avtomatik test PASS**; brauzerda 360/390/768/1280 xarid amallari PASS. PWA real tarmoq uzilishi, private cache0 va v5→v6 yangilanish PASS; installability xatosi yo‘q.

**TEKSHIRILMAGAN:** OS darajasida PWA o‘rnatish/qayta ochish, jismoniy telefon, production servis/HTTPS/SMTP/sessiya qabuli, noldan katta yetkazish haqini refund qilish. **Ma’lumot kutilmoqda:** haqiqiy mahsulot/surat/hujjatlar, biznes tarif/shart/rekvizitlari, Click/fiskal provider qabuli. Oldingi ochiq bandlar yangi hisobotda saqlangan. Click 0/0; asl baza, oldingi 55600 nusxasi va 89 eski rasm o‘zgarmagan. Test hisoblari to‘liq tiklangan; yangi hisob/rol yaratilmagan.

Quyidagi sanali hisobotlar tarixiy; joriy natija yuqoridagi yagona hisobotda.


## 2026-10-08: to‘rt bosqich — yakuniy mahalliy qabul

**Sinov: http://127.0.0.1:55600/**. [Yagona hisobot](STAGES_REPORT.md), [desktop/360/390 ekranlari](STAGES_GALLERY.html). Ishchi o‘zgarishlar saqlandi; mavjud hisoblar ishlatildi, yangi hisob/rol yaratilmagan. Asl baza va 89 eski rasm fayli o‘zgarmagan, Click 0/0.

**Bajarildi va tekshirildi:** ko‘p tanlov, birlik, kategoriya himoyasi, qoralama/qayta ochish, variant xatosida qiymatlarni saqlash, surat yuklash/asosiy/tartib/almashtirish/olish. Mobil file-input chiqishi va eski admin asset keshi tuzatildi. **31 avtomatik test PASS.** Haqiqiy Edge formalari: #244 blanka; #250 mahsulot, #37 yetkazish/qaytarish, #38 bekor qilish; server vakolatlari va eski sessiyada huquq bekor qilinishi. Yangi hisobot filtrlari va #37/#38 raqamlari bazaga teng: tushum 0, to‘lanmagan 42 000 so‘m, qaytarilgan pul 0. Yetkazish to‘lovni tasdiqlamadi. Naqd to‘lov/pul qaytarishning musbat holati avtomatik sinovda, brauzerda esa to‘lanmagan tovarni qaytarish sinaldi.

**Nusxada tiklash PASS:** `.audit/stages-restore-1791450352/result.json`; ikki migratsiya, eski ID/yozuv/narx/tarix/hisob/rol/parollar va media saqlandi. Asl bazaga migratsiya qo‘llanmadi. Mavjud 51747 preview ham saqlandi.

**Tekshirilmadi / kutilmoqda:** jismoniy telefon, production servis/sessiya/HTTPS/SMTP/PWA qabul, haqiqiy mahsulot fotosi/hujjati va biznes rekvizit/tarif/shartlar; Click/fiskal provider qabuli; asl hisoblar bilan productionga o‘tish. Banner uzoq aylanishi bu bosqichda qayta sinalmagan, uning kodi/dizayni o‘zgarmadi. To‘liq ro‘yxat va test chegaralari [hisobotda](STAGES_REPORT.md).

Quyidagi 2026-10-08 qaydlari bosqichma-bosqich tarix; ulardagi «kutilmoqda» bandlarining joriy natijasi yuqorida va yagona hisobotda.

## 2026-10-08: to‘rt bosqich — oraliq tekshiruv

Sinov nusxasi: **http://127.0.0.1:55600/**, `.audit/action-browser-20261006-155842/haomarket.db`. Asl baza va oldingi 51747 nusxasi saqlanadi. Zaxira: `.audit/stages-backup-1791284316/` (asl baza, manba nusxa, yuklangan fayllar); har server yangilashidan oldin nusxa ichida `before-upgrade-*.db` olinadi. Yangi hisob/rol yo‘q; Click 0/0.

**1-bosqich, qisman yakunlandi:** ko‘p tanlov va o‘lchov birligi, meros maydonlar, kategoriya almashtirishda eski qiymatlarni saqlash himoyasi; variant validatsiyasida 422 bilan forma va qiymatlar qaytadi. Eski matnli kategoriyali kartochkaning variant/suratlari tahrir oynasida saqlanadi. To‘rtta avtomatik test PASS (`.audit/actions-afa3e4a98e69`). Mavjud admin/operator bilan haqiqiy Edge formalari PASS (`.audit/action-browser-20261006-155842/browser-1791449127098/result.json`, mahsulot #244): ko‘p tanlov, kg, qoralama, MXIK xatosi, takroriy SKU, kategoriya himoyasi. 320/360/390/768/1280 kengliklar o‘lchandi, 390/1280 ekranlari saqlandi. Jismoniy telefon tekshirilmadi.

**Qolgan ishlar:** suratni olib tashlash amali va to‘liq oqimni brauzerda yakunlash; vakolat/buyurtma/ombor regressiyasi; hisobot filtrlari va bazaga solishtirish; nusxadan tiklash dalili; rasmiy savdo/soliq manbalari va yakuniy hisobot. Avvalgi production, sessiya, PWA jismoniy qabul, SMTP, haqiqiy mahsulot/surat/rekvizit va Click provider bandlari ochiq.

**2–3-bosqich avtomatik qabul:** 25 test PASS: mavjud rollar va taqiqlangan endpointlar, eski sessiyada huquq bekor qilinishi, oxirgi superadmin, aniq omborchiga tayinlash/begona buyurtma, parallel handoff/jo‘natish/kirim, oxirgi dona uchun ikkita parallel so‘rov, rezerv/rollback/bekor/qaytarish/to‘lov, eski tarix va import saqlanishi. Dalil: `.audit/actions-c2e55f6b6436`, `actions-2e92e8b202c6`, `actions-5787723df818`, `actions-c5f5511588b5`. Oxirgi dona testi mavjud bir xaridorning ikki mustaqil sessiyasida bajarildi; yangi hisob yaratilmagan. To‘liq brauzer qabulining yakuniy natijasi hali kutilmoqda.

**4-bosqich kod va avtomatik test:** kategoriya/mahsulot filtri, buyurtmaga mas’ul omborchi filtri, statuslar jamlanmasi, to‘langan/to‘lanmagan/qaytarilgan pul va yetkazish haqili buyurtma summalari. Mahsulot tushumi va umumiy buyurtma summasi aniq ajratilgan. Omborchi boshqa xodim filtrini yuborsa ham o‘ziga biriktirilgan buyurtmalarni ko‘radi; moliya summalari berilmaydi. 6 yangi test PASS (`.audit/actions-514898503c20`); brauzer filtrlari tekshiruvi kutilmoqda.

**Saqlash/tiklash dalili:** `.audit/stages-restore-1791449675/result.json`: asl 14 jadval va oldingi preview o‘zgarmagan; nusxada migratsiya 26 jadvalga o‘tdi, eski ustunlar/ID/qiymatlar saqlandi, ikkinchi migratsiya yozuvlarni takrorlamadi; alohida `restored.db` zaxiraga teng. Asl bazaga migratsiya qo‘llanmagan.

## 2026-10-06: xaridor surat yozuvlari — joriy natija

Sinov: **http://127.0.0.1:51747/**. [Surat manbalari](http://127.0.0.1:51747/surat-manbalari), [hisobot](PHOTO_ATTRIBUTION_REPORT.md), [22 desktop/mobil skrinshot](PHOTO_ATTRIBUTION_GALLERY.html).

**Bajarildi:** banner/karta/galereyadagi texnik namuna va litsenziya yozuvlari alohida manbalar sahifasiga ko‘chirildi; footer havolasi qo‘shildi. 23 rasmga bog‘langan qayd, muallif/manba/litsenziya/o‘zgartirishlar saqlangan. Demo va tasdiqlanmagan holatlari o‘zgarmadi, hech bir mahsulot avtomatik tasdiqlanmadi.

**Brauzerda tekshirildi:** 1280/360/390px, bosh sahifa/katalog/mahsulot/manbalar; kichik surat, modal, mobil surish, variant va savat, footer havolasi. **Avtomatik:** 20 test PASS; 27 jadval zaxira bilan bir xil. Asl baza, adminlar va Click 0/0 saqlandi. **Tekshirilmadi:** jismoniy telefon; karuselning uzun aylanish sinovi bu bosqichda takrorlanmadi. Avvalgi ma’lumot kutilayotgan bandlar saqlanadi.

## 2026-10-06: banner kompozitsiyasi — joriy natija

Sinov: **http://127.0.0.1:51747/**. [Hisobot](BANNER_COMPOSITION_REPORT.md), [5 slayd × 4 kenglik skrinshotlari va video](BANNER_COMPOSITION_GALLERY.html), [AI kompozitsiyalari manbalari/litsenziyalari/promptlari](BANNER_COMPOSITION_ASSETS.md).

**Bajarildi:** tor52%/contain rasm o‘rniga to‘liq maydonni qoplaydigan alohida desktop/mobil banner kadrlari, cover/object-position, chap/past gradient. 360px kesilishi va shiorning mahsulotga tegishi tuzatildi. Menyu, shior, lime rang, kategoriya karuseli va eng yangi5 tartibi saqlandi. Namuna fonlari AI tahrirlangan deb belgilangan; original galereya suratlari tasdiqlanishi yoki mahsulot sanasi o‘zgarmadi. Demo kompozitsiyalar faqat test bazasiga bog‘langan.

**Brauzerda tekshirildi:** 242/241/240/239/238 slaydlarining har biri360/390/675/1280px da ko‘rildi;20 ekran dalili,10 haqiqiy CTA bosishi. Desktop1280 va mobil390 da har birida ikki to‘liq5 soniyalik aylanish PASS; JS exception yo‘q. **Avtomatik:**18 tegishli regressiya testi PASS. Asl14 jadval, manba27 jadval va joriy sinov27 jadval zaxiralar bilan bir xil. Click runtime0/0, mavjud adminlar saqlandi. Oraliq ENOSPC urinishidan keyin vaqtinchalik brauzer keshi tozalanib, yakuniy sinov to‘liq qayta o‘tdi.

**Tekshirilmadi:** jismoniy telefon; Texnoo skrinshotlari bilan bevosita taqqoslash (fayllar mavjud emas). **Ma’lumot kutilmoqda:** haqiqiy SKU uchun tasdiqlangan keng banner fotosuratlari;239 uchun ikkinchi haqiqiy rakurs. AI kadrlar real inventar fotosi deb tasdiqlanmagan. Oldingi production/sessiya/PWA/SMTP, biznes va provider qabul bandlari saqlanadi.

## 2026-10-06: yetishmayotgan suratlar — so‘nggi natija

Sinov: **http://127.0.0.1:51747/**. [Joriy hisobot](PHOTO_FOLLOWUP_REPORT.md), [desktop/mobil skrinshotlar va yangi banner videosi](PHOTO_FOLLOWUP_GALLERY.html), [manbalar/litsenziyalar](PHOTO_SOURCES.md).

**Bajarildi:** 238 karnay va 240 kubiklar jamlanmasi uchun aynan bir mahsulotning ikki rakursi topildi va operatorning haqiqiy formalaridan yuklandi. Jami 13 ta litsenziyali namuna foto, confirmed=0; haqiqiy SKU fotosi sifatida tasdiqlanmadi. Demo chizmalar bannerga qat’iy kirmaydi; yangi beshlik **242, 241, 240, 239, 238**. Dizayn/CSS/menyu saqlandi.

**Brauzerda tekshirildi:** 1280/360/390 px; kichik surat, modal ochish/yopish/Escape, mobil surish; eski ko‘rsatish/yopish va matnli o‘tkazish/kattalashtirish boshqaruvlari yo‘q. Har kenglikda bannerning ikki to‘liq aylanishi; 15 CTA, 13 rasm HTTP 200, JavaScript xatosi yo‘q. Ikki mahsulot qolgan holatda 2 slayd va autoplay ham sinaldi, sozlama qaytarildi. **Avtomatik:** ushbu bosqichda 17 tegishli test PASS. Asl baza, hisoblar, variant/narx/qoldiq/buyurtmalar saqlandi; Click 0/0.

**Tugallanmagan / ma’lumot kutilmoqda:** 239 dagi aynan shu kastryulkaning ikkinchi rakursi topilmadi. Bitta mavjud foto saqlangan. Boshqa idish bilan almashtirilmagan. **Tekshirilmadi:** jismoniy telefon; Uzum jonli karta/galereya/modal/swipe bilan bevosita vizual taqqoslash (oldingi CAPTCHA cheklovi). Oldingi production/sessiya/PWA/SMTP, haqiqiy assortiment, biznes va provider qabul bandlari saqlanadi. Quyidagi 238/240 surat yetishmasligi haqidagi qaydlar tarixiy.

## 2026-10-06: fotosuratlar, karta va galereya — joriy qabul

Sinov: **http://127.0.0.1:51747/**. [Yagona joriy hisobot](PHOTO_REFRESH_REPORT.md), [desktop/mobil ekranlar va video](PHOTO_REFRESH_GALLERY.html), [surat manbalari/litsenziyalari](PHOTO_SOURCES.md). Quyidagi 51197 va chizma haqidagi qaydlar avvalgi funksional sinov dalili; hozirgi vizual natija emas.

**Bajarildi:** dizaynning umumiy uslubi saqlandi; katta suratli ixcham kartalar, kichik surat → asosiy surat → modal galereya, mobil surish, ikonka/Escape orqali yopish; reyting faqat haqiqiy sharh bo‘lsa. Operator formasidan 9 ta litsenziyali namuna foto, confirmed=0; asosiy surat va tartib qayta saqlandi. Eski fayllar saqlangan. Ommaviy demo cheklovi konfiguratsiyasiz nusxada ham test qaydlarini hisobga oladi.

**Brauzerda tekshirildi:** 1280/360/390 px, 7 mahsulotning variant/sevimlilar/savati; mavjud fotolarning tanlanishi, kattalashtirilishi va mobil surish; 5 mahsulot havolasi barcha kengliklarda; har kenglikda bannerning ikki to‘liq aylanishi. 1280/390 video mavjud. JavaScript xatolari aniqlanmadi; 9 rasm HTTP 200/image-webp. **Avtomatik:** 25 tegishli test PASS. Asl baza 14 jadval, manba nusxa 27 jadval bir xil; mavjud hisob/narx/variant/qoldiq/buyurtma/to‘lovlar saqlandi. Click 0/0.

**Qisman / ma’lumot kutilmoqda:** 236/237/241/242 — ikki rakurs; 239 — bitta, ikkinchisi kerak; 238 simli karnay va 240 kubiklar jamlanmasi — mos juftlik topilmadi, placeholder. Bular namuna fotosuratlar, haqiqiy sotilayotgan SKU fotosi deb tasdiqlanmagan. **Tekshirilmadi:** jismoniy telefon, jonli Uzum mahsulot galereyasi (CAPTCHA), haqiqiy Click/provider. Yangi buyurtma bu bosqichda bajarilmadi; eski #29–35 saqlandi. Oldingi production/sessiya/PWA/SMTP hamda haqiqiy assortiment/biznes ma’lumotlari bo‘yicha ochiq bandlar saqlanadi.

## 2026-10-06: yetti toifa haqiqiy brauzer formalarida

[Yagona yangi hisobot](SEVEN_CATEGORY_REPORT.md), [ekranlar va banner videosi](SEVEN_CATEGORY_GALLERY.html). Sinov: **http://127.0.0.1:51197/**. Mahsulotlar **236–242**, buyurtmalar **29–35**. Mavjud hisoblar bilan kategoriya → operator mahsulot/surat/variant → ombor kirimi → xaridor savat/buyurtma → operator tayinlash → ombor yetkazish brauzerda PASS. Har mahsulotda 2 turli **tasdiqlanmagan DEMO** surat, 2 variant; qoldiq A/B 4/3, rezerv 0; yetkazilgan buyurtmalar naqd to‘lov kutilmoqda holatida.

**Bajarildi:** surat almashtirish va eski faylni saqlash; qat’iy lokal demo preview. **Avtomatik:** 15 maqsadli test PASS, ommaviy demo filtri va bazalar saqlanishi tekshirildi. **Brauzer:** 360/390/1280 px formalar/galereya/savat; ikki banner aylanishi desktop va mobilda, 5 CTA, reduced-motion, rol 403 va audit. **Tekshirilmadi:** jismoniy telefon, haqiqiy Click/provider. **Ma’lumot kutilmoqda:** haqiqiy mahsulotlar/surat huquqi, zarur MXIK/shtrix-kod/sertifikat, biznes tarif/shartlar. Oldingi production/sessiya/PWA/SMTP va boshqa ochiq bandlar saqlanadi. Asl baza va 64211 manba nusxasi o‘zgarmadi, yangi hisob/rol yo‘q, Click 0/0.

# HAO Market — yagona joriy holat

## 2026-10-06: banner — yaratilgan sana bo‘yicha avtomatik oxirgi 5 ta

[Joriy hisobot](BANNER_AUTO_REPORT.md), [desktop/mobil suratlar va video](BANNER_AUTO_GALLERY.html). Qo‘lda banner tanlash bekor qilindi: forma/saqlash kodi olib tashlandi, eski endpoint 410. Eski jadval/tarix saqlandi, saralashda ishlatilmaydi. Asosiy assortimentdagi faol va mos tasdiqlangan suratli mahsulotlar `created_at DESC, id DESC` bo‘yicha eng ko‘pi 5 ta; oddiy tahrir tartibni o‘zgartirmaydi. Ko‘rinish va 5 soniyalik almashish saqlandi.

**Tekshirildi:** 7 avtomatik test; alohida 61680 QA nusxasida yangi mahsulot beshlikka kirishi, eng eskisi chiqishi, tahrir/arxiv/faollashtirish, olti ekran kengligi, desktop/mobilda besh slayd bilan ikki to‘liq aylanish, beshta tugma havolasi va reduced-motion. Sinov yozuvlari dasturiy fixture bilan tayyorlandi; operator yaratish formasi bu safar qayta sinalmadi. Asl baza, 64211 bazasi, hisoblar va Click 0 saqlandi.

**64211:** mos tasdiqlangan haqiqiy surat hali yo‘q, shior/katalog havolasi chiqadi. Surat dalili kelgach keyingi sahifa yuklanishida avtomatik beshlik hisoblanadi; banner tanlash shart emas. Haqiqiy foto bilan vizual qabul va jismoniy telefon sinovi ochiq. Quyidagi qo‘lda tanlash haqidagi qaydlar tarixiy va amaldagi ko‘rsatma emas.

## 2026-10-06: oldingi uslubdagi fon banneri, faqat admin tanlovi

[Joriy banner hisoboti](BANNER_SELECTION_REPORT.md), [suratlar va 48 soniyalik ekran yozuvi](BANNER_SELECTION_GALLERY.html). Mahsulot nomi/narxi/tavsifi, oq rasm kartasi va ko‘rinadigan boshqaruvlar olib tashlandi. “Uslubingiz. Yangi kayfiyat.” oq-yashil shiori saqlandi. Mavjud kategoriya admini panelida tanlash/chiqarish/tartiblash, server vakolati va audit qo‘shildi. Kategoriya karuseli, kartalar va menyu saqlandi.

**Bajarildi / tekshirildi:** 7 avtomatik test; desktop/mobilning har birida ikki to‘liq aylanish, ikkala slayd havolasi, admin tanlovining saqlanishi/tartibi/chiqarilishi, reduced-motion va 3 rol uchun 403. Olti kenglikda tekshirildi. Sinov **63994** dagi alohida nusxada mavjud sun’iy mahsulotlar bilan bajarildi; yangi hisob/rol yo‘q.

**64211 joriy holati:** tasdiqlangan haqiqiy suratli banner mahsuloti tanlanmagan, shuning uchun shior va katalog havolasi; arxiv demo reklama chiqarilmaydi. **Ma’lumot kutilmoqda:** haqiqiy mahsulot fotosi/huquqi va o‘sha foto bilan yakuniy vizual qabul. Jismoniy telefon tekshirilmadi. Asl baza o‘zgarmadi; Click 0. Quyidagi oldingi 19 demo slaydli hisobot tarixiy, endi joriy banner emas.

## 2026-10-06: 64211 — mahsulot banneri va asosiy assortiment

Joriy ko‘rinish: **http://127.0.0.1:64211/**. [Batafsil hisobot](HOME_PRODUCTS_REPORT.md), [desktop/mobil suratlar va yozuv](HOME_PRODUCTS_SCREENSHOTS.html), [ID/nomli surat inventari](HOME_PRODUCT_PHOTOS.md). Quyidagi eski statik banner haqidagi qaydlar tarixiy; menyu, ranglar va kategoriya karuseli saqlangan.

**Bajarildi:** faol asosiy assortimentdan suratli banner; 5 soniya, indikator/tugma/touch/klaviatura/reduced-motion; umumiy test filtri; sevimlilar va bevosita yoki variantli xarid; ixcham suratsiz karta. Nusxaga ko‘chmagan namoyish manifesti, `Standart/Asosiy` uchun ortiqcha variant tanlash va touch/mouse pauzasi tuzatildi. Admin/Click funksiyalari o‘zgartirilmadi.

**Brauzerda tekshirildi:** 320/360/390/430/768/1280 px, barcha 19 slaydda ustma-ust tushish va gorizontal chiqish yo‘q; 44 px boshqaruvlar; tugma/touch/hoverdan so‘ng aylanish qaytishi, reduced-motion va klaviatura. Alohida 53679 nusxasida mavjud hisoblar bilan mahsulot **238 / variant 104** yaratilib surat yuklandi, banner/kartada ko‘rindi, nom/narx/asosiy surat tahrirlandi, sevimlilar va ikki turdagi savat amali bajarildi, arxivlangach banner/katalogdan yo‘qoldi. Sinov grafikasi haqiqiy tovar surati deb tasdiqlanmagan. Yakuniy kod bilan desktop va mobilning har birida ikki to‘liq aylanish ekran yozuvida PASS; alohida pauza/boshlash va ixcham placeholder ham PASS.

**Avtomatik tekshirildi:** 13 tegishli test PASS. 64211 dagi 26 jadval va asl bazadagi 14 jadval zaxira bilan aynan teng. Mavjud hisoblar saqlandi, yangi admin/rol yo‘q. Ikkala serverda Click bayroqlari 0.

**Ma’lumot kutilmoqda:** 39 faol asosiy mahsulotning haqiqiy surati/huquqi; 19 arxiv demo alohida belgilandi, 20 tasi “Surat tayyorlanmoqda”. **Tekshirilmadi:** jismoniy telefon; oldingi production/sessiya, biznes tarif/shartlar, PWA install va Click provider bandlari ochiq qoladi.

## 2026-10-06: mahsulotdan yetkazishgacha yangi nusxada qayta qabul

**Joriy funksional dalil:** [FULFILLMENT_RECHECK.md](FULFILLMENT_RECHECK.md), [ekranlar](FULFILLMENT_SCREENSHOTS.html). Sinov **http://127.0.0.1:64211/**; 61460 namoyish bazasining alohida nusxasi. Asl baza, manba nusxa va mavjud hisoblar saqlandi; yangi admin/rol yo‘q, Click 0.

**Bajarildi va brauzerda tekshirildi:** kategoriya/quyi kategoriya/xususiyatlar/meros; mahsulot/surat/variant/tahrir/arxiv; ombor kirimi; mavjud xaridor bilan variant/savat/manzil/buyurtma; operatorning aniq omborchiga yuborishi; profilning barcha statuslari; yetkazish, takroriy so‘rov, qaytarish va bekor; superadmin audit/huquq va eski sessiya 403. Mahsulot **235**, buyurtma **27 / HAO-2691974737** yetkazildi, **28 / HAO-2692726B83** bekor qilindi. Yetkazilgan buyurtma to‘lanmagan holda qoldi. Yakuniy qoldiq 4, rezerv 0, haqiqiy tushum 0.

**Tuzatildi:** savat miqdorini klaviaturada yozish serverga yuborilmas edi (`3` yozilib, reload `1`); endi saqlanadi. Checkout manzil ajratgichidagi `?` tuzatildi. Dizayn saqlandi. To‘liq Edge oqimi **120 viewport / 46 surat / 20 DB checkpoint**, so‘ng faqat savat/checkout qayta qabul qilindi. **14 avtomatik test PASS**; Click testlari ishga tushirilmadi.

**Ma’lumot kutilmoqda:** SMTP/email tasdiqlash (registratsiya nusxada customer yaratdi, xat jo‘natilmadi), haqiqiy mahsulot/rasm huquqi, MXIK/shtrix-kod, tasdiqlangan hudud/tarif va savdo/qaytarish shartlari. **Tekshirilmadi:** jismoniy telefon/PWA install, production server/sessiya/monitoring va Click/provider/fiskal qabul. Oldingi ochiq bandlar yopilmadi. Quyidagi sanali qaydlar tarixiy bosqichlarni ko‘rsatadi.

## 2026-10-06: karusel foydalanuvchi boshqaruvidan keyin qotib qolishi tuzatildi

[Yangi sabab/dalil hisoboti](CAROUSEL_FIX_REPORT.md), [qisqa va real vaqt ekran yozuvi](CAROUSEL_RECORDING.html). Tugmada qolgan pointer fokusi doimiy pauza qilardi; eski JS 24 soatlik disk keshida qolardi. Pauza/taymer qayta ishlanib, JS mazmuniy versiyasi va no-cache qo‘shildi. Eski keshli/workerli Edge profilida oddiy yangilash, desktop va 390px ekranda ikki to‘liq aylanish, ikkala tugma/hover/touchdan keyin qaytish va reduced-motion PASS. Oldingi umumiy «karusel tekshirildi» xulosasi bu holatni qamramagan. Dizayn, barcha baza qatorlari, adminlar va Click saqlandi; jismoniy telefon tekshirilmadi.

## 2026-10-06: xaridor sahifalari, karusel va namoyish suratlari

Joriy natija: [CUSTOMER_RESTORE_REPORT.md](CUSTOMER_RESTORE_REPORT.md), [16 ekran surati](CUSTOMER_RESTORE_GALLERY.html), [ID/nomli surat inventari](PRESENTATION_PHOTOS.md). Bosh banner saqlandi; karusel 5 soniyada silliq aylanadi. Katalog/mahsulot/savat/kirish/profil eski uslubga qaytdi. Faqat aniq namoyish bazasida 15 test mahsuloti alohida ko‘rinishda, 19 arxiv demo surati ko‘rsatiladi; suratlar haqiqiy deb tasdiqlanmadi. Edge: ikki to‘liq aylanish, hover/reduced-motion/touch, autentifikatsiya/variant/savat/checkout sahifasi va 40 ekran tekshiruvi PASS. 8 regressiya testi PASS. 20 faol mahsulot surati/dalili kutilmoqda. Asl baza, adminlar, ommaviy sayt va Click saqlandi. Quyidagi oldingi ko‘rinish hisobotlari tarixiy; yangi hisobot ularning dizayn holatini almashtiradi, biznes/production/PWA/Click bo‘yicha ochiq bandlarini yopmaydi.

## 2026-10-06: faqat bosh sahifa eski dizaynga qaytdi

Joriy bosh sahifa: http://127.0.0.1:61460/ ? eski index.html asosidagi oq yumaloq menyu, qora futbolkali banner va rasmli kategoriya karuseli. [Hisobot va 4 surat](HOME_RESTORE_REPORT.md). Edge 10 ekran + menu/search/carousel/link PASS. Boshqa sahifa/admin, barcha baza qatorlari va Click 0 saqlandi. Oldingi minimal bosh sahifa suratlari endi tarixiy. Yangi ilova skrinshot/video bu sessiyada mavjud emas: bevosita solishtirish kutilmoqda.


## 2026-10-06: dd9cea0 ko'rinish qabuli

[Yakuniy ko'rinish va aniq URLlar](VISUAL_REVIEW.md), [16 suratli galereya](VISUAL_GALLERY.html), [ID/nomli haqiqiy surat ro'yxati](MISSING_REAL_PHOTOS.md). Mobil bo'shliqlar/karta rasmlari va mahsulot sarlavhasi ixchamlashtirildi; admin rol nomlari o'zbekchalashtirildi. Edge: 8 sahifa x 5 kenglik = 40, so'ng faqat mahsulot uchun 5 tekshiruv PASS. Buyurtma/Click testlari qayta bajarilmadi. Sinov PID 12444, URL http://127.0.0.1:61460; asl baza va ommaviy sayt saqlandi. Click 0. Haqiqiy surat/biznes maydonlari hamda jismoniy telefon/PWA install ochiq.


2026-10-06. Boshlang‘ich commit **59de5a6**, tarmoq **final-catalog-20261006**, `.audit/final-work`. Ushbu jadval joriy vazifalar manbai. [Avvalgi hisobot](FINAL_STATUS_HISTORY.md) tarixiy dalil sifatida saqlandi; undagi eski URL va rol yo‘riqnomalari joriy ko‘rsatma emas.

## Aniq havolalar

| Kim / sahifa | URL |
|---|---|
| Sinov sayti | http://127.0.0.1:61460/ |
| Katalog | http://127.0.0.1:61460/katalog |
| Admin — kategoriya/xususiyatlar | http://127.0.0.1:61460/kirish?next=/admin/categories |
| Operator — mahsulotlar | http://127.0.0.1:61460/kirish?next=/admin/products |
| Operator — buyurtmalar | http://127.0.0.1:61460/kirish?next=/admin%3Fview%3Doperator |
| Omborchi | http://127.0.0.1:61460/kirish?next=/admin%3Fview%3Dwarehouse |
| Superadmin | http://127.0.0.1:61460/kirish?next=/admin/users |
| Suratli hisobot | [CONTINUATION_SCREENSHOTS.md](CONTINUATION_SCREENSHOTS.md) |

Mavjud kirish ma’lumotlari faqat lokal `.audit/action-browser-20261006-012021/ADMIN_LOGIN.txt` va `LOGIN.txt` da. Yangi hisob yoki rol yaratilmagan. Boshqa rol sessiyasi ochiq bo‘lsa, chiqib kerakli mavjud hisob bilan kiring.

## Vazifalar holati

«Bajarildi» faqat ko‘rsatilgan qamrovda. Avtomatik test, brauzer va tashqi qabul alohida ajratilgan.

| Band | Holat | Dalil / chegara |
|---|---|---|
| Admin kategoriya/xususiyatlar | **Bajarildi** | Edge: kategoriya, Brend/O‘lcham/Rang, label tahriri/reload/operator formasi. Avtomatik: meros/arxiv, faol variantni buzadigan sxema o‘zgarishini rad etish. |
| Operator mahsulot/surat/variant/narx | **Bajarildi** | Edge: qoralama → ikki sun’iy surat → 42/qora variant → nashr. Haqiqiy kontent qabuli alohida kutiladi. |
| SKU/shtrix-kod/MXIK | **Bajarildi** | Alohida maydonlar va izohlar; avtomatik testda saqlanish/buyurtma snapshoti. Rasmiy MXIK yoki shtrix-kod haqiqiyligi tasdiqlanmagan. |
| Import | **Bajarildi** | Joriy Unicode/import/migratsiya avtomatik testi; Edge import sahifasi. Shu safar import confirm brauzerda qayta bosilmadi; tarixiy dalil ADMIN_ACTION_AUDIT.md da. |
| Arxivlash/qayta nashr | **Bajarildi** | Edge: mahsulot 233 arxivda katalogdan yo‘qoldi, qayta nashrda tiklandi; ikki rasm, qoldiq va buyurtma 25 saqlandi. Stale/replay avtomatik testi ham o‘tdi. |
| Operator → aniq omborchi → yetkazish | **Bajarildi** | Edge to‘liq oqim va xaridor profilidagi holatlar; 10 baza checkpointi. |
| Kirim/rezerv/qoldiq/qaytarish | **Bajarildi** | Edge: kirim 4, rezerv 1, jo‘natilgach qoldiq 3/rezerv 0. Avtomatik parallel kirim/replay, qaytarish/karantin. |
| Vakolatlar va audit | **Bajarildi** | Edge sessiyalaridan 6 vakolatsiz POST rad etildi. Joriy avtomatik barcha write ruxsatlari, mavjud hisobni bloklash/tiklash va oxirgi superadmin himoyasi. Edge audit/huquqlar sahifalari ochildi; shu safar brauzerda huquq o‘zgartirilmadi. |
| Hisobotlar | **Bajarildi** | Avtomatik SQL bilan miqdor/tushum, cash/qaytarish, unpaid/cancelled ajratilishi. Edge hisobot sahifalari. |
| Bosh sahifa/katalog/galereya/savat/checkout | **Bajarildi** | Edge 110 ekran tekshiruvi, 390/1280 px da 8 menyu bosishi, zoom/touch/slayder/reduced-motion. Savat 80 px mobil, 96 px desktop. |
| To‘lov matnini soddalashtirish | **Bajarildi** | Texnik `cash_on_delivery` o‘rniga «Naqd to‘lov kutilmoqda». Baza qiymatlari o‘zgarmadi; yetkazish `paid` qilmaydi. |
| PWA kesh/offline | **Bajarildi** | Edge v5 → v6, begona kesh saqlandi, shaxsiy kesh 0. Proxy uzilganda admin/profil/buyurtma umumiy offline sahifasida. SW modeli ham o‘tdi. |
| PWA OS o‘rnatish/qayta ochish | **Tekshirilmadi** | Edge CDP `PWA.install` mavjud emas. Bu ilova o‘rnatilmaydi degan xulosa emas; PWA_ACCEPTANCE.md bo‘yicha qo‘lda qabul kerak. |
| Jismoniy telefon | **Tekshirilmadi** | Faqat viewport/touch emulyatsiyasi. Haqiqiy qurilma, klaviatura va OS qabuli bajarilmadi. |
| Haqiqiy mahsulot/rasm/huquq | **Ma’lumot kutilmoqda** | [IDli inventar](PHOTO_REVIEW_20261006.md): asl 38 mahsulotdan 37 demo/namuna, 1 moslik/huquqi noma’lum. Butsa 225 saqlandi, haqiqiy yuklangan surati yo‘q. |
| Savdo/qaytarish/yetkazish | **Ma’lumot kutilmoqda** | Boshqaruv mavjud; sahifalar ochildi, matnlar avtomatik tekshirildi. Haqiqiy hudud/tarif/muddat/shartlar kutiladi. Sinovdagi 17 000 so‘m tarif haqiqiy taklif emas. |
| Click provider sinovi/yoqish | **Tekshirilmadi** | «Click sozlamasini davom ettiramiz» deyilmaguncha davom ettirilmaydi. Ikkala flag 0; .env va Click kodi o‘zgarmadi; providerga so‘rov yuborilmadi. CLICK_READINESS.md rejasi saqlandi. |
| Click rekvizit maqomi/rotatsiya/provider qabuli | **Ma’lumot kutilmoqda** | Oldingi ochiq bandlar saqlandi; bu safar qayta tekshirilmadi. Mahalliy test provider tasdig‘i emas. |
| Fiskal/sertifikat/SMTP | **Ma’lumot kutilmoqda** | Haqiqiy rekvizit/qoidalar va tashqi qabul; LEGAL_READINESS.md hamda BUSINESS_REQUIREMENTS.md ochiq bandlari saqlandi. To‘lov tasdig‘i fiskal chek emas. |
| Production server/sessiya/rate-limit/yuk/monitoring/deploy | **Tekshirilmadi** | Alohida ishga tushirish bosqichi; ommaviy jarayon yangilanmadi. DEPLOYMENT_READINESS.md va MIGRATION_RUNBOOK.md ochiq bandlari saqlandi. |
| Asl baza migratsiyasi/haqiqiy operatsion login qabuli | **Tekshirilmadi** | Avvalgi nusxadagi migratsiya/restore dalili saqlandi, shu safar qayta bajarilmadi. Asl baza/hisoblar o‘zgarmadi. |

## Joriy test dalillari

- Asosiy Edge oqimi: `.audit/action-browser-20261006-012021/browser-1791262079436/result.json` — PASS, **85** kenglik, 34 surat, 10 checkpoint, 6 server rad javobi. Mahsulot 233, buyurtma 25. Summa **25 000 + 17 000 = 42 000 so‘m** saqlandi; to‘lov `cash_on_delivery` qoldi.
- Menyu/qolgan panellar: `browser-1791262175539/result.json` — PASS, **8 bosish**, **25** kenglik, 10 surat. Import, biznes matnlari, yetkazish, audit, huquqlar.
- PWA: `browser-1791262011420/result.json` — offline/cache PASS; OS install bajarilmadi. Yuqoridagi uch papka bir fixture ichida.
- `python -B tools/test_final_catalog.py` — **6/6**, `.audit/actions-80f5a17b8c52`.
- `PanelAudit`dagi Clickga tegishli bo‘lmagan 9 ta `test_audit_*` — **9/9**, `.audit/actions-e5a9efcab8dc`. Click testlari bu safar qayta bajarilmadi.
- `tools/test_sw.mjs` — PASS. Bu model; haqiqiy Edge offline sinovi undan alohida.
- Jami shu safar **15 Python regressiya testi**, SW modeli, 3 browser run. Avvalgi 47/15 testlar yangi qayta-run hisoblanmaydi.

## O‘zgargan fayllar

- `payment_labels.py`, `admin_workflow.py`, `server.py`: to‘lov ko‘rinishi o‘zbekchalashtirildi; hisob-kitob/status mantiqi o‘zgarmadi.
- `tools/browser_final.mjs`: checkout suratlari, arxiv/qayta nashr va saqlanish dalili.
- `tools/test_browser.mjs`: mobil/desktop menyular va qo‘shimcha admin panellari.
- `tools/inventory_review_photos.py`: read-only IDli surat inventari; URL query/fragment maxfiy token ehtimoli sabab hisobotga chiqarilmaydi.
- Ushbu holat, tarixiy nusxa, suratli hisobot, inventar va loyiha/reja hisobotlaridagi joriy havolalar.

## Ma’lumot va serverlar saqlandi

O‘zgarishdan oldin `.audit/continuation-backup-1791261897/` ichiga original/review SQLite backup va kod ZIP olindi; restart ham qo‘shimcha backup yaratdi. Sinov **61460/PID 14476**, baza `.audit/final-work/.audit/action-browser-20261006-012021/haomarket.db`. Ommaviy **59305/PID 27172**, boshqa `.audit/action-browser-20261002-140542/haomarket.db` nusxasi; unga bu branch tarqatilmadi. Yakuniy dalil `.audit/continuation-preservation.json` da. Login, .env, bazalar va browser profillari Gitga kiritilmaydi.

## Keyingi qabul uchun kerak

1. IDlarga mos haqiqiy surat/huquq, assortiment/narx/manba, tegishli MXIK/shtrix-kod/sertifikat.
2. Tasdiqlangan yuridik rekvizit, savdo/qaytarish/kafolat matnlari, haqiqiy hudud/usul/tarif/muddat.
3. PWA_ACCEPTANCE.md bo‘yicha kompyuterda o‘rnatish va jismoniy telefonda qabul.
4. Production server/sessiya/monitoring ishlarini alohida bajarish va yangi nusxada release qabulini tugatish. Hozir deploy qilinmagan.
5. Clickni faqat foydalanuvchining belgilangan so‘zidan keyin saqlangan reja asosida davom ettirish. Fiskal/SMTP tashqi ma’lumot va qabuli alohida.

Mustaqil sotuvchi ro‘yxatdan o‘tishi/kabineti keyingi bosqichda qoladi. Admin/operator/omborchi/superadmin taqsimoti o‘zgarmadi.


2026-10-12: [HTTPS media nusxa/startup himoyasi va hero cheklovi](HTTPS_HERO_HARDENING.md). Nusxa/startup tekshiruvi bajarildi; tashqi hero0 slayd sabab OCHIQ, foto foydalanish dalillari kerak. Haqiqiy telefon qabuli OCHIQ; Click0/0.


2026-10-12: [Banner qarori paketi](BANNER_DECISION_REPORT.md): #17–#19 original suratlari va6 static PK/mobil preview. Eski foto tasdiq dalili topilmadi; sayt hero0 slayd va haqiqiy telefon qabuli OCHIQ. Demo siyosati bo‘yicha aniq foydalanuvchi savoli yozildi; suratlar/bazalar o‘zgarmadi, Click0/0.


2026-10-12 yangilanish: foydalanuvchining alohida vaqtinchalik demo ruxsati bilan [ishlayotgan HTTPS karusel](DEMO_CAROUSEL_REPORT.md) **PASS**, runtime `84f7327`.19→18→17→19 PK/mobil autoplay/loop va real tugmalar tekshirildi. Bu eski0-slide holatidan keyingi demo natija; haqiqiy foto/litsenziya va jismoniy telefon qabuli OCHIQ. Asl/manba/HTTPS biznes bazalari va21 surat saqlangan; Click0/0.
