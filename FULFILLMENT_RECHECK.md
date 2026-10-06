# Mahsulotdan yetkazishgacha qayta qabul — 2026-10-06

Boshlang‘ich commit: `d03046f`. Umumiy dizayn va karusel saqlandi. Avval FINAL_STATUS.md, IMPLEMENTATION_PLAN.md va mavjud brauzer/avtomatik testlar ko‘rib chiqildi. Tarixiy PASS natijalar ushbu yurishning yangi dalili deb hisoblanmadi.

Sinov URL: http://127.0.0.1:64211/

Baza: `.audit/action-browser-20261006-113741/haomarket.db`, mavjud 61460 namoyish bazasining yangi nusxasi. Boshlang‘ich zaxira shu papkadagi `baseline.db`; tuzatishdan oldingi kod `.audit/fulfillment-code-backup-1791269048/` da. Asl baza va ommaviy saytga migratsiya/yozuv yuborilmadi. Yangi admin/rol yaratilmadi, parollar almashtirilmadi; vakolat sinovidan keyin mavjud operator roli tiklandi. Click ikkala flag 0; tashqi to‘lov yuborilmadi.

## Topilgan va tuzatilgan xato

**Savatdagi miqdorni qo‘lda yozish serverga yuborilmas edi.** Eski JS faqat `+ / −` tugmalariga ulangan. Brauzer diagnostikasi `browser-1791269012958/result.json`: maydonga klaviaturada `3` yozildi, qayta ochilganda serverdagi qiymat `1` bo‘lib qoldi.

`change` hodisasi mavjud miqdor yangilash funksiyasiga ulandi. Server tasdiqlagan qiymat saqlanadi, xatoda avvalgi qiymatga qaytiladi. Maydon raqamli qilindi. Xaridor sahifalarida JS mazmuniy hash bilan yuklanadi; eski browser/SW keshi yangi tuzatishni yashirmaydi. Dizayn CSSi va buyurtma narxi hisoblash mantiqi o‘zgarmadi.

Tuzatishdan keyin `browser-1791269113777/result.json` **PASS**: haqiqiy klaviatura kiritishi `3 → serverda 3 → yangilashdan keyin 3`; qoldiqdan ortiq miqdor rad etildi. Mobil/desktop savat suratlari shu katalogda. Barcha browser kataloglari yuqoridagi yangi fixture ichida.

Ikkinchi ko‘rinish xatosi: checkoutda saqlangan manzil qismlari ` ? ` bilan ajratilardi. ` · ` ga tuzatildi. Faqat o‘zgargan savat/checkoutni qayta ko‘rish: `browser-1791269314469/result.json` **PASS**, mobil/desktop suratlari va manzil ajratgichi uchun DOM tekshiruvi. Qolgan dizayn o‘zgarmadi.

## Avtomatik tekshiruvlar

**14 ta test PASS**, hammasi alohida nusxalarda mavjud hisoblar bilan; yangi admin yaratilmagan:

- PanelAudit: 7 test — yozish vakolatlari/CSRF, media dalili/tartibi/takroriy so‘rov, kategoriya merosi/arxiv, status/to‘lov/qaytarish/SQL hisoboti, mavjud hisob vakolati/oxirgi superadmin, parallel kirim va faol variantni buzuvchi sxemani rad etish. Dalil `.audit/actions-e614fd4993a1`.
- DeliveryTests: 5 test — server summasi/tarif snapshoti/soxta summa, tarif va savat o‘zgarishi, hudud/huquq, eskirgan/takroriy tasdiq va parallel yuborishda bir buyurtma. Dalil `.audit/actions-e100745fc471`.
- Yangi test: tarif olingach qoldiq kamayganda checkout 409; buyurtma, status tarixi va rezerv qisman yozilmaydi. Dalil `.audit/actions-b56778b5db0a`.
- Public registratsiyada yuborilgan `role=superadmin` rad etilib, faqat customer yaratilishi. Dalil `.audit/actions-00ca36d7a9cd`.

## Brauzerda amalda bajarildi

`browser-1791269159285/result.json` **PASS**: Edge/CDP, **120 viewport tekshiruvi**, **46 ekran surati**, **20 read-only baza checkpointi**, rolga taqiqlangan **6 endpoint so‘rovi** rad etildi; qo‘shimcha eski sessiya sinovi 403. Bu jismoniy telefon emas.

