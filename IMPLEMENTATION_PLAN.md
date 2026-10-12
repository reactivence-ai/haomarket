> 2026-10-12: [HTTPS rasm tiklash hisoboti](HTTPS_PHOTO_RECOVERY.md). Yo?qolgan DB-bound presentation sidecar tiklandi:21 mahsulot surati va aniq test IDlari; tashqi1280/390 katalog/mahsulot/savat PASS. Runtime3d4d0fa, server59305 ishlamoqda. Hero0 slayd ? tashqi namoyish/tasdiq siyosati ochiq; #23/#225 mos suratlari va haqiqiy telefon qayta qabuli ochiq. Click0/0.

> 2026-10-10: tashqi HTTPS xarid qabuli yakunlandi. [HTTPS_PURCHASE_ACCEPTANCE.md](HTTPS_PURCHASE_ACCEPTANCE.md): HTTP308, desktop1280/mobil390 real Edge oqimi, buyurtmalar43/44, Secure sessiya va logout PASS. Profil chiqish tugmasi tiklandi. Waitress59305/PID5464 va tunnel ishlamoqda; Click0/0. Haqiqiy telefon, reboot/boot, monitoring, Click provider va #23/#225 materiallari ochiq.

## 2026-10-10: tunnel ulanishi yopildi

Mavjud tunnel yangi HTTPS-staging Waitress59305 va alohida https-review baza nusxasi bilan tiklandi. Apex/www200, local/external health/static/image mosligi PASS. [Tiklash hisoboti](TUNNEL_RESTORE_REPORT.md). Oldingi1033/origin yopiq to‘sig‘i bartaraf etildi. Keyingi ochiq ish: HTTP→HTTPS redirect, brauzer login/savat/checkout va to‘liq proxy client-IP qabuli; reboot/foydalanuvchisiz boot/monitoring hamda #23/#225 saqlanadi. Click0/0.

## 2026-10-10: HTTPS qabul to‘sig‘i

Tashqi tekshiruv bajarildi: TLS sertifikati PASS, ilova530/1033. Lokal konfiguratsiyadagi HAO tunnelining ulanishi0, origin59305 yopiq. Login/checkout uchun kerakli kod+baza bog‘lanishi tasdiqlanmagani sabab yozuvli tashqi sinov bajarilmadi. Keyingi qadam dashboard hostname route’ni lokal konfiguratsiya bilan solishtirish; keyin alohida HTTPS-staging instance va connectorni ulash alohida ish. Hozir avtomatik almashtirish yoki deploy yo‘q. [Joriy hisobot](HTTPS_ACCEPTANCE_REPORT.md). Reboot/foydalanuvchisiz boot/monitoring, Click tanaffusi va materiallar ochiq qoladi.

## 2026-10-10: operatsion tayyorgarlik

Windows AtLogOn task/supervisor va holat kuzatuvi tayyor; alohida nusxada lifecycle, duplicate guard, crash recovery va health tekshirildi. [Joriy dalillar va uzoq yuklama natijasi](SERVER_OPERATIONS_REPORT.md).

10 daqiqalik lokal yuklama yopildi:601.11s,8 client,5167 request,xato0,p95 1859ms;72 buyurtma/72 rezerv va summalar mos. Xotira va SQLite xato ko‘rsatkichlari hisobotda. O‘zgarmagan buyurtma/rol funksiyalari qayta yaratilmagan.

Keyingi ochiq qabul: haqiqiy Windows logon/reboot, mavjud xizmat identifikatori bilan foydalanuvchisiz boot, private disk ACL/backup, tashqi monitoring xabarlari; haqiqiy HTTPS/proxy/sertifikat. Domen/tunnel/LANni almashtirish boshlanmagan. #23/#225, real telefon/PWA va biznes shartlari ochiq; Click tanaffusda.

## 2026-10-10: Waitress HTTP server - joriy holat

**BAJARILDI:** Waitress 3.0.2 + mavjud Handler uchun WSGI adapter; doimiy sessiya navbati, aniq proxy IPga ishonch, alohida LAN/HTTPS konfiguratsiya va managed stop.

**AMALDA TEKSHIRILDI:** 6 HTTP regressiya, 9 durable-runtime guruh, Edge login/savat/restart/profil/checkout; 8 parallel client, 30.91s, 418 request, p95 1437ms, p99 1938ms, HTTP/transport xatosi0. SQLite yozuv toqnashuvi, takroriy buyurtma, drain/restart va proxy spoof rad etilishi alohida nusxalarda sinaldi. Bu hosting sigimi emas.

**OCHIQ:** real HTTPS/proxy/sertifikat, OS service/autostart, monitoring/private disk ACL/backup va uzun production yuklama/DoS qabuli. #23/#225 materiallari, real telefon/PWA va biznes shartlari ochiq; Click tanaffusda. Tasdiqlangan dizayn saqlandi.

Yangi lokal server: http://127.0.0.1:61418/ . Asosiy LAN63473/origin56514 almashtirilmadi. Quyidagi avvalgi HTTP transport ochiq qaydlari tarixiy; joriy lokal holat [HTTP_SERVER_ACCEPTANCE.md](HTTP_SERVER_ACCEPTANCE.md), buyruqlar va rollback [HTTP_SERVER_RUNBOOK.md](HTTP_SERVER_RUNBOOK.md) da. Production deployment PASS emas.

---

## 2026-10-10: sessiya/limit yakuni, production chegarasi

**Bajarildi va nusxada tekshirildi:** doimiy sessiya/CSRF/savat, barqaror signing key, logout/expiry/parol/rol/blok bekor qilish; restartdan omon qoladigan atomik10/60s cheklov va cleanup; managed start/check/log/stop. Haqiqiy HTTP restart va parallel sinovlar, Edge qisqa xarid yo‘li o‘tdi. [Dalillar](DURABLE_RUNTIME_REPORT.md), [tartib](RUNTIME_RUNBOOK.md).

