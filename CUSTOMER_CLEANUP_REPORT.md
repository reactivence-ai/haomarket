> 2026-10-09: [New actual LAN acceptance](LAN_THREE_FIXES_REPORT.md). The earlier empty-hero blocker below is resolved for local preview.

# Xaridor ko‘rinishi — 2026-10-09

**Amaldagi LAN:** http://192.168.19.100:63473/

**Muhim ochiq band:** asosiy assortimentda bannerning tekshirilgan surat talabiga javob beradigan mahsulot hozir **0 ta**. Demo mahsulot bilan beshlik to‘ldirilmadi. Shior, banner shakli va “Mahsulotni ko‘rish” matni saqlanadi; mos slayd yo‘qligida tugma katalogga olib boradi. Ommaviy assortimentning haqiqiy ikki aylanish qabuli **surat kutilmoqda**, PASS emas.

## Sabab va tuzatishlar

| Muammo | Sabab / dalil | Natija |
|---|---|---|
| FINAL/DEMO oddiy katalogda | `presentation.visible()` sinov belgisini `demo_preview_ids` orqali chetlab o‘tgan; LAN proksi aynan shu preview serverga ulangan | **PASS:** oddiy assortiment va test kolleksiyasi qat’iy ajratildi. Bosh sahifa, katalog/qidiruv, tavsiya, kategoriya filtri/hisoblagichi va hero bir xil sinov qoidasiga tayanadi |
| Keyingi avtomatik testlar katalogga chiqishi | Yangi brauzer mahsulotlari uchun doimiy aniq-ID qaydi yetishmagan | **PASS:** harness ish boshidagi IDlarni oladi; yakunda, muvaffaqiyatsiz yugurishda ham, yaratilgan mahsulot/kategoriya IDlarini bazaga bog‘langan sidecarga yozadi. Shu chegaradagi avtomatik brauzer yugurishlar uchun; boshqa tashqi importlar o‘z manba tasnifini talab qiladi |
| Hero o‘zgarmagandek ko‘rinishi | Oldingi beshlik **250,249,248,247,246**, barchasining rasm SHA256 boshi **20bd9c91e6**. IDlar turli, surat bir xil | **PASS — sabab:** slayd o‘tishi bir xil foto sabab ko‘rinmas edi. Sinovlarni chiqarish tuzatildi. **Asosiy assortiment aylanishi BLOKLANGAN:** mos surat0 |
| Takroriy kartalar | Bir xil rasmli avtomatik nusxalar; qo‘shimcha201–216 seed yozuvlarida bir kategoriya surati to‘rtta mahsulotga ishlatilgan | **PASS:** seed manbasi `server.seed_market_expansion` va ombor `initial_stock/catalog_expansion` bilan aniqlandi. Faqat takroriy ID renderi deduplikatsiya qilinadi; o‘xshash nom/suratli haqiqiy mahsulotlar birlashtirilmaydi |
| Home/catalog kartalari farqi | Ikki alohida shablon, rasmsiz karta126px, boshqalari nisbatli edi | **PASS:** bitta `storefront.card`, umumiy3:4 rasm maydoni, contain, teng nom qatori va pastga tekislangan44px amallar. Birinchi ko‘rikda aniqlangan yangi CSS404 va mobil yurakcha bo‘shlig‘i ham tuzatilib qayta sinaldi |
| Yumshoq paypoq #22 | DBdagi eski storage manzili mavjud mahalliy `01KZWWRZXX1BRSXQ0B5BE7A57C.png` ga mos; tasdiqlangan product_images yozuvi yo‘q edi | **PASS:** aynan o‘sha fayl ko‘rildi va preview sidecar orqali bog‘landi; karta/mahsulot/savatda chiqadi. Fayl almashtirilmadi, confirmed belgisi o‘zgarmadi. Admin formasida “Surat kerak” va huquq/moslikni tekshirish qaydi bor |

[48 ta sinov yozuvining ID, nom, kategoriya, manba va dalil inventari](CUSTOMER_TEST_INVENTORY.md). Ajratilgan guruhlar:201–216 seed;217–223 va226–242 oldingi browser/demo fixture;243–244 STAGES;245–250 FINAL. **224 atbey va225 butsa saqlandi**, sinov deb nomiga qarab belgilanmadi. Hech qanday mahsulot/kategoriya o‘chirilmadi.

Joriy oddiy assortiment:23 faol mahsulot,20 mavjud rasm LAN orqali HTTP200. Qolganlari: **1 Klassik oq ko‘ylak,23 Sinov premium hudisi,225 butsa**. #23 uchun yaratilish auditi/manbasi yetarli emas; nomidagi “Sinov” so‘zi bilan avtomatik yashirilmadi. Eski kartalardagi ko‘p arxiv rasmlarida `demo provenance, rights not approved` qaydi bor: ko‘rinishi tiklangan bo‘lsa ham haqiqiy banner reklamasi uchun tasdiq deb hisoblanmadi. #22 ham yangi huquq tasdig‘i olmadi.

Alohida sinov kolleksiyasi: http://192.168.19.100:63473/katalog?collection=tests

## Amalda bajarilgan tekshiruvlar

Fixture: `.audit/action-browser-20261008-160951/`; quyidagi dalillar uning ichida.

