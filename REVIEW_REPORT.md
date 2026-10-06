# Local Git / PWA / mobile review

## 2026-10-06: 59de5a6 dan keyingi davom

Yagona joriy holat: **[FINAL_STATUS.md](FINAL_STATUS.md)**. Bajarildi / tekshirilmadi / ma'lumot kutilmoqda alohida. 15 Python testi, SW modeli, Edge 110 ekran va 8 menyu bosishi; arxiv/qayta nashrda tarix/qoldiq/surat saqlandi. To'lov matnlari soddalashtirildi. [44 sahifa surati](CONTINUATION_SCREENSHOTS.md), [IDli surat inventari](PHOTO_REVIEW_20261006.md). Click o'chiq va ushbu foydalanuvchi uni davom ettirishni aytmaguncha rejada kutadi. Asl baza, mavjud hisoblar va ommaviy sayt saqlangan.


## 2026-10-06: final katalogni qayta qabul qilish

Alohida nusxada mavjud hisoblar bilan Edge brauzerida kategoriya/xususiyat tahriri, operator mahsuloti, katalog, variantli checkout, aniq omborchiga topshirish va yetkazish oqimi o'tdi. 8 baza checkpointi, 6 server rad javobi, 80 ekran tekshiruvi va 32 surat; tegishli 15 regressiya testi qayta o'tdi. SKU/shtrix-kod izohlari soddalashtirildi. Suratlar sun'iy test fixture: haqiqiy mahsulot/rasm qabuli **ma'lumot kutilmoqda**. Jismoniy telefon/PWA, Click provider va production server/sessiya ochiq qoladi. Asl baza, mavjud hisoblar va butsa saqlandi; Click ikkala flag 0.

Aniq havolalar, bosqichlar, ekran suratlari va cheklovlar: **[ACCEPTANCE_RECHECK.md](ACCEPTANCE_RECHECK.md)**.


## 2026-10-06 — alohida yakuniy katalog branchi

**[FINAL_CATALOG_REPORT.md](FINAL_CATALOG_REPORT.md)** ushbu bosqichning dalillari va chegaralarini jamlaydi. Kod `607e702` + `e324df3`; asl/ommaviy ildiz o‘zgartirilmagan, nusxa URL http://127.0.0.1:61460. 47 tegishli avtomatik test, qo‘shimcha migratsiya/restore va Edge to‘liq oqimi bajarildi. 320/360/390/768/1280 px ko‘rik; mahsulot/savat/kategoriya/operator/ombor/superadmin screenshotlari bor. Hozirgi brauzer dalili eski PWA install yoki Click provider qabulini tasdiqlamaydi.

## 2026-10-02: kategoriya va mahsulot interfeysi

Joriy foydalanish besh bosqichga moslashtirildi; kategoriya admini maydonlarni, operator mahsulot qiymatlarini kiritadi. Texnik kalit avtomatik, oddiy katalog izohi ixtiyoriy, audit saqlanadi. Eski qiymat/rol/hisoblar saqlangan. Amalga oshirilgan, avtomatik va Edge dalillari hamda qolgan chegaralar: **CATALOG_UX_REPORT.md**. 3+3 yangi/yangilangan, 9 rol va 24 panel testi; brauzerda kategoriya orqali mahsulotdan qadoqlashgacha oqim. Production server/sessiya va tashqi qabul bandlari ochiq qoladi. Quyidagi sanali dalillar tarixiy; yangi qayta-run hisoblanmaydi.


## 2026-10-02 — xususiyat qo'shish 409 xatosi

PROJECT_STATUS.md boshida to'liq dalil. Baseline real Edge click: to'g'ri brend payload saqlandi; katta harfli kalit umumiy 409ni qayta hosil qildi. Oldingi foydalanuvchi payloadi saqlanmagan; uning aynan shu xatoni kiritgani taxmin qilinmaydi. Baza cheklovi UNIQUE(category_id,key,scope), kategoriya ID 4 mavjud va boshlang'ich atributlar bo'sh edi.

Yangi inline maydon xabarlari va qiymatlarni saqlash: 3 avtomatik guruh + 2 tegishli regressiya PASS. Edge `tools/test_browser.mjs <fixture> --attributes` buyrug'i orqali haqiqiy submit/refresh: `.audit/action-browser-20261002-152109/browser-1790936586118/result.json`, PASS. brend, olcham/rang, duplicate, operator formasi va Nike qiymati saqlanishi tekshirildi. Asosiy test nusxa serveri 59305 restart qilindi, barcha 26 jadval yozuvi teng; asl 14 jadval fingerprinti teng. Production/sessiya ochiq bandlari saqlanadi.

## 2026-10-02 — yangi rol va buyurtma oqimi

Amalga oshirilgan va dalillar **ROLE_WORKFLOW_REPORT.md** da: mavjud product_admin kategoriyalar, operator mahsulot/buyurtma, omborchi yig'ishdan yetkazishgacha; yangi hisob/rol yo'q. Yagona status nomlari, tranzaksiyali topshiriq/claim va qadoqlash ro'yxati. Yangi 9 test, moslashtirilgan 24 va 13 regressiya PASS; Edge to'liq oqim/audit/eski sessiya revocation, 85 o'lchov PASS. Nusxadagi butsa va barcha avvalgi mahsulot/user/variantlar teng; asl 14 jadval o'zgarmagan. Joriy URL 59305; tafsilot FINAL_STATUS.md da. Eski sanali rol ko'rsatmalari joriy taqsimot emas. Production/sessiya ochiq bandlari saqlangan.

## Eng yangi: ec2d7b1 dan keyingi yakuniy qabul

2026-09-30. Boshlang'ich Git toza edi. Amaldagi yakuniy holat/vazifalar/tashqi bloklar/serverlar va ertangi qadamlar **FINAL_STATUS.md** da; eski bo'limlar tarixiy.

**Tuzatildi:** parol tiklash localhostga bog'langan edi; endi reset va email verification havolalari configured origin orqali, Host headerdan mustaqil. Ixtiyoriy TLS SMTP transport qo'shildi; default disabled. `tools/test_mailer.py` 6/6 PASS (5 mocked transport/origin + mavjud nusxa foydalanuvchisida HTTP reset havolasi); `.audit/actions-f76e8a01bc75`. Real SMTPga ulanilmadi, user yozuvlari o'zgarmadi. Commit 4282d21.

**Brauzer PASS:** `.audit/action-browser-20260930-175730/browser-1790773341062/result.json`; yetkazish hudud/usuli → mahsulot/variant → kirim → katalog/favorites/detail → savat/checkout → operator/ombor jo'natish/yetkazish → cash → return/refund → ikkinchi buyurtmani cancel. 17 sahifa × 320/360/390/768/1280 = 85 o'lchov, overflow yo'q; 390 savat screenshotida ixcham neytral belgi va miqdor/narx ko'rildi. Birinchi harness run oxirgi rol loginida 10/min limitga urildi; harness 11-loginni kutadigan qilindi, server limitlari o'zgartirilmadi. Keyingi to'liq run PASS.

**Tiklash PASS:** `.audit/migration-20260930-180506-8a79/result.json`, committed f6766c8. Originaldan yangi backup; arxivdagi kod bilan ikki migratsiya; 14 eski jadval barcha ustun/yozuvlari, ID/narx/tarix/account/hash/salt teng. DB ataylab buzilgan nusxada tiklandi, remigratsiya teng. 25 media arxivdan va maxfiy env alohida nusxada tiklandi; to'ldirilgan sintetik settings yana alohida kopiyada backup/restore qilindi. Original DB/media/env o'zgarmadi; review mahsulot/tarif/hisoblar import qilinmadi. Birinchi media run Windows backslash ZIP nomida to'xtadi; POSIX entry nomiga tuzatish f6766c8, qayta run PASS.

**Original nusxa brauzeri PASS:** shu fixture ichida `browser-1790773543600/result.json`, 40 o'lchov. Mavjud operator/omborchi bilan login, katalog/buyurtmalar/ombor/hisobotlar read-only tekshirildi. Faqat restored-login.db vaqtinchalik nusxa parollari ishlatildi; original parol bilan login va yo'q superadmin/product_admin qabuli ochiq. Hech qanday yangi hisob/rol yaratilmagan.

**Qayta bajarilmagan:** o'zgarmagan admin/Click/PWA avtomatik to'plamlari avvalgi commit dalili bilan saqlandi. Rasmiy Click SDK protokoli qayta ko'rildi; merchant/provider sinovi bajarilmadi. Offline/worker upgrade oldingi Edge dalili; OS install hali tekshirilmagan. PWA_ACCEPTANCE.md ga telefon yo'riqnomasi qo'shildi.

**Hosting/SMTP:** DEPLOYMENT_READINESS.md va .env.example yangilandi. TLS adapterining lokal PASS natijasi real delivery/HTTPS/production server yoki ko'p worker sessiya tayyorligini anglatmaydi. Tashqi va operatsion talablar FINAL_STATUS.md da birlashtirildi. Aslga migratsiya/push/deploy/real pul yuborish yo'q.

## Eng yangi: 5c9e84c dan keyingi migratsiya va tiklash qabuli