**Keyingi ochiq texnik band:** productionga mos HTTP transport/adapter va yuklama/DoS qabuli; HTTPS/trusted-proxy/client-IP, OS service/autostart/monitoring hamda private disk ACL/backup. Global state write tranzaksiyasi tezlik chegarasi yuklamada sinalmagan. Mavjud LAN sessiyalarini uzmaslik uchun eski process saqlanmoqda; yangi boshqariladigan server50945 alohida nusxada. Bu productionga deploy emas.

PWA OS/jismoniy telefon funksional qabuli, biznes yetkazish/refund shartlari, #23/#225 haqiqiy materiallar ochiq. Click tanaffusda. Mobil vizual ma’qullash va yopilgan buyurtma oqimi saqlanadi.

## Buyurtma va xodimlar jarayoni — 2026-10-10

Boshlang‘ich commit2261a53. Foydalanuvchi **hozirgi mobil ko‘rinishni ma’qulladi**. Bu vizual qabul qaydi; barcha jismoniy telefon funksiyalari yoki PWA o‘rnatilishi PASS degani emas. Bosh sahifa, banner, kartalar, menyu va HAO + MARKET saqlanadi.

[Bandma-band yakuniy holat, kod/DB dalili va keyingi ochiq ish](ORDER_STAFF_CLOSURE.md).

## 2026-10-10: mahsulot kartalari va operator orqali kiritish

**PASS:** 23 asosiy mahsulot havolasi; yangi nusxada 22 qoldiqli mahsulot → variant/savat, #225 stock0 cheklovi. Mavjud admin/operator/omborchi bilan haqiqiy formalarda kategoriya42 → mahsulot251 → ikki turli surat/asosiy/tartib → ikki variant/narx → har variantga5 kirim → qayta tahrirlash → xaridor galereya → M×2=50000 so‘m. Sinov IDlari oddiy katalogdan ajratilgan. 1280/390px dalillar; haqiqiy telefon tekshirilmadi.

**Tuzatildi:** buzilgan rasm almashtirish formani yo‘qotardi; endi422 forma ichida, tartib/manba/checkbox qiymatlari saqlanadi, eski rasm DBda qoladi. Fayl qayta tanlanadi. 3 tegishli avtomatik regressiya PASS; ikki yakuniy browser-run errors0. Bosh sahifa/dizayn/Click saqlandi.

**MA’LUMOT KUTILMOQDA:** #23 hudiga mos surat va kelib chiqish maqomi; #225 butsa suratlari/model/tavsif/variant/kirim miqdori. Barcha23 uchun tavsif/SKU/tuzilmali kategoriya va haqiqiy kontent tasdig‘i ro‘yxatlangan. Mahsulotlar yashirilmadi. Oldingi production/sessiya, real telefon/PWA, biznes shartlari va Click provider qabuli ochiq; bu safar qayta tekshirilmagan.

[Hisobot va aniq URLlar](CATALOG_ENTRY_ACCEPTANCE_REPORT.md) · [yagona materiallar ro‘yxati](CATALOG_MISSING_MATERIALS.md) · [desktop/mobil ekranlar](CATALOG_ENTRY_GALLERY.html).

## 2026-10-09: rasmlar moslashuvi yakunlandi

Originalni saqlaydigan avtomatik WebP nusxalar, responsive hero/karta/galereya, ixcham350/420px banner va4:5 kartalar amalga oshirildi. LAN brauzerida besh kenglik, Network/DPR, ikki aylanish, havolalar, variant→savat; alohida nusxada mavjud operator upload/almashtirish tekshirildi. [Aniq PASS dalillari va chegaralar](RESPONSIVE_IMAGES_REPORT.md), [oldin/keyin](RESPONSIVE_IMAGES_GALLERY.html). Jismoniy telefon qabuli va oldingi tashqi ma’lumot/production/Click/PWA bandlari ochiq. Keyingi paket avtomatik boshlanmadi.

## 2026-10-09: uchta xaridor muammosi — tuzatish va haqiqiy LAN qabuli

**http://192.168.19.100:63473/** — [joriy sabab/tuzatish/dalil](LAN_THREE_FIXES_REPORT.md), [desktop/tor ekranlar](LAN_THREE_FIXES_GALLERY.html).

**PASS:** hero22/20/19/18/17, besh xil mavjud surat;1280 va360px da ikki to‘liq aylanish va10 haqiqiy CTA bosishi. Oddiy home/catalog/menu sinov kolleksiyasini ochmaydi; FINAL/Acceptance faqat `collection=tests` da. #1 oq ko‘ylakning mos arxiv rasmi tiklandi; #22 variant43→savat→hisoblagich1.13 tegishli avtomatik test PASS. Tasdiqlash holatlari, asl DB/rasmlar/hisoblar saqlandi; Click0/0.

Oldingi “hero uchun0ta mos surat / bloklangan” qaydi bu lokal preview uchun **bartaraf etildi**: karta suratini hero’da namoyish qilishga ortiqcha to‘sqinlik qilgan ikkita kod sharti tuzatildi. Bu suratlarni haqiqiy sotuv uchun tasdiqlash emas. #23 hudi va#225 butsa suratlari kutilmoqda; rasmsiz kartalar tartibli placeholder bilan ishlaydi. Haqiqiy telefon sinovi tekshirilmadi. Faqat shu uch muammo ustida ishlandi.


## 2026-10-09: xaridor ko‘rinishi — joriy natija

