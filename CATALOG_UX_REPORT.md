# Kategoriya va mahsulot interfeysi — 2026-10-02

## Amalga oshirilgan

58fcbef ustida mavjud panellar moslashtirildi. Yangi hisob, rol yoki panel yo‘q. `product_admin` kategoriya sxemasini, operator mahsulot qiymatlarini boshqaradi; ombor va superadmin vakolatlari saqlangan.

Yo‘nalish uchun [Uzum rasmiy mahsulot yaratish yo‘riqnomasi](https://seller.uzum.uz/manual/uz/5.product-creation/) o‘rganildi: kategoriya xususiyatlari, mahsulot suratlari va variant/SKU/narxni ketma-ket kiritish. HAO rollari va savdo qoidalari alohida saqlandi.

- Kategoriya formasida “Qaysi bo‘lim ichida?”, “Xususiyat nomi”, “Nimaga tegishli?”, “Operator to‘ldirishi shart” ishlatiladi. Tanlovlar faqat ro‘yxatdan tanlash turida ko‘rinadi.
- Brend, O‘lcham, Rang, Material, Hajm, Og‘irlik shablonlari bor. Ichki kalit serverda nomdan yaratiladi; mavjud maydon nomi tahrirlanganda eski kalit va qiymatlar saqlanadi. Takroriy nom/kalit va meros maydon aniqlanadi. Admin maydonni belgilaydi, Nike/42/qora qiymatlarini operator kiritadi.
- Mavjud mahsulot endpointida besh bosqich: kategoriya → asosiy ma’lumotlar → suratlar → variantlar/narx → ko‘rib chiqish va joylash. Yangi UI mahsulotni qoralama saqlaydi. Joylash tugmasi faol kategoriya, tavsif, dalilli tasdiqlangan surat, SKU, aniq variant narxi va majburiy xususiyatlarni tekshiradi.
- Surat manbasi/huquqi, asosiy surat va tartib mavjud mexanizm orqali saqlanadi. Demo avtomatik tasdiqlanmaydi. Eski fayllar o‘chirilmaydi.
- Oddiy katalog amallarida sabab ixtiyoriy, auditda avtomatik izoh, xodim, vaqt va o‘zgarishlar qoladi. Huquq, bekor qilish, qoldiq tuzatish izohi majburiy.
- Variant qiymatlari mahsulot tanlovi, savat va buyurtma/ombor ro‘yxatida ko‘rinadi. Buyurtma snapshoti saqlanadi.

## Test bilan tasdiqlangan

Faqat `.audit` nusxalari; mavjud hisoblar ishlatildi.

| Tekshiruv | Dalil |
|---|---|
| Avtomatik: kalit, dublikat, nom tahririda Nike saqlanishi; qoralama/surat/SKU/joylash/snapshot; muhim izohlar | `tools/test_catalog_wizard.py`, 3/3, `.audit/actions-c0d9096456d9`; admin list variant price verified |
| Avtomatik: xato forma qiymatlarini saqlash, aniq xabar, variant maydonlari, XSS/rollback, operatorga kategoriya taqiqi | `tools/test_attribute_form.py`, 3/3, `.audit/actions-142429a77ccb` |
| Avtomatik: rol, noqonuniy endpoint, status/rezerv, eski sessiya vakolati | `tools/test_role_workflow.py`, 9/9, `.audit/actions-fd7984024432` |
| Avtomatik: katalog/media/import, ombor/to‘lov/hisobot regressiyasi | `tools/test_panel_audit.py`, 24/24, `.audit/actions-2949edda1277` |
| Edge brauzer: mavjud admin kategoriya va 3 tayyor xususiyat → operator qoralama, fayl yuklash/tasdiqlash, SKU/42/qora/narx, joylash → ombor kirimi → xaridor variant/savat/yetkazish/buyurtma → operator omborga → omborchi o‘ziga olish/qadoqlash → xaridorda Qadoqlandi | `.audit/action-browser-20261002-160010/` ichidagi `mode: wizard, passed: true` result.json; `tools/browser_wizard.mjs` |
| Edge: kategoriya va besh bosqich, 320/360/390/768/1280 px | `--wizard-layout`, 30 o‘lchov, shu nusxadagi result.json va skrinshotlar |

Brauzer testida sintetik tarif va sintetik mahsulot uchun lokal yaratilgan surat ishlatildi; bu haqiqiy assortiment yoki surat huquqi qabuli emas. Testlar haqiqiy tugmalarni CDP sichqon bosishi bilan yuboradi. Birinchi urinish skript 404 sabab to‘xtadi; server allowlist tuzatilib qayta oqim o‘tdi. Bo‘sh nom xabari dublikat xabari bilan bosilib qolishi ham regressiya testida topilib tuzatildi.

## Saqlash va chegaralar

Asl DBning 14 jadvali oldingi fingerprint bilan teng. Joriy 59305 serveri yangilandi: `.audit/action-browser-20261002-140542/haomarket.db` ulangan, restartdan oldin/keyin barcha 26 jadval teng; butsa, Sport kategoriyasi, hisoblar/parollar va tarix saqlandi. Yozuvli brauzer sinovi alohida 61239 nusxasida. Click o‘chiq. Asosiy skript HTTP 200. Dalil: `.audit/action-browser-20261002-160010/preservation-result.json`.

Aniq brauzer dalili: `browser-1790939419826/result.json` (oqim), `browser-1790939792537/result.json` (yakuniy 30 ekran o‘lchovi). Ikkalasi ham yuqoridagi 160010 nusxa ichida. Mobil asosiy ma’lumotlar skrinshoti ko‘zdan kechirildi; kenglik tekshiruvi barcha ko‘rinishlar uchun to‘liq qo‘lda UX qabuli emas.

Joriy brauzer oqimi qadoqlashgacha tekshirildi; jo‘natish/yetkazish oldingi dalil bo‘lib, ushbu UI o‘zgarishida qayta bosilmadi. Barcha eski brauzer ssenariylari qayta bajarilmadi; besh bosqich uchun yangi `--wizard` rejimi ishlatiladi. Haqiqiy telefon, foydalanuvchi qo‘lda qabuli, real assortiment/rasm huquqi, savdo/qaytarish qoidalari, hudud/tariflar, Click provider, PWA o‘rnatish, production server/sessiya/HTTPS/SMTP qabuli ochiq. Lokal natija production tayyorligi deb belgilanmaydi.

O‘zgargan kod: `admin_catalog.py`, `catalog_wizard.py`, `commerce.py`, `server.py`, `assets/admin-catalog.js`. Testlar: `tools/test_catalog_wizard.py`, `tools/test_attribute_form.py`, `tools/browser_wizard.mjs`, `tools/test_browser.mjs`, `tools/test_p0.py`. Reja, yakuniy holat va ikki foydalanish yo‘riqnomasi yangilandi.
