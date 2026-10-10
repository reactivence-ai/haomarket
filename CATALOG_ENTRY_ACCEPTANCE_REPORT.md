# Mahsulot kartalari va operator qabuli — 2026-10-10

Boshlang‘ich commit: af32ae0. FINAL_STATUS, IMPLEMENTATION_PLAN, STAGES_REPORT va oldingi katalog/surat hisobotlari joriy kod bilan solishtirildi. Bosh sahifa, banner, karusel, HAO + MARKET, CSS va Click o‘zgartirilmadi.

## Muhit va chegaralar

- Amaldagi namoyish: http://192.168.19.100:63473/ → origin http://127.0.0.1:56514/ → `.audit/action-browser-20261008-160951/haomarket.db`.
- Yozuvli qabul: http://127.0.0.1:58659/ → yangi `.audit/action-browser-20261010-090539/haomarket.db` nusxasi. Mavjud hisoblar ko‘chirildi, yangi admin/rol yaratilmagan; parollar almashtirilmagan.
- Katalog mahsulotlari LAN orqali faqat o‘qildi; barcha forma yozuvlari yangi nusxada. Tuzatishdan oldin kod zaxirasi, restartda baza zaxirasi olindi. Amaldagi review server PID26116 bilan qayta ishga tushdi; phone stop-helper yangilandi.
- Asl baza, avvalgi review baza va 89 original surat uchun preservation tekshiruvi PASS (`tools/verify_cash_preservation.py .audit/action-browser-20261008-143736`). Click ikkala serverda o‘chiq. Bu haqiqiy telefon yoki production qabuli emas.

## Natijalar

| Band | Holat va dalil |
|---|---|
| Asosiy assortiment | PASS: 23 faol mahsulot, ID1–20,22,23,225. Har mahsulot URLi LAN orqali HTTP200. 21 mavjud arxiv/namuna rasmi ochiladi, #23/#225 placeholder; placeholder haqiqiy surat deb hisoblanmadi. |
| Karta → mahsulot → variant → savat | PASS: yangi nusxada 23 katalog havolasi haqiqiy bosildi; qoldiqli 22 mahsulotdan bittadan savatga qo‘shildi, hisoblagich22. #225 stock0, xarid cheklangan. `browser-1791605388774/result.json`; console errors0. |
| Admin kategoriya/xususiyat | PASS: kategoriya42, Material umumiy majburiy va O‘lcham variant majburiy; operator formasida paydo bo‘ldi. |
| Operator yaratish/tahrirlash | PASS: #251 “DEMO Moviy futbolka - karta qabuli”, qayta ochib tavsif tahriri saqlandi. MXIK/shtrix-kod bo‘sh; haqiqiy qiymat o‘ylab topilmadi. |
| Ikki surat, asosiy va tartib | PASS: ikki turli mavjud litsenziyali reference rakurs yuklandi; ikkinchisi asosiy qilindi, birinchisi qaytarildi. Rasm ID50/51; confirmed=0 saqlandi. Manba/muallif/litsenziya DBda. Namuna haqiqiy sotilayotgan mahsulot deb tasdiqlanmagan. |
| Variant/narx/qoldiq | PASS: M/SKU ACCEPT-251-M=25000, L/SKU ACCEPT-251-L=30000 so‘m. Mavjud omborchi har variantga5 kirim qildi, rezerv0. Operatorning bevosita ombor kirimi403. |
| Xatoli qiymatlar | PASS: takroriy SKU va noto‘g‘ri MXIK forma ichida, qiymatlar saqlanadi. Buzilgan rasm avval formani yo‘qotgan; tuzatishdan keyin422, tartib7 va manba qaydi saqlanadi, DB rasmi/tartibi o‘zgarmaydi. Faylni qayta tanlash kerakligi tushuntiriladi. |
| Xaridor galereya/savat | PASS: #251 karta rasmi asosiy suratga mos, 2 thumbnail, ikkinchi surat tanlash, modal ochish/yopish, M×2 →50000 so‘m, badge2. Stock5/rezerv0: savatning o‘zi rezerv qilmaydi. |
| Ajratish va vakolat | PASS: #251/kategoriya42 aniq yaratilish manbasi va ID bilan nusxa presentation manifestiga yozildi. Oddiy katalogda yo‘q, faqat collection=tests. Admin mahsulot yaratishi403; operator kategoriya yaratishi va qoldiq kirimi403. |
| Desktop/mobil | PASS: Edge brauzerida1280/390px karta, operator forma, suratlar, variantlar, mahsulot, savat skrinshotlari. Jismoniy telefon TEKSHIRILMAGAN. |
| Haqiqiy kontent | MA’LUMOT KUTILMOQDA: [yagona ID/nomli ro‘yxat](CATALOG_MISSING_MATERIALS.md). Hech bir mahsulot yashirilmadi/o‘chirilmadi. |