LAN: **http://192.168.19.100:63473/**. [Sabablar va har band dalili](CUSTOMER_CLEANUP_REPORT.md), [48 sinov yozuvi inventari](CUSTOMER_TEST_INVENTORY.md), [desktop/mobil ekranlar](CUSTOMER_CLEANUP_GALLERY.html).

**PASS:** sinov kolleksiyasini asosiy assortimentdan ajratish; avtomatik brauzer yangi IDlarini qayd qilish; umumiy karta shabloni va teng rasm maydoni; #22 paypoqning mavjud arxiv fayli; sevimlilar,360/390/640/768/1280px variant→savat va hisoblagich; variantsiz sinov kartasi, qoldiqsiz225, admin rasm ogohlantirishi.16 avtomatik test PASS. Mahsulot/kategoriya/variant/rasm/hisob/buyurtma jadvallari saqlangan, Click0/0.

**Hero — surat kutilmoqda:** eski250/249/248/247/246 turli IDlar bo‘lsa ham aynan bir xil rasmni ko‘rsatgan. Endi testlar chiqarilgan; asosiy assortimentda tasdiqlangan mos banner surati0. Oddiy sahifadagi ikki aylanish PASS emas. JSning o‘zi alohida nazorat DOM namunasida1280/390px, ikki to‘liq aylanishdan o‘tdi. Jismoniy telefon va uchta foydalanuvchi skrinshoti bilan bevosita taqqoslash tekshirilmadi. Oldingi tashqi ma’lumot/PWA/production bandlari ochiq.


## 2026-10-08: naqd to‘lov, sessiya va PWA — joriy qabul

**Joriy sinov: http://127.0.0.1:63472/**. [Yagona yangi hisobot va PASS/FAIL/TEKSHIRILMAGAN jadvali](REMAINING_ACCEPTANCE_REPORT.md), [desktop/mobil ekran dalillari](REMAINING_ACCEPTANCE_GALLERY.html). Boshlang‘ich `929ab32`/`43abec9` ishlari takroran yaratilmagan.

**PASS:** mavjud hisoblar bilan Edge formalarida #40 yetkazish→naqd pul→qisman/to‘liq tovar va pul qaytarish; takroriy so‘rovlar, taqiqlangan endpointlar, rol/bloklash eski/yangi sessiyada, oxirgi superadmin, DB/hisobot/audit tengligi. 50 000 so‘m qabul, 25 000+25 000 qaytarildi; yakuniy stock2/reserved0. Qisman refund summasi va bir soniyali statuslar ko‘rinish tartibi tuzatildi. **6 tegishli avtomatik test PASS**; brauzerda 360/390/768/1280 xarid amallari PASS. PWA real tarmoq uzilishi, private cache0 va v5→v6 yangilanish PASS; installability xatosi yo‘q.

**TEKSHIRILMAGAN:** OS darajasida PWA o‘rnatish/qayta ochish, jismoniy telefon, production servis/HTTPS/SMTP/sessiya qabuli, noldan katta yetkazish haqini refund qilish. **Ma’lumot kutilmoqda:** haqiqiy mahsulot/surat/hujjatlar, biznes tarif/shart/rekvizitlari, Click/fiskal provider qabuli. Oldingi ochiq bandlar yangi hisobotda saqlangan. Click 0/0; asl baza, oldingi 55600 nusxasi va 89 eski rasm o‘zgarmagan. Test hisoblari to‘liq tiklangan; yangi hisob/rol yaratilmagan.

Quyidagi sanali hisobotlar tarixiy; joriy natija yuqoridagi yagona hisobotda.


# Yakuniy katalog bosqichi: 2026-10-06

## 2026-10-06: dd9cea0 ko'rinish qabuli

[Yakuniy ko'rinish va aniq URLlar](VISUAL_REVIEW.md), [16 suratli galereya](VISUAL_GALLERY.html), [ID/nomli haqiqiy surat ro'yxati](MISSING_REAL_PHOTOS.md). Mobil bo'shliqlar/karta rasmlari va mahsulot sarlavhasi ixchamlashtirildi; admin rol nomlari o'zbekchalashtirildi. Edge: 8 sahifa x 5 kenglik = 40, so'ng faqat mahsulot uchun 5 tekshiruv PASS. Buyurtma/Click testlari qayta bajarilmadi. Sinov PID 12444, URL http://127.0.0.1:61460; asl baza va ommaviy sayt saqlandi. Click 0. Haqiqiy surat/biznes maydonlari hamda jismoniy telefon/PWA install ochiq.


## 2026-10-06: 59de5a6 dan keyingi davom

Yagona joriy holat: **[FINAL_STATUS.md](FINAL_STATUS.md)**. Bajarildi / tekshirilmadi / ma'lumot kutilmoqda alohida. 15 Python testi, SW modeli, Edge 110 ekran va 8 menyu bosishi; arxiv/qayta nashrda tarix/qoldiq/surat saqlandi. To'lov matnlari soddalashtirildi. [44 sahifa surati](CONTINUATION_SCREENSHOTS.md), [IDli surat inventari](PHOTO_REVIEW_20261006.md). Click o'chiq va ushbu foydalanuvchi uni davom ettirishni aytmaguncha rejada kutadi. Asl baza, mavjud hisoblar va ommaviy sayt saqlangan.


## 2026-10-06: final katalogni qayta qabul qilish

Alohida nusxada mavjud hisoblar bilan Edge brauzerida kategoriya/xususiyat tahriri, operator mahsuloti, katalog, variantli checkout, aniq omborchiga topshirish va yetkazish oqimi o'tdi. 8 baza checkpointi, 6 server rad javobi, 80 ekran tekshiruvi va 32 surat; tegishli 15 regressiya testi qayta o'tdi. SKU/shtrix-kod izohlari soddalashtirildi. Suratlar sun'iy test fixture: haqiqiy mahsulot/rasm qabuli **ma'lumot kutilmoqda**. Jismoniy telefon/PWA, Click provider va production server/sessiya ochiq qoladi. Asl baza, mavjud hisoblar va butsa saqlandi; Click ikkala flag 0.

