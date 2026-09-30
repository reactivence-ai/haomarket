# HAO Market — yagona yakuniy holat

2026-09-30. Funksional baseline: **5c9e84c**. Keyingi ish: migratsiya/tiklash repetitsiyasi va hujjatlarni birlashtirish. Ushbu fayl joriy holat uchun asosiy manba; boshqa hisobotlardagi sanali bo'limlar tarixiy dalildir. Loyiha haqiqiy ommaviy ishga tushirishga hali qabul qilinmagan.

## Amalga oshirilgan

| Qism | Mavjud imkoniyat |
|---|---|
| Adminlar | Server vakolatlari; superadmin, mahsulot administratori, operator va omborchi interfeyslari; hisob/vakolat boshqaruvi va audit. Mustaqil seller onboarding/kabineti keyingi bosqichga qoldirilgan. |
| Mahsulot/katalog | Kategoriya/meros xususiyatlar, SKU/variant/narx/manba, arxiv; CSV preview/confirm; katalog filtrlari, mahsulot sahifasi, savat va narx snapshotlari. |
| Surat | Yuklash/preview/asosiy/tartib/almashtirish, moslik/huquq dalili va tasdiqlagan shaxs/vaqt. Demo avtomatik tasdiqlanmaydi. |
| Buyurtma/ombor | Status o'tishlari, rezerv, kirim/tuzatish, jo'natish, bekor, qaytarish/karantin; sabab/mas'ul/vaqt jurnali va takroriy so'rov himoyasi. |
| Naqd to'lov/hisobot | Yetkazishdan alohida cash tasdiq/refund qaydi. Variant/davr bo'yicha sotilgan/qaytgan/qoldiq/rezerv va mahsulot tushumi; cancelled/unpaid haqiqiy tushumga kirmaydi. |
| Yetkazish | Hudud/usulga qat'iy tarif va muddat; checkout server hisobi; eski buyurtmada o'zgarmas tarif/manzil snapshoti. Tarif yo'q bo'lsa checkout yopiq. |
| Biznes matnlari | Versiyali oferta, maxfiylik, qaytarish va izohlarni admin orqali saqlash; tasdiqlanmagan qiymatlar kiritilmagan. |
| Click | Standartda o'chiq lokal callback adapteri, imzo/summa/prepare/complete/expiry/replay nazorati. Checkout/invoice boshlash, tashqi reversal/reconciliation hali ulanmagan. |
| PWA | Manifest, service worker statik allowlist/offline fallback, shaxsiy yo'llarni keshlamaslik. |
| Migratsiya | Qo'shimcha sxema, demo seed opt-in; nusxada zaxira, qayta migratsiya, startup va tiklash uchun `tools/rehearse_migration.py`. |

## Test bilan tasdiqlangan

| Dalil | Qamrov va chegara |
|---|---|
| 39efcf3 | O'sha baseline da 46/46 HTTP/DB, SW modeli; Edge to'liq xarid/fulfilment/cash/qaytarish va 80 viewport o'lchovi. Bu joriy commitda barcha test qayta bajarildi degani emas. |
| 2dad858 | 24/24 admin/commerce/Click; Edge 26 amal guruhi; haqiqiy offline, v5 → v6 cache yangilanishi va shaxsiy cache 0. |
| f0e79f5 | Mahsulot → surat/import → kirim → katalog/savat: Edge 16 guruh, 2 tegishli regressiya. Sintetik kontent bilan. |
| 5c9e84c | 13 yetkazish/Click + 4 commerce regressiyasi; Edge 5 guruh: 150000+17000=167000, soxta jami rad, tarif keyin o'zgarsa eski buyurtma saqlanadi. |
| Joriy migratsiya repetitsiyasi | `.audit/migration-20260930-172810-eb42/result.json`: asl DBdan yangi backup, committed code ZIPdan server, 25 noyob manba rasm fayli, migratsiya ikki marta, 14 eski jadvalning barcha eski ustun/yozuvlari teng; ID/narx/tarix/parollar saqlangan. |
| Tiklash | Alohida restore nusxasida narx ataylab buzildi, oldingi backup bilan tiklandi: original sxema/indekslar/yozuvlar teng; qayta migratsiya natijasi bir xil. Asl DB va rasmlar o'zgarmagan. |
| Login va ichki sahifalar | Migratsiya va tiklashdan keyin mavjud operator/omborchi: login 303; katalog, buyurtmalar, ombor, hisobot, buyurtma tafsiloti 200 — jami 20 autentifikatsiyalangan sahifa GET. Faqat alohida login nusxalarida foydalanuvchi ruxsati bilan vaqtinchalik parol qo'yildi; yangi hisob/rol yo'q. Bu HTTP testi, brauzer testi emas. |
| Ajratish | Review bazalaridan biror user/product/tarif import qilinmagan. Asl manbadagi yozuvlar, hatto oldingi demo kontent bo'lsa ham, o'chirilmagan. Yangi sxemada delivery/categories/gallery jadvallari bo'sh. Click callback 404. |