| Bosqich | Natija va dalil |
|---|---|
| Kategoriya admini | Asosiy kategoriya 15 va ichki kategoriya 16 yaratildi/tahrirlandi. Brend, O‘lcham, Rang qo‘shildi; Brend nomi tahrirlanib saqlandi. Takroriy Brend tushunarli forma xabari bilan rad etildi, qiymat saqlandi. Meros maydonlari operator formasida ochildi. |
| Operator mahsuloti | Mahsulot **235**, variant **101**, SKU **FINAL-235**, narx **25 000 so‘m**. Tavsif tahriri/reload, majburiy Brendni bo‘sh qoldirib nashrga chiqarishni rad etish, 2 sun’iy surat yuklash va dalil, variant 42/qora, katalog/mahsulot/savat mosligi. Shtrix-kod maydoniga sintetik `TEST-235` saqlandi — bu haqiqiy shtrix-kod emas. MXIK bo‘sh. Arxiv/qayta nashr tarix, rasm va qoldiqni saqladi. |
| Ombor kirimi | Mavjud omborchi 4 dona kirim qildi. Operatorning to‘g‘ridan-to‘g‘ri qoldiq o‘zgartirishi 403. |
| Xaridor | Mavjud tasdiqlangan hisob bilan kirish, variant, galereya/zoom/touch, savat `+ / −`, manzil va buyurtma. Manzilsiz so‘rov 422, qoldiqdan ortiq savat 409. Soxta `total=1`/`delivery_fee=1` e’tiborga olinmadi. Takroriy tasdiq ikkinchi buyurtma/rezerv yaratmadi. |
| Buyurtma operatori | **#27 / HAO-2691974737** yangi navbatda ko‘rindi, aniq mavjud omborchiga yuborildi. Bitta topshiriq va xaridorda «Yig‘ilyapti». |
| Ombor jarayoni | Qadoqlandi → Jo‘natildi → Yetkazildi; har biri alohida xaridor profilida tekshirildi. Bir xil statusni qayta yuborish 409. Tarix: `new → warehouse → packing → shipped → delivered`. |
| Hisob-kitob | 25 000 + 17 000 = **42 000 so‘m**. Rezerv 1; jo‘natishda qoldiq 4 → 3, rezerv 1 → 0. Yetkazilgach to‘lov **cash_on_delivery**, «Naqd to‘lov kutilmoqda»; `paid` emas. |
| Qaytarish/bekor | #27 dan 1 dona sotuvga qaytarildi: qoldiq 3 → 4. Aynan bir xil qaytarish so‘rovi takrorlanganda yana qo‘shilmadi. **#28 / HAO-2692726B83** rezervi 1 bo‘lgan yangi buyurtma xaridor tomonidan bekor qilindi: qoldiq 4, rezerv 0; tarixi `new → cancelled`. |
| Superadmin | Auditda topshirish va huquq o‘zgarishi ko‘rildi. Mavjud operator vaqtincha warehouse roliga o‘tkazildi; avvalgi sessiyadan mahsulot amali 403. Operator roli qayta tiklandi. Audit oldingi/yangi rolni saqladi. |

Hisobot SQL bilan solishtirildi: variant 101 — qoldiq **4**, rezerv **0**, jo‘natilgan **1**, qaytgan **1**, bekor **1**, to‘langan sotuv **0**, haqiqiy tushum **0**. Dalil: fixture ichidagi `preservation-and-ledger.json`.

[46 asosiy va 4 yakuniy ekran surati](FULFILLMENT_SCREENSHOTS.html).

### Saqlanish tasdig‘i

Asl baza va 61460 namoyish bazasining barcha jadvallari zaxira bilan bir xil. Yangi nusxada avvaldan mavjud users/products/variants/orders/items/categories qatorlari saqlandi. Ikki brauzer yurishining registratsiya tekshiruvi **faqat nusxada 2 ta customer** yaratdi; admin hisobi yaratilmagan. Birinchi yurish yetkazish/qaytarishgacha yetdi, sinov kodi qaytarishning qayta so‘rovida sababni o‘zgartirib yuborgani uchun 409 oldi; bu to‘g‘ri himoya edi. Test bir xil payloadni qayta yuborishga tuzatildi va yakuniy to‘liq yurish PASS. Shu diagnostikadagi mahsulot 234/buyurtma 26 ham faqat nusxada saqlandi.

### Bevosita havolalar

- Katalog: http://127.0.0.1:64211/katalog
- Mahsulot: http://127.0.0.1:64211/mahsulot/mahsulot-bac44ae29abb3568-235
- Yetkazilgan buyurtma: http://127.0.0.1:64211/buyurtma/HAO-2691974737
- Bekor qilingan buyurtma: http://127.0.0.1:64211/buyurtma/HAO-2692726B83
- Mavjud adminlar kirishi: http://127.0.0.1:64211/kirish?next=/admin

Buyurtma sahifalari tegishli mavjud hisob bilan kirishni talab qiladi. Login ma’lumotlari faqat yangi fixture ichidagi lokal ADMIN_LOGIN.txt/LOGIN.txt da; hisobotga yoki Gitga kiritilmagan.

## Ma’lumot kutilmoqda / tekshirilmadi

- Registratsiya brauzerda alohida test xaridorini yaratdi, ammo **SMTP o‘chiq**, email tasdiqlash xati jo‘natilmadi. Email yuborish/tasdiqlash va yangi hisob bilan to‘liq kirish tashqi sozlama qabuli sifatida ochiq. Qolgan xarid oqimi mavjud tasdiqlangan xaridor bilan bajarildi. Bu SMTP muvaffaqiyatli ishladi degani emas.
- Yangi mahsulot va suratlar faqat sun’iy sinov materiallari. Haqiqiy assortiment/surat huquqi, MXIK, shtrix-kod va biznes tariflari tasdiqlanmadi. MXIK bo‘sh qoldirildi; taxminiy kod yaratilmagan.
- Yetkazish usuli va 17 000 so‘mlik tarif faqat nusxadagi test qiymati; haqiqiy taklif emas.
- Jismoniy telefon, PWA o‘rnatish, production server/sessiya/yuk/monitoring hamda Click/fiskal/provider bandlari ushbu topshiriqda yopilmadi. Oldingi ochiq biznes va qaytarish shartlari saqlanadi.

## O‘zgargan fayllar

Ilova: `assets/original/app.js`, `server.py` (savat raqam maydoni va xaridor JS versiyasi). Sinovlar: `tools/browser_cart.mjs`, `tools/browser_fulfillment.mjs`, `tools/browser_final.mjs`, `tools/test_browser.mjs`, `tools/test_fulfillment.py`. Hujjatlar: shu hisobot, ekran dalillari va FINAL_STATUS.md.