Aniq havolalar, bosqichlar, ekran suratlari va cheklovlar: **[ACCEPTANCE_RECHECK.md](ACCEPTANCE_RECHECK.md)**.


Worktree `.audit/final-work`, tarmoq `final-catalog-20261006`; ommaviy 59305 serveriga tarqatilmagan. Sinov URL: http://127.0.0.1:61460. Kod commit: `607e702` + `e324df3`.

| Bosqich | Amalga oshirilgan | Tekshiruv / ochiq qism |
|---|---|---|
| Mavjud holat va saqlash | Git/rejalar/kod, server/baza, kod+DB+media zaxirasi; alohida worktree | Asl qatorlar zaxiraga teng; hisob/rol/parol o‘zgarmagan |
| Namuna va manbalar | Texnool Edge mobil/desktop ko‘rigi; rasmiy Uzum indekslangan yo‘riqnomasi; Lex/Soliq jadvali | Uzum brauzer CAPTCHA; aniq assortimentning huquqiy qabuli tashqi |
| Mahsulot muharriri | Bitta sahifa, qisman autosave, revision, validation, kodlar, olti blanka, xavfsiz arxiv | Yangi 6 avtomatik test; Edge kategoriya → e’lon oqimi |
| Dizayn va media | Ixcham home, galereya/zoom/swipe, boshlash/pause/reduced-motion, yagona navigatsiya | Edge 320/360/390/768/1280; screenshotlar FINAL_CATALOG_REPORT.md da |
| Ombor / hisob | Aniq mas’ul, server ownership, audit; kod snapshot va alohida fiskal holat | 9 rol, 24 panel, 8 tegishli P0/P1; oxirgi dona parallel xaridi; fiskal provider sozlanmagan |
| Saqlash / migratsiya | Qo‘shimcha ustunlar, qayta migratsiya, backup restore | Aslning yangi nusxasida idempotentlik va eski qiymatlar tasdiqlandi; aslga qo‘llanmagan |
| Hisobot / yo‘riqnoma | FINAL_CATALOG_REPORT, LEGAL_READINESS, operator/admin qo‘llanmalari | Ish egasining manual/visual qabuli, production server/sessiya, PWA install va tashqi ma’lumotlar ochiq |

**Joriy taqsimot:** kategoriya admini sxema; operator mahsulot va buyurtmani aniq omborchiga topshirish; omborchi faqat biriktirilgan buyurtma; superadmin nazorat va mavjud hisoblar vakolati. Eski besh bosqichli sahifalar o‘rniga bitta sahifa talabi ustun. Quyidagi sanali yozuvlar tarixiy dalil; joriy qabul holati [FINAL_CATALOG_REPORT.md](FINAL_CATALOG_REPORT.md) da. Click rivojlantirilmaydi va ikkala flag 0. Haqiqiy mahsulot/rasm, biznes shartlari, tariflar, fiskal/Click provider, PWA install, production server va sessiya bandlari yopilmagan.

# HAO Market: yagona amalga oshirish rejasi

## 2026-10-02: kategoriya va mahsulot interfeysi

Joriy foydalanish besh bosqichga moslashtirildi; kategoriya admini maydonlarni, operator mahsulot qiymatlarini kiritadi. Texnik kalit avtomatik, oddiy katalog izohi ixtiyoriy, audit saqlanadi. Eski qiymat/rol/hisoblar saqlangan. Amalga oshirilgan, avtomatik va Edge dalillari hamda qolgan chegaralar: **CATALOG_UX_REPORT.md**. 3+3 yangi/yangilangan, 9 rol va 24 panel testi; brauzerda kategoriya orqali mahsulotdan qadoqlashgacha oqim. Production server/sessiya va tashqi qabul bandlari ochiq qoladi. Quyidagi sanali dalillar tarixiy; yangi qayta-run hisoblanmaydi.


## 2026-10-02 — ustuvor rol va buyurtma oqimi

Joriy taqsimot: mavjud **product_admin = kategoriya administratori**, **operator = mahsulotlar + yangi buyurtmalar**, **warehouse = kirim/yig'ish/qadoqlash/jo'natish/yetkazish/qaytarish**, **superadmin = nazorat va huquqlar**. Quyidagi sanali eski taqsimotlar tarixiy bo'lib, joriy vakolat ko'rsatmasi emas. Yangi hisob/rol/panel yaratilmaydi.

Amalga oshirilgan: `categories.manage`, operator `products.manage`, kategoriya xususiyati tahriri va avtomatik forma; yangi mahsulotda category_id majburiy; yagona status nomlari; tranzaksiyali warehouse_tasks, mas'ulga olish, yig'ish ro'yxati va audit. Eski confirmed = Yangi, warehouse = Yig‘ilyapti, packing = Qadoqlandi; tarixiy statuslar o'chirilmaydi. Oqim new → warehouse → packing → shipped → delivered. Bekor/qaytarish/to'lov qoidalari alohida saqlanadi.

Avtomatik va brauzer dalillari **ROLE_WORKFLOW_REPORT.md** da. Yagona yakuniy holat **FINAL_STATUS.md**; joriy foydalanish **ADMIN_QUICK_GUIDE.md** va **PRODUCT_ADMIN_GUIDE.md** da. Production server/sessiya, haqiqiy mahsulot/rasm/biznes/tarif, Click provider va PWA OS install bandlari ochiq qoladi.

## ec2d7b1 dan keyingi yakun — 2026-09-30