Brauzer dalillari `.audit/action-browser-20261010-090539/` ichida. `browser-1791605288195` birinchi harness selektori xatosi (kategoriya qayta yaratilmagan); `browser-1791605355940` haqiqiy buzilgan rasm/formani yo‘qotish xatosi; `browser-1791605455048` tuzatishdan keyingi PASS. Resumable `catalog-flow.json` barcha bosqich va yakuniy DB snapshotini birlashtiradi. Har bosqichning dalili saqlangan; avvalgi xato yugurishlar PASS deb qayta yozilmadi.

## Tuzatish va regressiya

Sabab: rasm endpointidagi ValueError umumiy xatolik sahifasiga chiqardi; kategoriya/variantdagidek formani qayta render qilish yo‘li yo‘q edi. `admin_catalog.py` media xatosini mahsulot formasiga qaytaradi; `catalog_wizard.py` yuborilgan tartib/manba/checkboxlarni xavfsiz escaped ko‘rsatadi. Eski rasm va tasdiq DBda saqlanadi.

- `python -B tools/test_media_form.py`: 2/2 PASS; noto‘g‘ri replacement, XSS escaping, DB o‘zgarmasligi, warehouse403; mavjud upload/confirmation regressiyasi.
- `tools` ichida `python -B -m unittest test_stages.Stages.test_variant_error_retains_values_and_database`: 1/1 PASS. Dastlab rootdan noto‘g‘ri import yo‘li bilan chaqirish testni yuklamadi; to‘g‘ri tools katalogidan qayta bajarildi.
- Brauzer ikkita yakuniy tekshiruvda JS errors0. API unit-testlari brauzer formasi daliliga almashtirilmadi.
- Buyurtma/to‘lov/PWA/Click sinovlari bu o‘zgarishga aloqasiz bo‘lgani uchun qayta bajarilmadi. Oldingi ochiq production, sessiya, haqiqiy telefon, biznes va provider bandlari saqlanadi.

O‘zgargan fayllar: `admin_catalog.py`, `catalog_wizard.py`, `tools/test_commerce.py`, `tools/test_media_form.py`, `tools/test_browser.mjs`, `tools/browser_catalog_acceptance.mjs`, `tools/browser_assortment_cards.mjs`, ushbu hisobot, materiallar ro‘yxati, galereya, FINAL_STATUS va IMPLEMENTATION_PLAN.

## Tekshirish havolalari

- Namoyish: http://192.168.19.100:63473/katalog
- Alohida sinov kolleksiyasi: http://127.0.0.1:58659/katalog?collection=tests
- Sinov mahsuloti: http://127.0.0.1:58659/mahsulot/mahsulot-0694f1d9d0db7c32-251
- Mavjud hisob bilan kirish: http://127.0.0.1:58659/kirish
- Admin kategoriya: http://127.0.0.1:58659/admin/categories
- Operator: http://127.0.0.1:58659/admin/products?edit=251
- Omborchi: http://127.0.0.1:58659/admin?view=warehouse
- [Desktop/mobil dalillar](CATALOG_ENTRY_GALLERY.html).