Joriy yagona holat **FINAL_STATUS.md** da. Bu bo'lim faqat yangi bajarish dalili; oldingi funksional testlar qayta bajarilgan deb hisoblanmaydi.

**Amalga oshirilgan:** `tools/rehearse_migration.py` faqat originalni o'qib yangi `.audit` nusxalariga yozadi; committed code ZIP, original media inventari, SQLite backup/migrate/startup/restore, eski ustun-yozuv/sxema/indeks solishtirish va HTTP staff qabulini bajaradi. MIGRATION_RUNBOOK.md va barcha adminlar uchun ADMIN_QUICK_GUIDE.md tayyorlandi; eski hisobotlar FINAL_STATUS.md ga yo'naltirildi.

**Avtomatik PASS:** `python -B tools/rehearse_migration.py --temporary-copy-login`, `.audit/migration-20260930-172810-eb42/result.json` (baseline 5c9e84c):

- Originalning 14 jadvali barcha eski ustun/yozuvlari bilan saqlandi; ID, buyurtma jami, tarix va user hash/salt o'zgarmadi. Ikkinchi migratsiyada qo'shimcha/dublikat yozuv yo'q; sxema/indekslar bir xil.
- `before.db` backup integrity=ok; release.zip dan kod ochilib ishladi, 25 noyob original media fayli hash bo'yicha saqlandi. Review/sun'iy tarif/hisob/mahsulotlar ko'chirilmadi. Originaldagi avvalgi demo kontent tozalanmagan — saqlash talabi bo'yicha u ham o'z holida.
- Restore nusxasida narx buzildi, backup bilan tiklash original sxema/indekslar/yozuvlarni aynan qaytardi. Qayta migratsiya ikki marta dastlabki migratsiya natijasiga teng bo'ldi.
- Har ikki siklda mavjud operator/omborchi login 303; katalog/buyurtmalar/ombor/hisobot/order detail 200 — 2 rol × 5 sahifa × 2 sikl = 20 autentifikatsiyalangan HTTP GET. Bular biznes yozuvi yaratmaydigan HTTP tekshiruvlar, brauzer sinovi emas.
- Click callback ikki siklda 404, seed/mail/payment tashqi amallari o'chiq. Jarayonning DB env yo'li aniq nusxaga tengligi tekshirildi.

**Login chegarasi:** original `.env` paroli mavjud staff hashiga mos kelmadi; review LOGIN hisoblari originalda yo'q. Foydalanuvchi vaqtinchalik sinov paroliga ruxsat berdi. Shuning uchun faqat `forward-login.db` va `restored-login.db` nusxalarida mavjud operator/omborchining hash/salti almashtirildi; boshqa user maydonlari va barcha boshqa jadvallar o'zgarishsiz tekshirildi. `haomarket.db` (migrated), `restored.db` va originalda parollar saqlandi. Yangi hisob/rol yaratilmagan. **Asl parol bilan login va originalda yo'q superadmin/product_admin qabuli tekshirilmagan.**

Sinov URL: **http://127.0.0.1:52415/kirish?next=/admin**, PID 20660 (tekshiruv vaqti), `.audit/migration-20260930-172810-eb42/restored-login.db`. Vaqtinchalik loginlar shu papkadagi `restored-LOGIN.txt` da, Gitdan tashqarida. Ularni originalga yoki production releasega ko'chirmang. Bu nusxada haqiqiy delivery sozlamalari yo'q, checkoutning yopiq turishi kutilgan.

**Bajarilmagan:** originalga migratsiya, production trafikni almashtirish/rollback, original parol bilan login, ushbu original nusxada browser/yozuvli biznes qabul, PWA OS install, Click provider qabuli, real SMTP/HTTPS. Mahsulot/suratlar, savdo/qaytarish/maxfiylik, haqiqiy hudud/tariflar va boshqa ochiq bandlar FINAL_STATUS.md dagi yagona tashqi ro'yxatda saqlangan.

## Eng yangi: f0e79f5 dan keyingi yetkazish tizimi (2026-09-30)

### Amalga oshirilgan