Yagona vazifalar matritsasi va tashqi bog'liqliklar **FINAL_STATUS.md** da. Mahsulotlarni mavjud adminlar boshqaradi; seller onboarding keyingi bosqich. Bajarilgan panellar qayta yaratilmagan, yangi hisob yoki rol qo'shilmagan.

- **Amalga oshirilgan:** `mailer.py` TLS SMTP va public originli email havolalari; media/env/to'ldirilgan settings backup-restore tekshiruvi; rate-limitga mos brauzer harness va original nusxa uchun read-only qabul. Lokal commitlar 4282d21, f6766c8.
- **Avtomatik:** 6 mail testi PASS. f6766c8 arxividan yangi original nusxada migratsiya/tiklash PASS, 14 eski jadval va user/parol/tarix saqlandi; 25 media, konfiguratsiya va alohida sintetik settings tiklandi. Windows ZIP yo'l xatosi nusxa sinovida topilib tuzatildi.
- **Brauzer:** yetkazishli to'liq product/stock/cart/checkout/fulfilment/cash/return/refund/cancel oqimi, 85 viewport o'lchovi PASS. Originaldan tiklangan login nusxasida operator/omborchi read-only sahifalar, 40 o'lchov PASS. UI install yoki asl parol login deb belgilanmaydi.
- **Bloklangan/rejalashtirilgan:** haqiqiy kontent/huquqli surat, savdo/qaytarish/hudud/tarif, asli login va mavjud hisob vakolati qarori, Click outbound/provider, PWA OS install, production serving/session/HTTPS/SMTP qabul. DEPLOYMENT_READINESS.md texnik cheklovlarni ochiq qoldiradi; bular credential kiritishning o'zi bilan tugamaydi.

Keyingi ish: FINAL_STATUS.md dagi ertangi qabul ro'yxati. Asl bazaga hozir migratsiya qo'llanmaydi.

## 5c9e84c dan keyin: release repetitsiyasi va yakuniy holat

Joriy yagona tasnif: **FINAL_STATUS.md** — amalga oshirilgan / test bilan tasdiqlangan / tekshirilmagan / tashqi ma'lumot kutilayotgan. Oldingi ochiq mahsulot/surat, savdo/qaytarish, haqiqiy yetkazish, Click provider va PWA install bandlari saqlandi. PROJECT_STATUS.md shu manbaga yo'naltiradi; tarixiy hisobotlar o'chirilmagan.

Amalga oshirilgan: `tools/rehearse_migration.py`, MIGRATION_RUNBOOK.md, ADMIN_QUICK_GUIDE.md. Nusxada tekshirilgan: backup → ikki marta migratsiya → committed koddan server/katalog → alohida login nusxasida mavjud operator/omborchi → buyurtma/ombor/hisobot; buzilgan nusxani backupdan tiklash → qayta migratsiya → qayta HTTP qabul. 14 eski jadval, eski ID/narx/tarix va asl parollar saqlangan; 25 noyob media fayli tekshirildi. Sinov DBdan biror mahsulot/tarif/hisob ko'chirilmadi.

Foydalanuvchi ruxsati bilan **faqat alohida login nusxalarida** mavjud operator/omborchi uchun vaqtinchalik parol yaratildi. Original va toza migrated/restored nusxa parollari o'zgarmadi. Asl parollar bilan login hali tekshirilmagan. Originalda superadmin/product_admin hisoblari yo'q; ularni avtomatik yaratish yoki rol berish amalga oshirilmadi.

Navbat: (1) FINAL_STATUS.md dagi yagona tashqi ma'lumot ro'yxatini to'ldirish, mavjud adminlar egasini/rollarni va asl loginni aniqlash; (2) tasdiqlangan kontent/tarif va asl login bilan yangi nusxada brauzer/inson qabulini o'tkazish; (3) Click tashqi adapter/provider, PWA install va production HTTPS/SMTP/servis qabulini tugatish; (4) alohida ishga tushirish ruxsatidan keyin runbook bo'yicha originaldan yangi releasega o'tish. Originalga hozir migratsiya qo'llanmagan.

## f0e79f5 dan keyin: funksional yetkazish

2026-09-30. **Amalga oshirilgan:** mavjud superadmin vakolatida `/admin/delivery` hudud/usul/tarif/muddat/faollik; revision va audit; checkoutda manzilga mos usullar, server hisob-kitobi va eskirgan hisobni qayta tasdiqlash; orders da o'zgarmas delivery_snapshot/delivery_fee/items_total; takror/parallel tasdiq himoyasi. Yangi rol/hisob qo'shilmagan. DELIVERY_GUIDE.md foydalanish tartibini beradi.

**Avtomatik tekshirilgan:** 13/13 yetkazish/Click testi va 4/4 checkoutga bog'liq commerce regressiyasi PASS. Soxta summa, o'zgargan tarif/narx, noto'g'ri/chet manzil, tarif yo'qligi, arxiv, server vakolati/CSRF, stale revision, bepul tarifni ataylab berish, parallel tasdiq, birinchi/takror migratsiya qamrab olindi.

**Brauzerda tekshirilgan:** sun'iy hudud/tarif yaratish → checkout 150000+17000=167000 → buyurtma → tarifni 27000 ga o'zgartirish → eski buyurtmaning 167000 summasini operator tasdiqlashi; soxta total e'tiborga olinmadi. 5 guruh PASS.

**Tashqi ma'lumot kerak:** haqiqiy xizmat hududlari, usullar, tasdiqlangan tarif/muddat va qaytarish qoidalari. Hozir bir hudud/usulga qat'iy tarif; masofa/vazn/tuman bo'yicha hisob yoki kuryer API bu bosqichga kirmaydi. Click provider qabuli hali bloklangan va Click o'chiq. Pastdagi “faqat matn/tarif moduli yo'q” holatlari tarixiy, joriy holat shu bo'limda.