## Tekshirilmagan yoki to'liq tugallanmagan

- Asl parollar bilan login: mavjud lokal parol hashga mos kelmadi. Vaqtinchalik nusxa paroli bilan login bu talabni almashtirmaydi.
- Asl ma'lumot nusxasida superadmin/product_admin login: manbada bu rolli hisob yo'q. Tayinlash migratsiya ichida bajarilmaydi.
- Asl ma'lumot nusxasida brauzer/inson qabuli va yozuvli operatsion oqim. Ushbu repetitsiyada yangi biznes buyurtma yoki tarif yozilmadi; oldingi funksional testlar sintetik alohida bazalarda.
- PWA OS darajasida o'rnatish/qayta ochish. Offline/upgrade o'tgani install qabulini anglatmaydi.
- Haqiqiy Click provider/sandbox, outbound checkout/invoice, reversal/reconciliation; real pul o'tkazilmagan.
- Production HTTPS/reverse proxy, doimiy servis/monitoring, real SMTP yuborish va tiklash bo'yicha operatsion qabul. Hozir server lokal sinov uchun.

## Tashqi ma'lumot kutilayotgan — yagona ro'yxat

1. **Haqiqiy assortiment:** tasdiqlangan nom/tavsif/kategoriya/xususiyat/SKU/narx/qoldiq/yetkazib beruvchi va mahsulot IDlariga mos ruxsatli rasmlar. Hozir 38 faol mahsulot: 18 umumiy demo, 19 demo/namuna, 1 mosligi/huquqi noma'lum; haqiqiy tasdiqlangan 0, buzilgan/yo'q 0 (PHOTO_INVENTORY.md).
2. **Savdo va qaytarish:** yuridik rekvizitlar, oferta/maxfiylik, to'lov/bekor/qaytarish muddatlari va istisnolari; tovar va yetkazish haqini qaytarish xarajatlari/tartibi; naqd pulni tasdiqlaydigan mas'ullar.
3. **Yetkazish:** manzildagi hududlarga mos xizmat hududlari, usullar/kuryerlar, tasdiqlangan tariflar/muddatlar, bepul yoki maxsus shartlar. Hozirgi modul qat'iy hudud/usul tarifi; masofa/vazn/kuryer API alohida talab.
4. **Mavjud adminlar:** asl operator/omborchi uchun ishlaydigan kirish usuli; qaysi mavjud hisobga superadmin va mahsulot boshqaruvi berilishi haqida egasining qarori. Parollarni chat/Gitga emas, xavfsiz lokal kanalga berish.
5. **Click:** service_id, maxfiy Shop kaliti, merchant/sandbox tasdig'i, HTTPS prepare/complete/return manzillari, tanlangan checkout/API rekvizitlari, rezerv TTL va reconciliation/refund qoidalari. Sirlar xavfsiz konfiguratsiyada; provider qabuli alohida.
6. **Ishga tushirish muhiti:** domen/HTTPS/hosting, production URL, real SMTP provayderi va jo'natuvchi domeni, maxfiy sozlamalar egasi, backup saqlash joyi/muddati, servis/monitoring va rollback mas'uli, o'tish vaqti hamda qabul ruxsati.
7. **Qo'lda qabul:** PWA o'rnatish/qayta ochish (PWA_ACCEPTANCE.md), haqiqiy mahsulot/surat va biznes matnlari, mavjud adminlarning yakuniy foydalanish qabuli.

## Foydalanish va dalillar

- MIGRATION_RUNBOOK.md — originaldan release nusxasiga o'tish, backup/tiklash va cheklovlar.
- ADMIN_QUICK_GUIDE.md — barcha mavjud adminlar uchun qisqa yo'riqnoma.
- IMPLEMENTATION_PLAN.md — davom ettirish ketma-ketligi; REVIEW_REPORT.md — sanali bajarish dalillari.
- ADMIN_ACTION_AUDIT.md, P0_NOTES.md, P1_NOTES.md — tarixiy audit/regressiya tafsilotlari; eski ochiq bandlar yuqorida saqlandi.
- PRODUCT_ADMIN_GUIDE.md, DELIVERY_GUIDE.md, CLICK_READINESS.md, BUSINESS_REQUIREMENTS.md, PHOTO_INVENTORY.md — soha tafsilotlari.

Tiklashdan keyingi login-sinov serveri: **http://127.0.0.1:52415/kirish?next=/admin**. Faqat nusxa: `.audit/migration-20260930-172810-eb42/restored-login.db`. Vaqtinchalik mavjud rol parollari shu papkadagi `restored-LOGIN.txt` da, Gitdan tashqarida. Nusxadagi bu parollar asl bazada ishlamaydi.
