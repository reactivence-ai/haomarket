# Admin amallari auditi — 2026-09-30, baseline 39efcf3

**2026-10-06 ustuvor qoida va yangi dalil: [FINAL_CATALOG_REPORT.md](FINAL_CATALOG_REPORT.md).** Operator mahsulotni bitta sahifada kiritadi va buyurtmani aniq mavjud omborchiga biriktiradi. Omborchi faqat o‘z buyurtmasi, qaytarishi va unga tegishli buyurtma jurnalini ko‘radi. Superadmin eski topshiriqni sabab bilan biriktiradi/qayta biriktiradi; replay auditni takrorlamaydi. Quyidagi umumiy ombor navbatidan olish ko‘rsatmasi tarixiy. Yangi publication gate, autosave/revision, bulk archive va serverdagi ownership maxsus testlarda tekshirildi. Hisob/rol qo‘shilmagan.

**2026-10-02 joriy vakolat/test dalili: ROLE_WORKFLOW_REPORT.md.** product_admin endi kategoriya admini, mahsulotlar operatorga o'tdi. Yangi status oqimi va 9 + 24 + 13 avtomatik test, Edge 85 o'lchov PASS. Quyidagi eski rollar matritsasi tarixiy; joriy ruxsat uchun ishlatmang.

> Tarixiy dalil. Joriy yagona holat FINAL_STATUS.md da; eski ishga tushirish yoki ochiq-band ko‘rsatmalari o‘rniga MIGRATION_RUNBOOK.md va IMPLEMENTATION_PLAN.md dan foydalaning.

ec2d7b1 dan keyin D oqimi yetkazish bilan qayta o'tdi: `.audit/action-browser-20260930-175730/browser-1790773341062/result.json`, 85 viewport o'lchovi. Product/variant/receipt/catalog/cart/checkout/operator/warehouse/cash/return/refund/cancel va mavjud admin sahifalari PASS. Asl nusxada mavjud operator/warehouse read-only login/sahifalar 40 o'lchov PASS (`.audit/migration-20260930-180506-8a79/browser-1790773543600/result.json`); vaqtinchalik parol faqat login nusxasida. Pastdagi A/B/C/P dalillari o'zgarmagan testlarning tarixiy natijasidir.

f0e79f5 dan keyingi qo'shimcha: `/admin/delivery` hudud/usul yaratish/tahrir, tarif/muddat/faollik, revision va audit tayyor; mavjud superadmin vakolati serverda. 13 yetkazish/Click + 4 commerce regressiyasi PASS; Edge da admin → checkout → buyurtma → tarif o'zgarishi → operator 5 guruh PASS. Eng yangi dalillar REVIEW_REPORT.md boshida, foydalanish DELIVERY_GUIDE.md da.

2dad858 dan keyingi qo'shimcha qabul: mahsulot/media/import/kirim/katalog/savat va biznes matnlari bo'yicha Edge da 16 amal guruhi PASS (`.audit/action-browser-20260930-165521/browser-1790769475004/result.json`). Gallery/settings uchun 2 zarur avtomatik regressiya PASS (`.audit/actions-6649fac6986d`). UI ko'rsatmalari yaxshilandi, PRODUCT_ADMIN_GUIDE.md va CSV namuna qo'shildi. Haqiqiy biznes mahsuloti/surati yetishmagan; tekshiruv sintetik nusxada. Joriy tafsilot REVIEW_REPORT.md boshida.

Faqat mavjud hisoblar va rollar, alohida baza nusxalari ishlatildi. Yangi hisob yaratish muvaffaqiyatli bajarilmadi: foydalanuvchi bu ishni taqiqlagan. Uning server vakolati salbiy so'rov bilan tekshirildi. Quyidagi dalillar barcha xato kombinatsiyalari brauzerda bosilganini anglatmaydi.

Dalil belgilari:
- **A**: `python -B tools/test_panel_audit.py`, 24/24 PASS (11 audit + 9 commerce + 4 Click); `.audit/actions-b1d3190d1e9a`.
- **B**: haqiqiy Edge/CDP, `.audit/action-browser-20260930-162035/browser-1790767662979/result.json`, 20 amal guruhi PASS.
- **C**: shu fixture ichida `browser-1790767955308/result.json`, 6 qo'shimcha amal guruhi PASS.
- **D**: 39efcf3 dagi REVIEW_REPORT to'liq brauzer xarid/operator/ombor oqimi; bu safar qayta bosilmadi.
- **P**: `browser-1790767302610/result.json`, haqiqiy Edge service worker/offline testi.