## 2dad858 dan keyingi mahsulot kiritish qabuli

2026-09-30: mahsulot oqimi mavjud rollar bilan yakuniy qayta tekshirildi. Yangi panel/hisob/rol yaratilmagan. Rasm holati va almashtirish yo'li UI da tushuntirildi; mavjud manba/huquq dalili saqlanadi. Biznes sozlamasida hudud/narx/muddat matni va avtomatik tarifdan farqi tushuntirildi.

- Avtomatik: gallery/evidence/replay/revocation va settings chegaralari bo'yicha 2 zarur regressiya PASS; asl 14 jadval fingerprinti, mavjud user yozuvlari, media fayl/dalil saqlanishi va importning arxiv/nol qoldig'i tekshirildi.
- Brauzer: 16 amal guruhi PASS — kategoriya/xususiyatdan SKU/narx/media/import/kirim/katalog/savatgacha; yetkazish matni checkoutda, savdo/qaytarish matnlari ochiq sahifalarda tekshirildi. Test kontenti sintetik, faqat nusxada; haqiqiy mahsulot kontenti qabul qilindi degani emas.
- Yo'riqnomalar: PRODUCT_ADMIN_GUIDE.md, examples/product-import.csv, PWA_ACCEPTANCE.md. Namuna mavjud parser va brauzer importida tekshirildi; CATEGORY_ID test kategoriyasi IDsi bilan almashtiriladi.
- CLICK_READINESS.md da joriy env sozlamalari va kelajak tashqi adapter talablari alohida; lokal PASS provider PASS emas.

Mustaqil ishlar yakunlandi. Tashqi bog'liqliklar: haqiqiy mahsulot tafsilotlari/ruxsatli suratlar, tasdiqlangan biznes shartlari va tarif qoidalari, Click merchant/sandbox va HTTPS ma'lumotlari, PWA OS o'rnatish qabuli. Click tashqi adapterining qolgan ishlari bu ma'lumotlar kelgach bajariladi; integratsiya tugallangan deb belgilanmaydi.

## 39efcf3 dan keyingi qabul yangilanishi

2026-09-30: mavjud panellar qayta yaratilmagan, yangi hisob/rol qo'shilmagan. Eng yangi dalillar REVIEW_REPORT.md boshida va ADMIN_ACTION_AUDIT.md amal matritsasida. Pastdagi avvalgi qabul chegaralari tarixiydir.

- A–F: mavjud funksiyalarning amallar auditi va topilgan sakkiz xato tuzatildi. Zarur regressiya: 24/24 HTTP/DB, Edge 26 amal guruhi PASS. Har bir xato/rol kombinatsiyasi brauzerda bosilgan deb belgilanmaydi.
- B/media: moslik va foydalanish huquqi dalili, tasdiqlagan shaxs/vaqt, barqaror tartib va audit tayyor; sintetik suratlar bilan avtomatik/brauzer qabulidan o'tdi. Asl 38 mahsulot inventari PHOTO_INVENTORY.md; haqiqiy surat bilan to'ldirish bloklangan.
- G/Click: o'chiq callback adapteri lokal tekshirildi, duplicate/parallel to'lov tuzatildi. Merchant/sandbox, HTTPS callback, hosted checkout/invoice, reversal/reconciliation va TTL qarori hali bloklangan (CLICK_READINESS.md).
- H/biznes: mavjud admin matn sozlamalari tekshirildi, noma'lum shartlar BUSINESS_REQUIREMENTS.md da. Avtomatik tarif hisoblash uchun biznes qoidalari kerak; qiymatlar taxmin qilinmaydi.
- I/PWA: haqiqiy Edge da eski v5 keshdan v6 ga o'tish, real offline va shaxsiy sahifalarni keshlamaslik tekshirildi. OS install mavjud CDP metodini qo'llamasligi sabab bloklangan. HTTPS/deploy va tashqi muhit qabuli bajarilmadi.

Keyingi ustuvor ishlar: (1) ruxsatli haqiqiy suratlar va tasdiqlangan biznes matnlarini admin orqali kiritish; (2) merchant/sandbox ma'lumotlari asosida Clickning qolgan tashqi adapteri va qabulini tugatish; (3) install imkoniyati bor brauzer/OS va tasdiqlangan deploy muhitida PWA yakuniy qabuli. Mustaqil bajariladigan ushbu audit ishlari tugallangan; tashqi ma'lumot talab qiladigan qismlar tugallangan deb belgilanmaydi.

Yangilangan: 2026-09-30. Mahsulotlarni mavjud ichki adminlar boshqaradi. Mustaqil sotuvchi kabineti keyingi bosqichda. Asl baza o'zgartirilmaydi; migratsiya va yozuvli tekshiruvlar nusxalarda. Yangi doimiy hisob, rol yoki parallel panel yaratilmagan.

## Yagona vazifalar ro'yxati

Holatlar: rejalashtirilgan / bajarilmoqda / amalga oshirilgan / tekshirilgan / bloklangan.