- `delivery.py`, `server.py`: `/admin/delivery` orqali hududlar va ularga tegishli usullar, tarif (butun so'm), taxminiy muddat, arxiv. Mavjud `users.manage` vakolati serverda/tranzaksiyada tekshiriladi; audit va revision bor. Yangi hisob/rol yo'q.
- Saqlangan manzilning hududi serverdan olinadi; mijoz yuborgan hudud bilan almashtirilmaydi. Yangi manzilga aniq hudud tanlanadi. Faol hudud/usul va sozlangan tarif/muddat bo'lmasa checkout tushunarli xabar bilan yopiladi. Bo'sh tarif 0 deb qabul qilinmaydi.
- Checkout server hisobini ko'rsatadi: mahsulotlar + yetkazish = jami. 30 daqiqali sessiyadagi hisob tasdig'i, transaction ichida narx/qoldiq/manzil/tarifni qayta tekshirish va bitta quote uchun unique DB kaliti bor. Mijoz total/fee maydonlari ishlatilmaydi.
- Buyurtmada usul/hudud/tarif/muddat/manzil snapshoti, mahsulotlar summasi va yetkazish haqi saqlanadi; tarif o'zgarishi tarixni o'zgartirmaydi. Operator/xaridor tafsilotda ajratilgan summalarni ko'radi. Eski buyurtmalar NULL metadata bilan saqlanadi; tarixiy bepul tarif uydirilmaydi.
- Payment amount jami bilan yaratiladi; mavjud Click imzo/summa tekshiruvi yakuniy jami bilan ishlaydi. Clickni yoqish yoki real pul o'tkazish bajarilmadi.

### Avtomatik tekshirilgan

`python -B tools/test_delivery.py`: **13/13 PASS**, `.audit/actions-376397304249`. 9 yetkazish + 4 mavjud Click guruhi. Qamrov: admin vakolati/CSRF, audit, negative/kasr/bo'sh/0 tarif, stale tahrir, noto'g'ri hudud/chet manzil, saqlangan hududni soxtalashtirish, tarif/narx/quote muddati o'zgarishi, soxta total, buyurtma/payment jami, eski snapshot, parallel/replay bitta rezerv, birinchi/takror migratsiyada eski yozuvlar saqlanishi; Clickga faqat mahsulot summasini yuborish rad, yetkazishli jami qabul, settingsiz callback 404.

Checkoutga bog'liq commerce 02/05/06/07 testlari mavjud hisoblar bilan `test_panel_audit.PanelAudit` orqali **4/4 PASS**, `.audit/actions-d2527025cf31`: variant narxi va snapshot/arxiv, rezerv/kirim, qaytarish/replay, savdo/refund/hisobot. Eski test helperlari ataylab test bazasida nol tarif sozlab yangi checkout tasdig'ini oladi; bu biznes uchun bepul tarif yaratmaydi. Boshqa to'plamlar to'liq qayta bajarilmadi.

### Brauzerda tekshirilgan

Haqiqiy headless Edge/CDP: `tools/test_browser.mjs .audit/action-browser-20260930-171029 --delivery`; `browser-1790770552269/result.json`: **5 guruh PASS**. Superadmin sun'iy hudud/usul yaratdi; UITEST Plus 150000 + sinov yetkazish 17000 = 167000; brauzer yuborgan total/fee=1 e'tiborga olinmadi; tarif 27000 ga o'zgardi; eski buyurtmada 167000 va eski muddat saqlandi, operator tasdiqladi. Noto'g'ri hudud/eskirgan checkout/parallel so'rovlar brauzerda alohida bosildi deb belgilanmaydi — ularning dalili yuqoridagi HTTP/DB testlari. Dastlabki harness urinishlaridagi mahsulot tanlash va operator forma yo'li xatolari tuzatildi; ular PASS dalili emas.

### Ma'lumot va server holati

Asl bazaning 14 jadvali avvalgi fingerprintga teng. Migratsiya faqat nusxalarda; asosiy sinov va action nusxadagi mavjud users yozuvlari teng, integrity_check=ok. Asosiy sinov bazasida tariflar 0 ta — uydirilgan sozlama yo'q.

Sun'iy tarifli server **http://127.0.0.1:49654**, `.audit/action-browser-20260930-171029/haomarket.db`, tekshiruvdagi PID 4228. Asosiy server **http://127.0.0.1:50631**, `.audit/manual-20260930-144940-597a/haomarket.db`, PID 11120. Launcher ikkala jarayon DB yo'lini process environment orqali tasdiqladi, HTTP 200, hisoblar saqlangan, Click o'chiq. PIDlar tekshiruv vaqtiga tegishli.

Qolgan tashqi ish: haqiqiy hudud/usul/tarif/muddat va yetkazish haqini qaytarish siyosatini biznes tasdiqlashi; Click merchant/sandbox/HTTPS va provider qabuli. PWA install va haqiqiy surat qabuli oldingi holatda. Foydalanish: DELIVERY_GUIDE.md. Pastdagi “yetkazish faqat matn” dalillari tarixiydir.

## Eng yangi holat: 2dad858 dan keyingi mahsulot qabuli (2026-09-30)

Pastdagi bo'limlar avvalgi dalillardir. Ushbu davomda yangi hisob/rol yoki parallel panel yaratilmagan.

| Band | Amalga oshirilgan / tekshiruv / qolgan |
|---|---|
| Mahsulot kiritish | Mavjud superadmin → product_admin → warehouse → xaridor oqimi Edge da PASS: kategoriya, majburiy meros xususiyatlari, SKU/narx, media, kirim, katalog/detail/savat. Haqiqiy biznes kontenti yetishmagani uchun sintetik mahsulot ishlatildi. |
| Rasm boshqaruvi | UI da asosiy/tasdiqlangan/kutilayotgan holat va almashtirish yo'li tushuntirildi. Yuklash, tartib, yangi asosiy rasm, eski tasdiqni olish brauzerda; source/evidence va ikkala fayl saqlanishi SQL/fayl tekshiruvida PASS. Demo avtomatik tasdiqlanmaydi. |
| Yo'riqnoma/import | PRODUCT_ADMIN_GUIDE.md va examples/product-import.csv tayyor. Placeholder CATEGORY_ID test kategoriyasiga almashtirilib aynan shu namuna brauzer preview/confirmda PASS. Import mahsuloti arxivda, variant nol qoldiqda; variantning active=1 standarti mahsulot arxivini bekor qilmaydi. |
| Biznes sozlamalari | Hudud/narx/muddatni mavjud yetkazish matniga kiritish ko'rsatildi, checkoutda sintetik belgi bilan PASS; oferta/maxfiylik/qaytarish ochiq sahifalarda PASS. Avtomatik tarif hisoblash tayyor emas; biznes qiymatlari uydirilmagan. |
| Click | CLICK_READINESS.md aniq sozlamalar jadvali bilan yangilandi. Payment kodi o'zgarmadi; oldingi lokal test dalili saqlandi. Haqiqiy provider qabuli bajarilmagan. |
| PWA | PWA_ACCEPTANCE.md da mos brauzer uchun qisqa qo'lda install/reopen/offline/upgrade qabuli tayyor. Ushbu davomda OS o'rnatish bajarilmadi. Oldingi offline/upgrade PASS install dalili emas. |

Yangi avtomatik dalil: `tools` papkasidan `python -B -m unittest test_panel_audit.PanelAudit.test_audit_02_gallery_evidence_order_replay_and_revocation test_panel_audit.PanelAudit.test_audit_05_settings_long_text_and_csv_formula` — **2/2 PASS**, `.audit/actions-6649fac6986d`. Keraksiz to'liq regressiya takrorlanmadi.

Yangi brauzer dalili: `tools/test_browser.mjs .audit/action-browser-20260930-165521 --product`, haqiqiy headless Edge/CDP, **16 amal guruhi PASS**, `browser-1790769475004/result.json`. Birinchi urinish kategoriya DOMini topishda to'xtagan; o'sha natija PASS emas. Yakuniy alohida urinish butun oqimdan o'tdi. Sintetik mahsulot ID 222, variant 88; bazasi `.audit/action-browser-20260930-165521/haomarket.db`. Baza va credentiallar Gitga qo'shilmagan.

Asl bazaning 14 jadvali fingerprinti o'zgarmagan, sinov nusxasidagi users yozuvlari manba bilan teng, integrity_check=ok. Asl suratlar saqlangan. Asosiy sinov serveri oxirgi kod bilan qayta ishga tushirildi: **http://127.0.0.1:50631/kirish?next=/admin**, tekshiruv vaqtida PID 16156. Jarayonning HAO_DB_PATH qiymati aynan `.audit/manual-20260930-144940-597a/haomarket.db`, HTTP 200, mavjud hisoblar saqlangan, Click o'chiq.

Faqat tashqi/qabul bandlari qoldi: haqiqiy mahsulot ma'lumotlari va ruxsatli suratlar; biznes egasi tasdiqlagan yetkazish/savdo/qaytarish/maxfiylik shartlari; Click merchant/sandbox/HTTPS va keyingi provider qabuli; PWA OS o'rnatish va insonning yakuniy foydalanish qabuli. Yo'riqnomadagi sinov narxlari biznes qiymati emas.

## Eng yangi holat: 39efcf3 dan keyingi admin auditi (2026-09-30)

Pastdagi F va boshqa bo'limlar tarixiy dalillardir. Joriy to'liq amal/vakolat matritsasi, sakkizta tuzatish va test chegaralari [ADMIN_ACTION_AUDIT.md](ADMIN_ACTION_AUDIT.md) da.

| Band | Holat va dalil |
|---|---|
| 1. Admin amallari | Avtomatik 24/24 PASS (11 audit, 9 commerce, 4 Click); haqiqiy Edge da 20+6 amal guruhi PASS. Yangi hisob yaratish bajarilmadi, yangi rol/hisob qo'shilmadi. Barcha mumkin bo'lgan pagination/status kombinatsiyasi brauzerda alohida bosilmadi; matritsada chegaralar berilgan. |
| 2. Mahsulot/kategoriya/SKU/media/import/arxiv | Amalga oshirilgan, avtomatik va brauzerda tekshirilgan. Kategoriya nomi, faol SKU atributlarini buzish, gallery replay, Unicode import xatolari tuzatildi; katalog/detail/savat mosligi tekshirildi. |
| 3. Vakolat/status/ombor/to'lov/hisobot | Server rol matritsasi, status/replay, parallel kirim va Click complete, SQL bilan dona/qoldiq/rezerv/qaytish/tushum solishtirish PASS. Brauzerda kirim/tuzatish va mavjud hisob blok/rol/tiklash PASS; fulfilment/refund uchun 39efcf3 dagi brauzer dalili saqlanadi. |
| 4. Suratlar | PHOTO_INVENTORY.md: 38 ID/nom/yo'l/holat; 18 umumiy demo, 19 alohida demo/namuna, 1 mosligi/huquqi noma'lum, 0 yo'q/buzilgan, haqiqiy tasdiqlangan 0. Upload/dalil/actor/vaqt/tartib avtomatik va brauzerda sintetik suratlar bilan PASS. Haqiqiy suratlar tashqi ma'lumotga bloklangan. |
| 5. PWA | Haqiqiy brauzerda v5 dan v6 ga upgrade, ulanish uzilishi, shaxsiy cache 0 PASS. Manifest olindi. OS o'rnatish bloklangan: Edge CDP PWA.install metodini qo'llamaydi; install bajarilgan deb belgilanmaydi. |
| 6. Click | O'chiq; rasmiy SDK protokoli bo'yicha 4 mavjud + 2 yangi audit guruhi lokal PASS. Eski paid/keyingi pending orqali ikkinchi prepare xatosi tuzatildi. Merchant/sandbox va tashqi checkout/refund/reconciliation bloklangan; CLICK_READINESS.md. Real pul yuborilmadi. |
| 7. Yetkazish/savdo | Mavjud /admin/settings avtomatik va brauzerda PASS; tasdiqlangan matnni legacy filtr o'chirishi tuzatildi. Noma'lum qiymatlar BUSINESS_REQUIREMENTS.md da; uydirilmagan. Bu avtomatik yetkazish tarifi moduli emas. |

Dalillar: `.audit/actions-b1d3190d1e9a`; `.audit/action-browser-20260930-162035/browser-1790767662979/result.json` (20), `browser-1790767955308/result.json` (6), `browser-1790767302610/result.json` (PWA). Dalillar ignored; credential/HTML/bazalar Gitga kiritilmaydi. Test vositalari repoda.

Asl bazaning 14 jadvali oldingi fingerprint bilan teng. Migratsiya faqat nusxalarda; takror migratsiya yozuvlarni saqladi, integrity_check=ok. Mavjud hisob/rollar testdan keyin tiklangan, yangi hisob yaratilmagan; asl rasmlar saqlangan.

Oxirgi kod bilan qayta ishga tushirilgan server: **http://127.0.0.1:50631**; kirish **http://127.0.0.1:50631/kirish?next=/admin**. PID 14192 ning HAO_DB_PATH qiymati aynan `.audit/manual-20260930-144940-597a/haomarket.db` ekanligi process environment orqali tekshirildi; katalog HTTP 200, hisoblar o'zgarmagan, Click o'chiq. Qo'shimcha action nusxa http://127.0.0.1:63953 (PID 7732), `.audit/action-browser-20260930-162035/haomarket.db` ham tekshirildi. PID tekshiruv vaqtiga tegishli.

Keyingi qo'lda qabul: mavjud ADMIN_LOGIN.txt hisobida haqiqiy mahsulot surati/huquq dalilini kiritish; imkoniyati bor brauzerda PWA ni OS darajasida o'rnatish; tasdiqlangan biznes matnlarini sozlash. Merchant qabuligacha Click o'chiq qoladi. Pastdagi eski yangi hisob yaratish tavsiyasi bu davom ettirishda qo'llanmaydi.

## Yakuniy F bosqichi: 2026-09-30

**Amaldagi holat shu bo'lim va IMPLEMENTATION_PLAN.md jadvalida. Pastdagi A-E va oldingi sanali yozuvlar o'sha vaqtdagi tarixiy dalillar; masalan, eski "admin brauzerda tekshirilmagan" yoki "SKU hali yo'q" jumlalari joriy holat emas.**

### Amalga oshirilgan

Mavjud panellar saqlandi; yangi doimiy hisob/rol yaratilmagan. Admin navigatsiyasi va mobil kartalar, yagona status qoidasi, universal kategoriya/atribut/SKU/narx/arxiv, gallery/upload/preview/tasdiq, import preview/atomiklik, variant ombori va qaytarish, cash tasdiq/refund, davrli hisobotlar amalga oshirildi. Katalog kategoriyasi avlodlari va atribut filtrlari, brand qidiruvi, sahifalash, ixcham savat, real availability va faqat mavjud baholar ko'rsatiladi. Majburiy variant maydonlari bo'lsa yangi mahsulotning boshlang'ich varianti to'ldirilguncha arxivda turadi.

Hisoblar/auditda qidiruv va sahifalash; audit CSV eksporti faqat superadmin, no-store, joriy 20 yozuvgacha va formula boshlanishi himoyasi bilan. Ombor jurnalida filtr/sahifalash va o'qiladigan vaqt. /admin/settings mavjud superadmin uchun versiyali, auditli tasdiqlangan matnlar; blank siyosat e'lon qilinmaydi. Bu avtomatik yetkazish tarifi emas. Click standartda o'chiq; callback va Click yoqilgandagina ishlaydigan 30 soniyali rezerv expiry sweeper tayyor.

### Avtomatik dalil

| To'plam | Natija | Asosiy qamrov |
|---|---|---|
| tools/test_p0.py | 8/8 | cart/form/checkout/address/static privacy |
| tools/test_p1.py | 10/10 | parallel rezerv, rollback, variant, sessiya, status |
| tools/test_admin.py | 10/10 | rollar, CSRF, audit rollback, oxirgi superadmin, takror migratsiya va eski yozuvlar |
| tools/test_release.py | 5/5 | xaridor oqimi, neytral media, filtr/PWA HTTP |
| tools/test_commerce.py | 9/9 | kategoriya/variant/rasm/import, stock replay, return/refund/report, settings/CSV, majburiy variant |
| tools/test_click.py | 4/4 | imzo/summa/order, prepare/complete replay, cancel/expiry va callback bo'lmasa sweep |
| tools/test_sw.mjs | PASS | xususiy GET/POST/HTML/query keshdan tashqarida, offline ommaviy resurs, cache upgrade modeli |

Jami **46/46 HTTP/DB test**, SW modeli alohida. Barcha yozuvli regressiyalar .audit nusxalarida; ular original hisoblar uchun parol/reset/email yubormaydi.

### Haqiqiy brauzer dalili

`tools/test_browser.mjs`, headless Microsoft Edge, CDP pointer bosishlari va DOM formalar. Mavjud ignored LOGIN/ADMIN_LOGIN hisoblari qayta ishlatildi. Asosiy natija: `.audit/manual-20260930-144940-597a/browser-1790765947914/result.json` va PNGlar. 16 sahifa x 320/360/390/768/1280 px = **80 o'lchov PASS**. Operator/ombor amallari viewportdan gorizontal chiqmagan. Katalog, mahsulot tahriri, operator va savat screenshotlari ko'rildi; ko'rik asosida mobil kategoriyalar va tahrir formasiga tez yetish yaxshilandi.

Bajarilgan brauzer zanjiri: product_admin mahsulot yaratdi -> SKU/variant narxi -> mavjud demo faylni upload preview (HAQIQIY sifatida TASDIQLANMAGAN) -> warehouse kirim -> katalog -> sevimlilar -> variant/savat 2 dona -> saqlangan manzil checkout -> operator confirmed/warehouse -> warehouse packing/shipped/delivered -> alohida cash tasdiq -> hisobot -> qisman tovar qaytishi va alohida cash refund -> xaridor delivered tarixi -> ikkinchi buyurtmani bekor qilish. Bularning barchasi test nusxasidagi sun'iy mahsulot/buyurtma, haqiqiy pul emas.

Yakuniy smoke `.audit/manual-20260930-144940-597a/browser-1790766394252/result.json`: audit/sozlamalar uchun yana **10 layout tekshiruvi**, haqiqiy Edge umumiy offline fallback, shaxsiy kesh yo'li **0**. Avval CDP page-only offline emulyatsiyasi service workerning alohida tarmog'ini uzmadi; bu muvaffaqiyatsiz tajriba PASS deb belgilanmagan. Keyin localhost proxy ulanishi to'liq uzildi: /profil HTML o'rniga shaxsiy ma'lumotsiz offline sahifa keldi. Asosiy test serveri to'xtatilmadi.

Chegara: kategoriya/import/hisob/sozlama/audit brauzerda layout; ularning har bir xato/vakolat/replay holati brauzerda alohida bosilmagan. Bu salbiy tekshiruvlar HTTP/DB daliliga ega. PWA desktop install, eski profil/cache versiyasidan haqiqiy yangilanish, tashqi Click sandbox tekshirilmagan.

### Ma'lumot va server

Asl bazadagi 14 jadval oldingi original-fingerprint.json bilan teng. Nusxada integrity_check=ok, stock<reserved yoki reserved<0 yozuvlar 0, umumiy inventory va variantlar yig'indisi farqi 0. Migratsiya ikki marta bajarilganda barcha eski ustun qiymatlari/IDlar saqlanishi admin testi bilan tasdiqlangan. Asl suratlar saqlangan; runtime uploadlar Gitdan tashqarida.

Server: http://127.0.0.1:50631; admin kirish http://127.0.0.1:50631/kirish?next=/admin. Jarayonning HAO_DB_PATH qiymati Windows process environment orqali aynan `.audit/manual-20260930-144940-597a/haomarket.db` ekanligi tekshirildi. Restart oldidan shu nusxaning backupi olindi; id/role/password_hash/salt o'zgarmagan. Login fayllari chat/Git/hisobotga ko'chirilmadi.

Asl 38 mahsulotning oldingi rasm inventari pastda saqlangan: 18 umumiy demo, 19 alohida demo/namuna, 1 mosligi tasdiqlanmagan paypoq foto, lokal buzilgan fayl 0. **Tasdiqlangan haqiqiy mahsulot surati 0**. Hozir tasdiqlangan gallery bo'lmagani uchun ularning barchasi neytral ko'rsatiladi; umumiy demo haqiqiy deb ko'rsatilmaydi.

### Qolgan tashqi yoki qo'lda qabul ishlari

1. Haqiqiy, ruxsatli mahsulot suratlari va kategoriya kontentini egasi bilan tasdiqlash; admin galereyada shundan keyingina moslik belgisini yoqish.
2. Click merchant/sandbox, HTTPS callback, hosted checkout/invoice va reversal/reconciliation: CLICK_READINESS.md. Kelajak checkout rezerv deadline qo'yishi va TTL siyosati kelishilishi kerak. Kalit yo'qligi oddiy cash oqimini to'smaydi; hozir Click UI/real to'lov o'chiq.
3. Oferta/maxfiylik/qaytarish/yetkazish qoidalari va tarifni biznes bilan tasdiqlash; avtomatik tarif/SMTP/production deploy ulanmagan. PWA install/cache upgrade va insonning yakuniy mobil UX qabuli alohida.

Lokal commitlar: A `737b738` + header tuzatishi `1321fb3`; B `b09e56a`; C `1adc3d5`; D `19cf18f`; E `7c28994`; F ushbu yakuniy commit. Remote/push, ommaviy deploy va haqiqiy pul o'tkazish bajarilmadi.


## E. Click protokol adapteri (real integratsiya emas)

Rasmiy Click repositorysi asosida imzo, summa, order/prepare bog'lanishi, takror callback, provider bekor qilishi va rezerv muddati lokal nusxada sinovdan o'tdi: `tools/test_click.py` 3/3. UI Clickni taklif qilmaydi, callback standart holatda 404. Tashqi merchant/sandbox, hosted checkout, reversal/reconciliation va expiry scheduler hali ulanmagan; aniq chegaralar `CLICK_READINESS.md` da.


## Davom ettirish D: pul va davrli hisobot

Mavjud operator/superadmin buyurtma sahifasida yetkazilgan cash buyurtma uchun alohida pul qabulini qayd etish va qaytarilgan cash pulni dalil/sabab bilan qayd etish qo'shildi. Bu bank/real pul o'tkazmasi emas, hisob yozuvi. To'lov voqealari, paid_at va idempotent receipt saqlanadi; warehouse/product_admin bunday amalni bajara olmaydi. Yetkazish avtomatik paid qilmaydi.

/admin/reports mavjud rollarga ochiladi; moliyaviy summalar faqat orders.manage vakolatiga ko'rinadi. Davr Toshkent UTC+5, ikkala sana kiradi. Sotuv birliklari paid_at bo'yicha, bekor qilinmagan va paid/refunded tarixli order_items dan EXISTS orqali (payment dublikati birlikni ko'paytirmaydi); pul qaytarish o'z sanasida ayriladi. Kutilayotgan pending/cash_on_delivery alohida. Qaytarilgan dona qaytarish sanasida; stock/reserved/available joriy holat. Sotilmagan — davrda barcha variantlari bo'yicha savdosi bo'lmagan mahsulot. Legacy paid_at NULL yozuvlar soni ogohlantiriladi, sanasi taxmin qilinmaydi.

Commerce **7/7 PASS**: kategoriya → admin mahsulot/variant/rasm → ombor kirimi → katalog/sevimlilar → checkout → operator statuslari → xaridor paid holati → qisman ombor va cash refund → hisobot; bekor/to'lanmagan buyurtma, dublikat payment, davrdan tashqari sotilmagan, moliyaviy vakolat va noto'g'ri davr ham tekshirildi. Brauzer testi emas.

## Davom ettirish C: variant ombori va qaytarish

Mavjud ombor oynasidagi umumiy mahsulot-qoldiq formasi variant/SKU kirim va tuzatishga almashtirildi. Eski /admin/inventory/id vakolatsizga 403, omborchiga 410 qaytaradi; birinchi variantni yashirin o'zgartirmaydi. Stock/reserved/available alohida, majburiy sabab va mas'ul/vaqt/buyurtma bog'lanishi saqlanadi. Yangi jurnal stock_delta va reserved_delta ni ajratadi; eski yozuvlar tarix sifatida o'z holida qoladi.

Kirim/tuzatish key+payload asosida idempotent; qoldiqning eskirgan nusxasiga asoslangan so'rov, rezervdan past qoldiq, boshqa payloadli eski key rad etiladi. Jo'natilgan/yetkazilgan order_item bo'yicha qisman qaytarish, qayta sotishga kirim yoki karantin, ortiqcha/takror qaytarish himoyasi qo'shildi. Qaytarish xaridor buyurtmasida aks etadi, oldingi order_items o'zgarmaydi. Naqd/Click refund avtomatik amalga oshirilmaydi.

Commerce 6/6 va admin 10/10 HTTP/DB o'tdi. Mavjud parallel checkout va tranzaksion zanjir saqlangan; yakuniy regressiyalar F bosqichida qaytariladi. Yangi doimiy hisob/rol yaratilmagan.

## Davom ettirish B: universal katalog

Mavjud /admin/products kengaytirildi: kategoriya daraxti va meros olinadigan text/number/choice xususiyatlari (product/variant scope), brand/unit/source/description, SKU/narx/faollik, qidiruv/filtr/sahifalash. /admin/categories faqat mavjud superadmin vakolatida. Kiyim, elektronika, atir, o'yinchoq, uy mahsuloti va maishiy kimyo o'z kategoriya maydonlari bilan kiritiladi; rang/o'lcham yangi variantlarga majburlanmaydi. Legacy size/color va barcha IDlar saqlangan.

Bir nechta rasm: 8 MB, 20 MP, JPEG/PNG/WebP; haqiqiy dekodlash va metadata olib tashlangan WebP qayta kodlash (Pillow). Tasodifiy server nomi, preview, tartib/asosiy rasm va alohida moslik/ruxsat tasdig'i. Tasdiqlanmagan mahsulotlarda neytral belgi; original fayllar saqlanadi. /admin/import CSV matnini avval tekshiradi, qator xatosi/preview beradi, keyin tranzaksion nol-qoldiqli arxiv mahsulotlarini yaratadi; qayta tasdiqlash dublikat yaratmaydi.

Variant narxi katalog/sevimlilar/savat/checkoutga ulandi, order_items SKU/label/atribut/narx snapshoti saqlanadi. Soxta OMMABOP/YANGI belgilar olib tashlandi, mavjudlik/real sharhlar va variant tanlashli savat formasi qo'shildi. Commerce 4/4 (atribut/vakolat, narx snapshot/arxiv, xavfsiz rasm/tasdiq, import/replay), release 5/5 HTTP/DB o'tdi. Brauzer dalili hali yo'q.

## Davom ettirish A: yagona mavjud admin interfeysi

Mavjud /admin va staff sahifalari bir admin header/nav uslubiga keltirildi. Operator/ombor buyurtmalari responsive kartalar; qidiruv/status filtri, 20 yozuvli sahifalash va bo'sh holat qo'shildi. Tugmalar `ORDER_TRANSITIONS` va `allowed_order_actions` dan olinadi: shipped holatida packing endi ko'rinmaydi va server 409 qaytaradi. Admin 10/10 HTTP/DB regressiyasi o'tdi; yangi doimiy hisob yoki rol yaratilmadi. Brauzer o'lchovlari F bosqichida, hali bajarilgan emas. SW statik kesh v5.

## Git audit

87 original untracked files were reviewed. No prior commits existed. .env, SQLite and sidecars, logs, backups, .audit fixture copies and raw historical capture files remain ignored. No image EXIF metadata was found in the reviewed product/icon raster assets.

Before the first commit, saved HTML CSRF values and Cloudflare beacon tokens were removed. Phone fields became runtime markers; archived profile order/address sections were replaced by empty sections filled from the authenticated session. The obsolete checkout snapshot was replaced by a minimal server-rendered placeholder. Source backups remain outside Git. Synthetic test accounts in test code use test/example domains and are not production user records.

Local commits are split into application/assets/templates, test utilities, and documentation. No remote or push. No configured Git author was found; command-local HAO Market Local <local@haomarket.invalid> was used without changing global settings.

Use `python tools/check_commit_safety.py` after staging. The scanner prints only file/reason, never secret values. It is a targeted safeguard, not a guarantee that arbitrary future PII can be recognized.

## PWA

Manifest scope/start URL and 192/512 PNG endpoints passed HTTP tests. Cache version is hao-public-v2. Offline tests use a real in-memory cache model, not a fabricated unconditional cache result. Cached CSS, JS, icon and neutral image were returned when fetch failed. Private GET/POST and page HTML were never cached. Private navigations fall back only to a generic offline document. no-store/private (case insensitive), redirect, query and foreign-origin responses are excluded. Activation removes only old hao-public-* caches.

Product photos and live catalog HTML are intentionally not precached. Offline support means public UI resources and a generic connection message, not stale prices, stock, cart or orders.

## Mobile

Browser discovery returned no connected browsers. No real mobile screenshot, viewport measurement or pointer hit test was performed.

Static CSS review found the shared width:100% input rule could expand the cart quantity input beyond its inline controls. Quantity input is now fixed at 4rem with two 44px touch buttons; card action rows wrap on narrow screens. Long product names wrap; navigation wraps; mobile grid tracks can shrink. These are code-level fixes, not claims of verified rendered layouts.

## Test results

- P0: 8/8 PASS.
- P1: 10/10 PASS, including concurrent checkout and rollback.
- Full customer path/shared pages/PWA HTTP: 3/3 PASS.
- Service-worker in-memory offline/privacy/update tests: PASS.
- Original database data compared to pre-review backup: unchanged (14 tables).

## Browser checklist still required

Use a separate test DB. Inspect 320, 360, 390, 768 and 1280px widths:
1. Home and catalog: no horizontal page scrollbar, cards remain within viewport, search/category/navigation are reachable.
2. Product: a long name wraps; variant dropdown, quantity and both purchase buttons can be tapped.
3. Cart: tap +/-; verify count and total; controls and removal action do not overlap.
4. Checkout: select saved/new address, leave new address blank and confirm 422 message, then create a test order. Check keyboard does not obscure focused fields and buttons remain reachable.
5. PWA: install, load online once, disconnect, check generic offline page without user/order data. Inspect Cache Storage: public allowlist only. Reconnect and confirm data refreshes.
6. Upgrade: reload SW v2 and confirm old hao-public-v1 is removed while unrelated caches remain.

No public deployment, real payment, or write to the original database was performed.

## Current browser handoff (2026-09-23)

Read baseline commits: 984964b, 0eda3de, 93ec1a9. Browser discovery returned no connected apps/browsers; explicit Edge creation returned "Browser is not available: edge". **No checklist item below passed in a real browser in this stage.**

Isolated server is running at **http://127.0.0.1:59804** (test process PID 28580). It uses `.audit/manual-20260923-171906-4aac/haomarket.db`, never the original database. Synthetic login is in the local ignored file `.audit/manual-20260923-171906-4aac/LOGIN.txt`; credentials are intentionally not copied into this report or Git. If the server stops, run `python -B tools/start_manual_review.py` and use the new URL printed by the launcher.

### Exact manual steps - all pending browser verification

Use Edge/Chrome DevTools (F12), device toolbar (Ctrl+Shift+M), Responsive mode. Repeat at **320, 360, 390, 768, 1280 CSS px**, preferably 900px height and 100% browser zoom. Only use the URL above.

1. **Home/catalog:** open http://127.0.0.1:59804/ and http://127.0.0.1:59804/katalog . Scroll vertically and horizontally. Expected: no page-level horizontal scroll; header/cards/buttons do not overlap. For a measurable check, Console `document.documentElement.scrollWidth <= window.innerWidth` should be true.
2. **Search/filter/sort:** open http://127.0.0.1:59804/katalog?q=UITEST . Expected: UITEST Basic (100,000) and UITEST Plus (150,000). Choose "Avval arzonlari": Basic first; "Avval qimmatlari": Plus first. Click "Erkaklar": Basic only, search and sorting remain selected. Click "Barchasi": both return and current search/sort remain. New HTTP regression covers these parameters, not the real clicks.
3. **Login:** open http://127.0.0.1:59804/kirish . Enter only the synthetic login from LOGIN.txt and click the login button. Do not use a real customer account. Two saved addresses exist: "Sinov uy" and "Sinov ish".
4. **Variant/add:** open http://127.0.0.1:59804/mahsulot/uitest-basic-bd72f3-217 . Choose **L / Kok**, quantity **2**, click "Savatga qo'shish". Expected: success notification and cart count 2. Visit home, catalog, product, http://127.0.0.1:59804/savat , http://127.0.0.1:59804/rasmiylashtirish and http://127.0.0.1:59804/profil : count stays 2.
5. **Cart controls:** at `/savat`, tap `+`: quantity/count 3, total 300,000; tap `-`: 2 and 200,000. Tap "O'chirish": empty cart/count 0. Reopen the product and add L / Kok x2 again. Every button must be reachable and separate at each width.
6. **Required address:** at `/rasmiylashtirish`, choose "Yangi manzil", leave the address blank and click "Buyurtmani tasdiqlash". Expected: readable validation message, no order created, cart remains 2 and total remains 200,000.
7. **Saved address/order:** select "Sinov ish" and confirm. Expected: redirect to `/buyurtma/<generated-number>`; address contains **Sinov kochasi 200**, product variant **L / Kok**, quantity **2**, total **200,000**, payment cash-on-delivery. Cart count becomes 0. Only the copied DB receives the order.
8. **New address:** add L / Kok x1 again, choose "Yangi manzil", enter **Sinov kochasi 300**, retain the prefilled synthetic recipient/phone, confirm. Expected: order address 300, quantity 1, total 100,000. Check that the mobile keyboard does not obscure fields or the confirmation button.
9. **PWA install/offline:** while online, load the catalog once and use the browser install-app action if offered. In DevTools Application -> Service Workers, ensure the worker is active/controlling; reload once if needed. Network -> Offline, then reload `/profil`, `/savat`, `/rasmiylashtirish` and an order URL. Expected: only the generic offline message, no cached user/order/cart details. Cache Storage should list public static paths and `/offline.html` only. In Console, `fetch('/assets/marketplace.css').then(r => r.status)` should give 200 while offline and controlled. Restore Online and reload to see fresh server data.
10. **Upgrade:** if this browser profile already has the old HAO v1 worker/cache, go online, choose Update for the service worker, close old controlled tabs, then reopen the same test origin. Expected: v2 active and old `hao-public-*` caches removed, unrelated caches retained. If no prior v1 worker exists, this is **not yet a real upgrade test**. The legacy-cache cleanup logic passed the model test; do not label that as an actual browser upgrade.

### Fix and tests in this stage

Found through code/HTTP inspection: clicking a category discarded query/sort; submitting sorting discarded the category; the home catalog inherited the previous request's session filter. Fixed with request-local URL parameters, encoded category links preserving query/sort and a hidden category form field.

- `python -B tools/test_release.py`: **4/4 PASS**, including the new filter state regression (failed before the fix, passed after).
- `python -B tools/test_p0.py`: **8/8 PASS**.
- `python -B tools/test_p1.py`: **10/10 PASS**.
- `tools/test_sw.mjs`: **PASS** in Node cache model, not a browser.
- Isolated live server: home/catalog/product/manifest/2 PNG icons/service worker returned HTTP 200.
- Original DB compared to the launcher snapshot: **14 tables unchanged**.

Stage changes: `server.py`, `tools/test_release.py`, `tools/start_manual_review.py`, `REVIEW_REPORT.md`. Browser layout, actual pointer interaction, PWA installation and real offline/worker upgrade remain unverified. No remote, push, public deployment or real payment activation.


## 2026-09-23: yagona katalog qidiruvi va 675 px uchun joylashuv

- Sabab: umumiy header qidiruvi faqat `q` yuborardi; katalog formasi `q`, `category`, `sort` yuboradi. Bosh sahifa, `/index.html` va `/katalog` endi faqat katalog qidiruvini chiqaradi. Boshqa sahifalarda header qidiruvi saqlangan.
- `server.py`: takroriy header formasi olib tashlandi, katalog qidiruvi va saralashga accessible nomlar berildi. Kategoriya va saralash holati saqlanadi.
- `assets/marketplace.css`: katalog headeri ikki ustunli; 700 px va undan tor ekranda navigatsiya alohida qatorga tushadi. Qidiruv maydoni siqila oladi, tugma alohida ustunda; saralash tor ekranda alohida qatorda. Bu CSS o'zgarishi, vizual test natijasi emas.
- `sw.js`: statik resurs yangilanishi uchun kesh `hao-public-v3` ga ko'tarildi.
- `tools/test_release.py`: har sahifada aynan bitta qidiruv inputi, kategoriya bilan birga matnli qidiruv, narx bo'yicha ikkala saralash, nofaol/boshqa kategoriya/mos kelmagan mahsulotlar chiqarilmasligi va bo'sh natija tekshirildi.

Mahsulotlar farqi (bazalar faqat o'qildi): asl bazada active=1: 38; sinov bazasida active=1: 40. Qo'shimcha ID 217 `UITEST Basic`, ID 218 `UITEST Plus`, ikkalasi active=1. Ular `tools/start_manual_review.py` yaratgan sinov mahsulotlari. Asl mahsulotlarning ID/nom/statuslari bir xil, yo'qolgan ID yo'q. Demak farq filtrdan emas, alohida bazadagi ikki sinov yozuvidan. Asl bazaning barcha jadvallari fingerprintlari oldingi saqlangan nusxa bilan bir xil.

Bajarilgan testlar:
- `python -B tools/test_p0.py`: 8/8 OK.
- `python -B tools/test_p1.py`: 10/10 OK.
- `python -B tools/test_release.py`: 5/5 OK; yozuvlar faqat alohida sinov bazalarida.
- `tools/test_sw.mjs`: Node orqali in-memory cache modeli PASS, shaxsiy URL va POST keshdan chiqarilishi hamda eski kesh yangilanishi. Bu real brauzer offline sinovi emas.
- Sinov serveri o'sha alohida baza bilan qayta ishga tushirildi. `http://127.0.0.1:59804/`: HTTP 200, HTMLda bitta qidiruv inputi va 40 mahsulot.
- `git diff --check`: o'tdi.

Brauzer holati: avtomatlashtirish vositasi `apps=[]`, `browsers=[]` qaytardi. Ushbu bosqichda real brauzerda hech bir band tekshirildi deb belgilanmaydi. Gorizontal scroll, ustma-ust tushish va tugmalarning amalda bosilishi hali qo'lda tekshiriladi.

Qo'lda qisqa tekshiruv:
1. `http://127.0.0.1:59804/` ni Ctrl+F5 bilan yangilang. DevTools ekran kengligini 320, 360, 390, 675, 768, 1280 px qiling. Katalogda bitta qidiruv bo'lsin; 675 px da logo va navigatsiya alohida qatorda, qidiruv/tugma va saralash o'z chegaralarida bo'lsin. Gorizontal scroll yoki ustma-ust element bo'lmasin.
2. Qidiruvga `UITEST` yozib `Qidirish`ni bosing: 2 mahsulot. `Erkaklar` kategoriyasini bosing: faqat `UITEST Basic`. `Avval qimmatlari`ni tanlang: qidiruv matni va kategoriya saqlansin. `Barchasi`ni bosing: `UITEST Plus` oldinda, `UITEST Basic` keyin. `Avval arzonlari`: tartib teskari.
3. `UITEST Basic`ni oching: headerda bitta qidiruv bo'lsin. Katalogga qayting: yana bitta katalog qidiruvi. Navigatsiya va qidiruv tugmalarini barcha kengliklarda bosing.
4. DevTools Application orqali service worker yangilanishini kuting va eski tablarni yoping. Aktiv kesh `hao-public-v3` bo'lsin; eski `hao-public-v2` o'chsin. Offline rejimda shaxsiy kabinet, savat, checkout va buyurtma tafsilotlari chiqmasin. Bu tekshiruv hali bajarilmagan.

## 2026-09-30: savat, sinov serveri va suratlar auditi

### Foydalanuvchi bildirgan qo'lda tekshiruvlar

Quyidagi natijalar foydalanuvchining qo'lda bajargan tekshiruvi sifatida qayd etildi; agentning yangi brauzer testi emas:

- UITEST Plus savatga qo'shilgan; savat belgisi 1 bo'lgan.
- Miqdor 2 qilinganda belgi 2, jami 300 000 so'm bo'lgan.
- Checkout tugmasi `/kirish?next=/rasmiylashtirish` sahifasiga olib o'tgan.
- Login, checkout formasi va buyurtmani tasdiqlash hali qo'lda tekshirilmagan.

### Sinov serveri

- Mavjud `tools/start_manual_review.py` yangi alohida nusxa yaratib serverni ishga tushirdi: **http://127.0.0.1:53457**.
- Baza: `.audit/manual-20260930-140730-5255/haomarket.db`; yangi kod bilan qayta yuklangandan keyingi PID **21768**. Qayta yuklashda ham jarayonning `HAO_DB_PATH` qiymati tekshirildi.
- Ishlayotgan jarayon muhiti Windows ReadProcessMemory orqali o'qildi: `HAO_DB_PATH` aynan yuqoridagi sinov fayliga teng; `HAO_ENV_FILE` sinov papkasidagi absent.env, demo seed o'chiq. Faqat shu xavfsiz maydonlar chiqarildi. Katalog HTTP 200 va ikkala UITEST mahsuloti tasdiqlandi.
- Launcher yangi sinov hisobini yaratdi. Shu nusxaning mavjud `LOGIN.txt` fayli lokal/ignored; hisob ma'lumotlari hisobot yoki Gitga ko'chirilmaydi. Eski sinov nusxasi va uning LOGIN.txt fayli saqlangan.
- Yangi sinov serveri yangi hisob va sessiyalar bilan ishlaydi; savatni qayta to'ldirib, shu nusxaning LOGIN.txt faylidagi hisob bilan kiring.
- Shu LOGIN.txt faylini VS Code'da ochish buyrug'i muvaffaqiyatli bajarildi; mazmuni chiqarilmadi.

### Savat ko'rinishi

- Faqat `.cart-item` ichida rasm/neytral belgi mobil ekranda 80×80, 640 px dan boshlab 96×96 px. Nom, variant va narx yonida; miqdor va o'chirish amallari keyingi qatorda.
- Rasm tasdiqlanmagani haqidagi yozuv saqlanadi va to'liq qatorga joylashadi. Mahsulot tafsiloti sahifasidagi katta rasm qoidalari o'zgarmagan.
- Statik resurslar keshi `hao-public-v4` ga ko'tarildi. Yangi joylashuvning real brauzerdagi vizual tekshiruvi hali bajarilmagan.

### 38 faol mahsulot: mavjud rasm va holat

Asl baza faqat o'qildi. Har bir lokal rasm Pillow verify orqali ochildi. `https://haomarket.uz/storage/` yo'li serverda `/assets/` ga almashtiriladi; tashqi domen tekshiruvi emas. Mavjud rasm fayllari saqlandi.

Umumiy demo: 18; alohida demo/namuna: 19; paypoq fotosurati mavjud, mahsulotga aynan mosligi tasdiqlanmagan: 1. Ochilmaydigan lokal fayl: 0. Hech biri sotiladigan mahsulotning tasdiqlangan haqiqiy surati deb belgilanmadi.

| ID | Nomi | Bazadagi mavjud rasm yo'li | Holati |
|---|---|---|---|
| 1 | Klassik oq ko‘ylak | `https://haomarket.uz/storage/products/demo/hao-0001.webp` | Umumiy demo: 1/23 bir xil oq ko'ylak; saytda neytral belgi; fayl ochiladi |
| 2 | Keng bichimli qora futbolka | `https://haomarket.uz/storage/products/demo/hao-0002.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 3 | To‘q ko‘k jinsi shim | `https://haomarket.uz/storage/products/demo/hao-0003.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 4 | Yengil bomber kurtka | `https://haomarket.uz/storage/products/demo/hao-0004.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 5 | Atlas midi ko‘ylak | `https://haomarket.uz/storage/products/demo/hao-0005.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 6 | Kashmir kardigan | `https://haomarket.uz/storage/products/demo/hao-0006.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 7 | Yuqori belli klassik shim | `https://haomarket.uz/storage/products/demo/hao-0007.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 8 | Oversayz bej pidjak | `https://haomarket.uz/storage/products/demo/hao-0008.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 9 | Bolalar sport kostyumi | `https://haomarket.uz/storage/products/demo/hao-0009.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 10 | Paxtali rangli futbolka | `https://haomarket.uz/storage/products/demo/hao-0010.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 11 | Qizlar uchun yozgi ko‘ylak | `https://haomarket.uz/storage/products/demo/hao-0011.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 12 | Issiq kapyushonli kurtka | `https://haomarket.uz/storage/products/demo/hao-0012.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 13 | Nafas oluvchi sport futbolkasi | `https://haomarket.uz/storage/products/demo/hao-0013.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 14 | Elastik yugurish losini | `https://haomarket.uz/storage/products/demo/hao-0014.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 15 | Uniseks sport kostyumi | `https://haomarket.uz/storage/products/demo/hao-0015.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 16 | Yengil shamolpo‘sh | `https://haomarket.uz/storage/products/demo/hao-0016.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 17 | Minimalistik bel sumkasi | `https://haomarket.uz/storage/products/demo/hao-0017.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 18 | Klassik charm kamar | `https://haomarket.uz/storage/products/demo/hao-0018.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 19 | Paxtali beysbolka | `https://haomarket.uz/storage/products/demo/hao-0019.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 20 | Yumshoq qishki sharf | `https://haomarket.uz/storage/products/demo/hao-0020.webp` | Alohida demo/namuna; mahsulotga mosligi tasdiqlanmagan; fayl ochiladi |
| 22 | Yumshoq paypoq | `https://haomarket.uz/storage/products/01KZWWRZXX1BRSXQ0B5BE7A57C.png` | Paypoq fotosurati; aynan mahsulotga mosligi/ruxsati tasdiqlanmagan; fayl ochiladi |
| 23 | Sinov premium hudisi | `/assets/products/demo/hao-0001.webp` | Umumiy demo: 1/23 bir xil oq ko'ylak; saytda neytral belgi; fayl ochiladi |
| 201 | Yog‘och konstruktor to‘plami | `/assets/market/toys.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 202 | Interaktiv robot do‘st | `/assets/market/toys.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 203 | Rangli rivojlantiruvchi pazl | `/assets/market/toys.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 204 | Yumshoq ayiqcha Premium | `/assets/market/toys.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 205 | Amber Bloom Eau de Parfum | `/assets/market/perfume.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 206 | Rose Mist Eau de Parfum | `/assets/market/perfume.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 207 | Cedar Noir erkaklar atiri | `/assets/market/perfume.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 208 | Fresh Citrus kundalik atir | `/assets/market/perfume.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 209 | Simsiz quloqchin Pro | `/assets/market/electronics.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 210 | Smart soat Active | `/assets/market/electronics.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 211 | Mini Bluetooth karnay | `/assets/market/electronics.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 212 | Powerbank 20 000 mAh | `/assets/market/electronics.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 213 | Aroma diffuzor Air | `/assets/market/home.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 214 | Termo krujka Travel | `/assets/market/home.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 215 | Minimal stol lampasi | `/assets/market/home.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |
| 216 | Keramika vaza Nordic | `/assets/market/home.png` | Umumiy kategoriya demo rasmi; saytda neytral belgi; fayl ochiladi |

### Ushbu bosqichdagi tekshiruvlar

- `python -B tools/test_p0.py`: **8/8 PASS**.
- `python -B tools/test_p1.py`: **10/10 PASS**.
- `python -B tools/test_release.py`: **5/5 PASS**.
- `tools/test_sw.mjs`: **PASS**, mavjud VS Code Electron/Node runtime orqali (`ELECTRON_RUN_AS_NODE=1`); bu haqiqiy brauzer offline testi emas.
- Yangilangan tirik sinov serverida alohida HTTP sessiyasi: UITEST Plus 1 dona → belgi 1; PATCH 2 dona → belgi 2, jami 300 000; checkout → 303 `/kirish?next=/rasmiylashtirish`. Savatdagi yangi markup/neytral belgi va SW v4 tekshirildi. Login yoki buyurtma yaratilmagan.
- Mahsulot tafsiloti HTMLida savatning maxsus klasslari yo'q; katta rasmga tegishli umumiy qoidalar saqlangan. Rasmning ekrandagi aniq o'lchamlari hali brauzerda o'lchanmagan.
- Asl bazaning barcha **14 jadvali** launcher oldidagi fingerprint bilan bir xil. Rasm fayllari o'zgartirilmadi.

### Keyingi qo'lda tekshiruv

1. http://127.0.0.1:53457/katalog?q=UITEST ni oching. UITEST Plus variantini tanlab 2 dona qo'shing. Savatda 300 000 so'm, ixcham rasm, o'qiladigan nom/variant, bosiladigan +/- va o'chirish tugmalarini 320/390/675/1280 px da tekshiring. Mahsulot tafsilotidagi katta rasmni ham solishtiring.
2. Checkout orqali login sahifasiga o'tib, aynan yangi sinov nusxasining LOGIN.txt faylidagi hisob bilan kiring. Checkoutga qaytish, savat/variant/miqdor saqlanishini tekshiring.
3. Yangi manzilni bo'sh qoldirib tekshiring: xato chiqishi, buyurtma yaratilmasligi kerak. Saqlangan sinov manzili bilan tasdiqlang: buyurtmada UITEST Plus, tanlangan variant, 2 dona, 300 000 so'm va to'g'ri manzil bo'lsin; savat belgisi 0 bo'lsin. Keyin yangi sinov manzili bilan alohida sinov qiling.
4. PWA o'rnatish, offline va kesh yangilanishini alohida tekshiring. Hozirgi kesh v4; eski origin/profilsiz tekshiruvni haqiqiy eski-versiyadan yangilanish deb belgilamang.

## 2026-09-30: mavjud admin auditi va ichki administratorlar modeli

### O'zgarishdan oldingi dalillar (baseline commit 1d1412f)

| Qism | Amalda mavjud bo'lgan imkoniyat | Kod dalili / kamchilik |
|---|---|---|
| Kirish | `/kirish?next=/admin`, panel `/admin`; login faol va emaili tasdiqlangan hisobni talab qiladi | `server.py: handle_post /kirish`, `serve_admin`, `current_user`. Asl bazada customer, seller, operator, warehouse rollari bor; superadmin/product_admin yo'q edi. Hech bir hisob ma'lumoti chiqarilmadi. |
| Operator | Yangi buyurtmalar, tasdiqlash, omborga yuborish, bekor qilish | `serve_admin`, POST `/admin/orders/<id>/status`; mijoz/summa/status jadvali. |
| Ombor | Packing/shipped/delivered va mahsulotning umumiy qoldig'ini kiritish | POST `/admin/inventory/<id>` farqni birinchi variantga yozardi; aniq variant kirim UI yo'q. |
| Mahsulot | Seller faqat o'z mahsulotini yaratadi, narx/qoldiq/faollikni tahrirlaydi | `serve_seller`, eski `/seller/products` yo'llari. Kategoriya matn; nom/tavsif/surat/variant tahrir formasi yo'q edi. Yangi mahsulotga umumiy demo va Standart/Asosiy variant qo'yilardi. |
| Variant va surat | `product_variants`: size/color/stock/reserved; mahsulotda bitta image yo'li | `setup_db`, `serve_generated_product`, `prepare_page`; universal atribut, SKU, ko'p surat va upload UI yo'q. Umumiy demo neytral belgi bilan ko'rsatiladi. |
| Buyurtma/bekor | Reserv, tranzaksion jo'natish, status tarixi, bekorda rezerv bo'shashi | `change_order_status`: new→confirmed→warehouse→packing→shipped→delivered; bekor new/confirmed/warehouse da. Xaridor new/confirmed da bekor qila oladi. Qaytarish ombor oqimi yo'q. |
| To'lov | Alohida payments jadvali; checkout faqat cash; delivered paid qilmaydi | Paid bekor qilinsa refund_pending, qolganlari cancelled. `/tolov/<number>/tasdiqlash` faqat HAO_PAYMENT_MODE=test; Click va real naqd tasdiqlash UI yo'q. |
| Hisobot | Seller uchun o'z mahsulotlari paid va bekor qilinmagan buyurtmalardan dona/tushum | `serve_seller` EXISTS paid filtri; tanlangan davr, qaytarish, variant bo'yicha to'liq admin hisoboti yo'q. |
| Vakolat/tarix | Endpointlarda operator/warehouse/seller tekshiruvi; order_status_history va inventory_movements | Superadmin, hisob/vakolat UI va umumiy o'zgarish auditi yo'q. Buyurtma detailidagi faqat customer uchun egalik tekshiruvi boshqa rollarga haddan tashqari keng ko'rish imkonini bergan. |

### Bajarilgan 1-bosqich

- `IMPLEMENTATION_PLAN.md` oldin mavjud emas edi; adminlar modeli bilan yaratildi. Universal mahsulot/katalog dizayni/Click qoldirildi, seller onboarding/kabinet kengayishi keyinga ko'chirildi. Qolgan bosqichlarning ma'lumot modeli va qabul testlari aniq yozildi.
- `server.py: ROLE_PERMISSIONS / has_permission / require_permission`: serverdagi markaziy vakolatlar. Yozuv tranzaksiyasida rol/status qayta o'qiladi. Registratsiyaga yuborilgan role qabul qilinmaydi.
- `serve_staff_page / save_staff_user`: superadmin hisob yaratish, mavjud hisobga rol/status berish, bloklash, oxirgi faol/tasdiqlangan superadminni saqlash. O'zgarishda sessiyalar bekor bo'ladi; auth_stamp rol va statusga ham bog'langan. Hisob yaratish ichki, tekshirilgan xodim uchun; bu ochiq sotuvchi registratsiyasi emas.
- `save_admin_product`: barcha mahsulotlarda nom, hozircha matnli kategoriya, tavsif, manba/yetkazib beruvchi, narx va faollik. Tavsif mahsulot sahifasida escaped matn sifatida ko'rsatiladi, manba ichki qoladi. Arxiv active=0 orqali; mahsulot/order_items/variantlar o'chirilmaydi. Yangi mahsulot nol qoldiq va neytral rasm bilan yaratiladi; seller_id orqali yangi sotuvchi hisobiga bog'lanmaydi.
- Eski `/seller/products*` POST yo'llari 403. Sellerning tarixiy sahifasida yozish formalari olib tashlangan; u qayta rivojlantirilmagan. Eski seller_id, rasmlar va tarixiy ma'lumotlar saqlangan.
- Operator mavjud status mashinasida tayyorlash/jo'natish/yetkazishni ham bajaradi. Ombor/superadmin qoldiqni o'zgartira oladi; sabab majburiy. Aniq variant bo'yicha kirim/qaytarish UI keyingi bosqichda; hozirgi umumiy-qoldiq algoritmi qayta yozilmadi.
- `record_audit`, `admin_audit`: actor_id, vaqt, amal, obyekt IDsi, oldin/keyin va sabab. Mahsulot, hisob/vakolat, ombor tuzatishi, order status va test to'lov amallari yoziladi; parol/tokenlar yozilmaydi. Audit muvaffaqiyatsiz bo'lsa asosiy o'zgarish rollback bo'ladi. Eski status/ombor jurnallari saqlangan.
- `serve_order`: mahsulot admini/seller/noma'lum rol boshqa xaridor buyurtmasini ko'ra olmaydi; operator/warehouse/superadmin tegishli vakolat bilan ko'radi. Yetkazildi hali ham pul olingani degani emas.

### Migratsiya, test va sinov serveri

- `setup_db` qo'shimcha migratsiyasi: catalog_products.description/source va admin_audit. Asl bazada bajarilmadi. Nusxada ikki marta migratsiya va eski ustunlardagi barcha yozuvlar tengligi, integrity_check=ok tekshirildi.
- `tools/test_admin.py`: **9/9 PASS** — ruxsatlar/CSRF/legacy seller yopilishi; arxiv va tarix; nol-qoldiqli yaratish; hisob/oxirgi superadmin; sessiya revokatsiyasi/noma'lum rol; audit rollback; ombor sababi/operator fulfilment; nusxa migratsiyasi; public role injection.
- P0 **8/8**, yangilangan P1 **10/10**, release **5/5 PASS**. P1 oldingi sotuvchi narx/faollik testini yangi product_admin endpointlariga o'tkazadi, nusxani backupdan keyin migratsiya qiladi. Seller paid revenue regressiyasi saqlangan.
- `tools/start_manual_review.py --staff` faqat yangi nusxada to'rtta sun'iy staff hisobini yaratadi. **http://127.0.0.1:50631**, PID **17232**, `.audit/manual-20260930-144940-597a/haomarket.db`. Ishlayotgan jarayonning HAO_DB_PATH qiymati aynan shu faylga tengligi tekshirildi. Real to'lov/email o'chiq.
- To'rtta yangi rol bilan HTTP login va ruxsatli admin sahifalarining 200 javobi tekshirildi. Bu brauzerda tugmalar bosilganini bildirmaydi. Yangi admin UI uchun brauzer qabul testi hali qolgan.
- Asl bazaning **14 jadvali** oldingi hamda yangi launcher oldi fingerprintlariga teng. Asl hisoblar/rollar, buyurtmalar, mahsulotlar va rasm fayllari o'zgarmadi. Eski 53457 serveri faqat o'z sinov DB yo'li tekshirilgandan keyin to'xtatildi, barcha fayllari saqlandi.
- Admin hisoblari faqat yangi nusxadagi ignored `ADMIN_LOGIN.txt` da, oddiy xaridor hisobi `LOGIN.txt` da. Hech biri hisobot/Gitga kiritilmadi. Asl muhitda birinchi superadmin hali tayinlanmagan.

### Hozir qanday ishlatiladi

1. http://127.0.0.1:50631/kirish?next=/admin ni oching; ADMIN_LOGIN.txt dagi kerakli sinov rolini tanlang. Oddiy LOGIN.txt xaridor hisobidir, admin huquqini bermaydi.
2. Superadmin bosh sahifasida Mahsulotlar, Hisoblar va vakolatlar, Amallar tarixi, Buyurtmalar, Ombor havolalari bor. Product_admin to'g'ridan-to'g'ri mahsulotlar sahifasiga tushadi; operator va warehouse avvalgi ish panellariga tushadi.
3. Qo'lda: faqat yangi sinov mahsulotini yarating/tahrirlang/arxivlang, keyin auditni ko'ring. Superadmin sinov xodimi yaratsin va vakolatni tekshirsin; oxirgi superadmin bloklanmasin. Mahsulot adminida qoldiqni o'zgartirish mumkin bo'lmasin.
4. Keyingi bajariladigan bosqich — universal kategoriya/xususiyatlar, variant/SKU va ko'p surat boshqaruvi. Ombor qaytarishi, naqd tasdiq/Click, davrli hisobotlar va tizim sozlamalari hali bajarilgan deb belgilanmaydi.