| Panel / forma / amal | Serverdagi dalil | Avtomatik | Brauzer |
|---|---|---|---|
| Kirish, rol navigatsiyasi, chiqish | server.py current_user, require_permission | A: mavjud besh rol, CSRF, sessiya bekori | B: rollar bilan kirish/chiqish |
| Mahsulot qidirish/SKU filtri, sahifalash, yaratish, tahrir, manba/tavsif, arxiv/tiklash | admin_catalog.py, server.py save_admin_product | A: narx, atribut, arxiv, tarix | B,C: forma/tugmalar; arxivdan tiklash |
| Kategoriya yaratish, ota kategoriya, nom/faollik; xususiyat yaratish, scope/tur/majburiylik | admin_catalog.py; commerce.validate_live_attributes | A: meros, validatsiya, faol variantni buzadigan o'zgarish rollback | B: ota/bola, choice/number, nom/arxiv/tiklash |
| Variant/SKU yaratish, narx/atribut tahriri, faollik/arxiv | admin_catalog.py; commerce.py | A: SKU, atribut, stok va narx | B,C: yaratish/tahrir/arxiv |
| Rasm yuklash, preview, tasdiqni olish, tartib/asosiy rasm | admin_catalog.py; product_images | A: 2 sintetik surat, dalilsiz tasdiq rad, replay barqaror; katalog/detail/savat mos | B: 2 upload, dalil bilan tasdiq, tartib, asosiy, takror, tasdiqni olish |
| Import preview, xato ko'rsatish, confirm | admin_catalog.py | A: rollback/replay; katta Unicode CSV | B: xato va to'g'ri preview, confirm |
| Operator statuslari, bekor, naqd to'lov, refund | server.py change_order_status; admin_workflow.py | A: har status va replay, to'lov/karantin/refund, rol matritsasi | D: tasdiqlashdan yetkazishgacha, cash, qisman refund, bekor |
| Ombor kirim/tuzatish, rezerv/jo'natish, qaytarish | admin_workflow.py; commerce.py | A: parallel bir kalit, stale, rollback, karantin, takror; fizik/rezerv SQL | B: kirim/tuzatish; D: jo'natish/qaytarish |
| Hisob qidiruv/sahifalash, mavjud rol/faollik; yangi hisob | server.py save_staff_user | A: blok/tiklash, rol/tiklash, oxirgi superadmin, begona create rad | B,C: mavjud hisob blok/tiklash, rol/tiklash; yangi hisob yaratish bajarilmadi |
| Audit filtri, CSV; hisobot davri va sotilmagan filtri | server.py admin_audit; admin_reports.py | A: CSV formula himoyasi; SQL bilan dona/qoldiq/rezerv/qaytish/sof tushum | B,C: audit va davr filtr tugmalari, CSV brauzer fetch, sotilmagan |
| Sozlamalar matnlari, siyosat sahifalari | admin_settings.py; server.py prepare_page | A: versiya, escape, Unicode chegarasi, Click/14 kun matni saqlanishi | B: saqlash va uch siyosat sahifasi |

Hisob/audit/ombor ro'yxatlarining har bir mumkin bo'lgan sahifa raqami va har bir status/rol kombinatsiyasi brauzerda alohida bosilmadi. Ularning server cheklovlari A va avvalgi admin testlari bilan qoplangan; mahsulot sahifalash tugmasi B da bosildi. Ruxsat etilgan yangi hisob yaratish bu auditda ataylab bajarilmadi. Mavjud bo'lmagan kategoriya xususiyatini o'chirish kabi amallar yaratilmagan.

## Tuzatilgan xatolar

1. Operator `view=warehouse` orqali ombor yozuv formalarini ko'rardi; endi UI rolga mos (server yozuvni avval ham rad etgan).
2. Kategoriya nomi yangilanganda katalogda eski matn qolardi; endi joriy kategoriya nomi olinadi.
3. Asosiy rasmni qayta tanlash tartib raqamlarini oshirardi; endi tartib deterministik, oldin/keyin auditga yoziladi.
4. Rasm mosligi/huquqi uchun dalil talab qilinmasdi; endi dalil, tasdiqlagan shaxs va vaqt saqlanadi, mahalliy fayl mavjudligi tekshiriladi. Eski tasdiqlar avtomatik qayta tasdiqlanmaydi.
5. Tasdiqlangan e'lon/yetkazish matnidagi Click yoki 14 kun iboralari legacy filtrda yo'qolardi; sozlangan matn saqlanadi.
6. Unicode sozlamalar/CSV uchun HTTP form chegarasi e'lon qilingan kontent limitidan kichik edi; transport chegarasi tuzatildi, biznes limit saqlandi.
7. Oldin paid, keyin pending payment bo'lsa yangi Click prepare o'tardi; endi barcha payment yozuvlari tekshiriladi. Parallel complete faqat bir paid event yozadi.
8. Majburiy xususiyat qo'shish yoki kategoriya almashtirish faol SKUlarni yaroqsiz qilishi mumkin edi; endi tranzaksiya rad etiladi.

## PWA va tashqi bloklar

P: 39efcf3 ning ota commitidagi v5 worker haqiqiy brauzerga o'rnatildi, joriy v6 ga yangilandi. Eski HAO keshi o'chdi, begona test keshi saqlandi. Proxy ulanishi uzilganda admin/profil/buyurtma umumiy offline sahifasiga tushdi; shaxsiy yo'l keshda 0. Manifest xatosiz olindi. **PWA o'rnatish bloklangan**: o'rnatilgan Edge CDP `PWA.install` metodini qo'llamaydi; OS darajasida o'rnatish bajarilgan deb belgilanmaydi.

Suratlar uchun PHOTO_INVENTORY.md, Click uchun CLICK_READINESS.md, biznes ma'lumotlari uchun BUSINESS_REQUIREMENTS.md qaralsin. Haqiqiy surat/huquq, merchant qabul va biznes qarorlari test orqali yaratilmaydi.