| Vazifa | Holat | Bog'liqlik | Fayllar | Tekshiruv dalili | Qolgan muammo |
|---|---|---|---|---|---|
| A. Mavjud admin navigatsiyasi, mobil buyurtma, yagona status qoidasi | tekshirilgan | f651648 | server.py, admin_workflow.py, marketplace.css | admin 10/10; Edge operator/warehouse, 5 kenglik | Insonning yakuniy UX qabuli |
| B. Universal katalog, SKU, media va import | tekshirilgan | A | commerce.py, admin_catalog.py, storefront.py | commerce 9/9, release 5/5; Edge yaratish/variant/upload preview | Asl 38 mahsulot uchun haqiqiy tasdiqlangan suratlar yo'q |
| C. Variant ombori va qaytarish | tekshirilgan | B | commerce.py, admin_workflow.py, server.py | HTTP replay/stale/rollback/concurrency; Edge kirim/jo'natish/qaytarish | Karantin qaytishi sotuv qoldig'iga qo'shilmaydi |
| D. Alohida to'lov tasdig'i va davrli hisobot | tekshirilgan | B,C | commerce.py, admin_reports.py, server.py | Edge cash/qisman refund; HTTP davr/duplicate/unpaid/cancelled | Eski paid_at NULL sanalari taxmin qilinmaydi |
| E. O'chiq Click callback adapteri | tekshirilgan | D | click_payments.py, test_click.py, CLICK_READINESS.md | 4/4 lokal protokol guruhi, haqiqiy provider chaqirilmagan | G dagi tashqi qabul tugamaguncha checkoutda yo'q |
| F. Katalog filtrlari, matn sozlamalari, audit eksporti va yakuniy regressiya | tekshirilgan | A-E | admin_settings.py, server.py, storefront.py, test_commerce.py, test_browser.mjs, restart_manual_review.py | jami 46/46 HTTP/DB; SW PASS; Edge 16 sahifa x 5 kenglik = 80 | Brauzer chegaralari quyida |
| G. Click merchant/sandbox va real to'lov qabuli | bloklangan | E, tashqi merchant ma'lumoti | CLICK_READINESS.md | Sozlamalar yo'q, o'chiq | Hosted checkout/invoice, reversal/reconciliation, HTTPS callback, rezerv TTL kelishuvi va sandbox dalili |
| H. Haqiqiy kontent va tijorat qoidalarini tasdiqlash | bloklangan | Mahsulot egasi/biznes ma'lumoti | /admin/products, /admin/settings tayyor | Demo surat tasdiqlanmagan, matnlar bo'sh qolgan | Ruxsatli mahsulot suratlari, oferta/maxfiylik/qaytarish, yetkazish hududi va tarif qoidalari |
| I. Real muhit va PWA qo'lda qabuli | rejalashtirilgan | G,H, alohida ishga tushirish | README.md | SW kesh siyosati avtomatik tekshirildi | SMTP/HTTPS/deploy, PWA install va eski keshdan yangilanish qo'lda tekshirilmagan; bu ishda ommaga chiqarish taqiqlangan |

## Mavjud rollar va sahifa/endpointlar

| Rol | Mavjud panel | Server yozuv vakolati |
|---|---|---|
| superadmin | /admin/users, /admin/audit, /admin/categories, /admin/settings va barcha ichki bo'limlar | users.manage, audit.read va boshqa mavjud vakolatlar; oxirgi faol superadmin himoyalangan |
| product_admin | /admin/categories, /admin/reports | categories.manage; kategoriya/ichki kategoriya/xususiyat tahriri va arxiv |
| operator | /admin/products, /admin/import, /admin?view=operator, /buyurtma/number, /admin/reports | products.manage + orders.manage; mahsulot/media/SKU/import, omborga yuborish, ruxsatli bekor, cash/refund qaydi; ombor statuslari va stok yo'q |
| warehouse | /admin?view=warehouse, /buyurtma/number, /admin/reports | warehouse.manage; /admin/variants/id/stock, /admin/items/id/return, statusning faqat tegishli keyingi bosqichlari |
| customer | katalog, mahsulot, sevimlilar, savat, checkout, profil/o'z buyurtmasi | login, egalik va CSRF; admin yozuvlariga 403 |
| seller | eski tarixni faqat o'qish | /seller/products* yozuvlari 403; yangi kabinet rivojlantirilmaydi |

Hisoblar va auditda qidiruv/sahifalash, auditning joriy sahifasini CSV olish bor. Ombor jurnalida variant, fizik/rezerv o'zgarishi, sabab, mas'ul, vaqt va buyurtma bog'lanishi saqlanadi. Eski /admin/inventory/id ombor vakolatida 410; u birinchi variantga yashirin yozmaydi. Muhim yozuvlarda tranzaksiya ichida vakolat qayta tekshiriladi.

## Mahsulot modeli

Kategoriya daraxti, product/variant scope, text/number/choice, majburiy/ixtiyoriy va meros xususiyatlari. Kiyim uchun material/o'lcham, elektronika uchun sig'im/quvvat, atir uchun hajm, o'yinchoq uchun yosh, uy mahsuloti uchun material, kimyo uchun hajm/tarkib shu sxemada beriladi. Bu misollar avtomatik real kategoriya yoki kontent yaratmaydi.

Brand/unit/source/description; SKU/narx/faollik; tasdiqlangan gallery asosiy rasm/tartib; JPEG/PNG/WebP normalizatsiyasi. Majburiy variant maydonlari bo'lsa boshlang'ich bo'sh variant arxivda turadi. Eski size/color va IDlar saqlanadi. Arxivlash o'chirmaydi, order_items xarid vaqtidagi nom/variant/SKU/atribut/narxni saqlaydi.

Katalog kategoriya avlodlari, brend qidiruvi va kategoriya atributlari bilan filtrlanadi. Variant narxi va faolligi katalog/sevimlilar/savat/checkoutda ishlatiladi. Tasdiqlanmagan barcha original rasmlar neytral belgi bilan ko'rsatiladi; fayllar o'chirilmaydi.

## Hisob mezonlari

Stock = fizik; reserved = rezerv; available = stock-reserved. Kirim/tuzatish/qaytarish amal kaliti va payload orqali takror yozuvdan himoyalangan. Parallel checkout BEGIN IMMEDIATE va qoldiq sharti bilan cheklanadi. Jo'natish fizik qoldiq va rezervni kamaytiradi; bekor qilish faqat rezervni bo'shatadi. Qaytarish miqdori order_item miqdoridan oshmaydi; ombor qaytishi va pul qaytarishi alohida.