- **PASS, aynan LAN:** `browser-1791534461283/result.json` —360/390/640/768/1280px, bosh sahifa/katalog/paypoq; rasm maydoni nisbati, gorizontal chiqish yo‘qligi, bir sahifada takroriy ID yo‘qligi, sinov IDlari chiqmasligi. Qidiruvdagi FINAL synthetic va DEMO7 bo‘sh; test kolleksiyasida saqlangan.
- **PASS, aynan LAN:** shu yugurishda har besh kenglikda kartadan mahsulotga o‘tish, haqiqiy select orqali #43 variant tanlash, savatga qo‘shish. Hisoblagich ketma-ket1,2,3,4,5; mahsulot savatda saqlangan. Sevimlilar formasi va ro‘yxatda qayta ochish tekshirildi. JS exception0.
- **PASS, alohida amal:** `browser-1791534535690/result.json` — variantsiz201 uchun faqat ochiq sinov kolleksiyasida bevosita savat;225 qoldiqsiz kartasida disabled amal; mavjud operator bilan22 rasm ogohlantirishi. Oddiy katalogga201 qaytarilmadi.
- **PASS, faqat JS mexanizmi:** `browser-1791534302486/result.json` — LANdan yuklangan `product-hero.js`, bazaga yozilmagan nazorat DOM namunasi.1280 va390px da har biri5 slayd×2 to‘liq5 soniyalik aylanish;11 holat namunasi, ID/rasm/havola mosligi, rasmlar yuklanishi. **Bu oddiy assortimentning beshlik qabuli emas.** JS o‘zgartirilmadi; hover/fokus/reduced-motion pauza qoidalari saqlangan.
- **PASS:**16 tegishli avtomatik test —9 presentation,4 yangi cleanup/provenance/card,3 banner. Sana bo‘yicha beshlik, tahrir sanasi ta’sir qilmasligi, nofaol/mos bo‘lmagan suratni chiqarish, test chegarasi va ID deduplikatsiyasi. Banner evidence `.audit/actions-058272059d5e`.
- **TEKSHIRILMAGAN:** jismoniy telefon; yangi foydalanuvchi skrinshotlari bilan bevosita taqqoslash (uchta rasm ochiladigan attachment sifatida mavjud emas); asosiy assortimentdagi haqiqiy besh mos surat bilan aylanish.

Oldingi oraliq brauzer FAILlar yashirilmagan: yangi CSS ruxsat ro‘yxatiga qo‘shilmagani tuzatildi; testning “217dan katta hamma ID test” taxmini224/225ni saqlash uchun tuzatildi; forma javobini kutish va majburiy variantni tanlash harnessda aniqlandi. Yuqorida faqat yakuniy o‘tgan yugurishlar qayd etilgan.

## Server, kesh va saqlash

LAN ko‘prigi192.168.19.100:63473 →127.0.0.1:56514 → `.audit/action-browser-20261008-160951/haomarket.db`. Shu server qayta ishga tushirildi; boshqa loyiha/serverlar to‘xtatilmadi. Stop skripti uchun yangi PID `phone-run.json` ga yozildi. Firewall oldingi Private/LocalSubnet qoidasi bo‘lib qoldi; Click0/0.

HTML `no-store`; yangi karta CSS `?v=3`; hero JS kontent hashli URL bilan yuklanadi. LAN HTTP brauzerida service-worker controllerfalse, shuning uchun eski SW bu holatning sababi emas. Oddiy sahifa yangilanishi yangi HTML/CSSni oladi.

Zaxira `before-customer-1791533750/`: code.zip, DB, presentation.json. `customer-preservation.json`: mahsulot/kategoriya/variant/rasm/hisob/buyurtma jadvallari zaxira bilan teng; faqat nusxadagi sinov sessiyasi/sevimlilar/savat amallari bajarildi. Asl DB, oldingi manba nusxa va89 eski rasm hash tekshiruvi PASS. Yangi hisob/rol va yangi rasm yo‘q. Namuna suratlar haqiqiy sotuv fotosi deb tasdiqlanmadi.

## Qolganlari

1. Bannerga mos asosiy mahsulotlar uchun rasmning mosligi va foydalanish huquqini mas’ul tasdiqlashi kerak. So‘ng oxirgi5 haqiqiy mahsulotning real ikki aylanishi va tugma bosish qabuli qayta bajariladi.
2. Surat kutilayotgan asosiy mahsulotlar admin orqali to‘ldiriladi. Paypoqning arxiv fayli ko‘rinadi, lekin savdo/huquq tasdig‘i avtomatik berilmadi.
3. Haqiqiy telefon qabuli foydalanuvchi natijasini kutmoqda. Oldingi PWA HTTPS/OS install, biznes va provider ochiq bandlari saqlangan; Click rivojlantirilmadi.

[Desktop/mobil ekranlar](CUSTOMER_CLEANUP_GALLERY.html). O‘zgargan kod: presentation.py, banner_selection.py, home_products.py, home_restore.py, storefront.py, server.py, catalog_wizard.py, assets/product-cards.css; test harness/provenance va tegishli testlar. Holat hujjatlari yangilandi; `.env`, DB, LOGIN va rasmlar Gitga kiritilmaydi.

Final catalog-only evidence: `browser-1791534890337` (5 widths, 44px controls, PASS).