Hisobotda Toshkent UTC+5 davri (ikkala sana kiradi): sotilgan dona paid_at bo'yicha tasdiqlangan, bekor qilinmagan order_items; qaytgan dona qaytarish sanasida; jo'natilgan dona harakat sanasida. Qoldiq/rezerv hozirgi holat. Sof mahsulot tushumi = shu davrdagi tasdiqlangan mahsulot summasi - shu davrdagi tasdiqlangan pul qaytarishlari. Oldingi davr savdosining refundi sabab davr sof summasi manfiy bo'lishi mumkin. Pending/cash_on_delivery alohida; cancelled/unpaid tushumga kirmaydi. Payment dublikati birlikni ko'paytirmaydi. Sotilmagan = mahsulotning barcha variantlari bo'yicha tanlangan davrda savdo yo'q. Moliyaviy summa faqat operator/superadminda.

## Qabul dalillari va chegaralar

- P0 8/8, P1 10/10, admin 10/10, release 5/5, commerce 9/9, Click 4/4; SW kesh modeli PASS.
- Haqiqiy headless Edge/CDP: mavjud sinov hisoblari, pointer bosish va DOM formalar; mahsulot/variant, demo upload preview (tasdiqlanmagan), ombor kirimi, katalog/sevimlilar/savat/checkout, operator/ombor, xaridor statusi, cash tasdiq, qisman qaytarish/refund, ikkinchi buyurtmani bekor qilish.
- 320/360/390/768/1280 px: 16 sahifa, 80 o'lchov. Gorizontal tashqi overflow va kesilgan operator tugmasi yo'q. Screenshotlar mahalliy ignored fixture ichida ko'rildi.
- Har bir rol/status/ma'lumot xatosi va replay brauzerda alohida bosilmagan; bularning dalili HTTP/DB testlari. Kategoriya/import/hisob/audit/sozlamalar brauzerda layout darajasida, yozuvlar esa avtomatik HTTP testlarda tekshirilgan.
- Alohida smoke: audit/sozlamalar 10 qo'shimcha layout o'lchovi; loopback ulanishi uzilgan haqiqiy Edge sahifasi umumiy offline fallbackni ko'rsatdi, keshda shaxsiy yo'l yo'q. CDP faqat sahifa offline emulyatsiyasi worker tarmog'ini uzmagani sabab lokal proxy orqali tekshirildi.
- PWA o'rnatish/eski profil cache upgrade va Click sandbox brauzer testi bajarilgan deb belgilanmaydi.

## Keyingi davom ettirish

Avval ushbu jadval va REVIEW_REPORT.md boshidagi yakuniy dalillarni o'qing. Sinov serverini `python -B tools/restart_manual_review.py .audit/manual-20260930-144940-597a` bilan qayta ishga tushiring; mavjud hisoblar saqlanadi. Yangi --staff launcherini qayta ishlatib hisob nusxalarini yaratmang. Asl bazaga migratsiya yoki ommaviy deploy bu ish doirasida bajarilmaydi.
## 2026-10-08 — mahsulotdan hisobotgacha qabul

Joriy dalil: [STAGES_REPORT.md](STAGES_REPORT.md), [FINAL_STATUS.md](FINAL_STATUS.md). Ko‘p tanlov/birlik, kategoriya himoyasi, variant validatsiyasi, qoralama suratini olib tashlash, mobil fayl inputi va admin asset versiyasi yakunlandi. Mavjud rol/ombor oqimi qayta yaratilmadi; 31 regressiya va haqiqiy brauzer formalari bilan tekshirildi. Hisobotda kategoriya/mahsulot va buyurtma mas’uli filtrlari, holat/to‘lov/qaytarish jamlanmasi bor; DB/UI solishtirildi. Migratsiya/tiklash faqat nusxada tekshirildi.

Ochiq: haqiqiy assortiment/surat huquqi (239 ikkinchi rakursi ham), aniq biznes va soliq rekvizitlari, hudud/tarif/muddat/oferta/qaytarish, production servis va sessiya qabul, asl login bilan reliz nusxasi qabuli, SMTP, jismoniy telefon/PWA, HTTPS/Click/fiskal provider. Click 0/0; test ma’lumotlari asl bazaga ko‘chirilmaydi. Tafsilotdagi eski bajarilmagan bandlarni yuqoridagi dalilsiz yopmang.


2026-10-12: [HTTPS media nusxa/startup himoyasi va hero cheklovi](HTTPS_HERO_HARDENING.md). Nusxa/startup tekshiruvi bajarildi; tashqi hero0 slayd sabab OCHIQ, foto foydalanish dalillari kerak. Haqiqiy telefon qabuli OCHIQ; Click0/0.


2026-10-12: [Banner qarori paketi](BANNER_DECISION_REPORT.md): #17–#19 original suratlari va6 static PK/mobil preview. Eski foto tasdiq dalili topilmadi; sayt hero0 slayd va haqiqiy telefon qabuli OCHIQ. Demo siyosati bo‘yicha aniq foydalanuvchi savoli yozildi; suratlar/bazalar o‘zgarmadi, Click0/0.


2026-10-12 yangilanish: foydalanuvchining alohida vaqtinchalik demo ruxsati bilan [ishlayotgan HTTPS karusel](DEMO_CAROUSEL_REPORT.md) **PASS**, runtime `84f7327`.19→18→17→19 PK/mobil autoplay/loop va real tugmalar tekshirildi. Bu eski0-slide holatidan keyingi demo natija; haqiqiy foto/litsenziya va jismoniy telefon qabuli OCHIQ. Asl/manba/HTTPS biznes bazalari va21 surat saqlangan; Click0/0.
