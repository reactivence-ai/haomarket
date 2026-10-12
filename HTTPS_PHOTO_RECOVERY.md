# HTTPS mahsulot rasmlari — 2026-10-12

## Sabab va amaldagi server

Git boshlanishida toza, HEAD `3d4d0fa`; undan keyingi rasm tuzatish commiti yo‘q edi. `haomarket.uz` → mavjud Cloudflare tunnel PID14832 → Waitress59305/PID5464 → `.audit/final-work/.audit/https-review/haomarket.db`. Bu oldindan tayyorlangan alohida sinov nusxasi. Ilova runtime fayllari `3d4d0fa` qabulidagi SHA256 bilan bir xil (`photo-recovery-final.json`).

**Sabab faylning topilmasligi yoki taxminiy kesh emas:** HTTPS nusxaga DB ko‘chirilgan, ammo shu DBga tegishli `presentation.json` rasm/provenance ma’lumotlari ko‘chirilmagan. Joriy sidecarda faqat `database` qatori bor edi. `presentation.media()` mahsulot IDsi va original DB yo‘liga mos yozuv topmagani uchun eski demo suratlarni tasdiqlangan deb hisoblamasdan placeholderga o‘tkazgan. Sinov IDlarini saqlovchi sidecar ham yo‘qligi sabab #251 (`DEMO Moviy futbolka - karta qabuli`) oddiy vitrinaga chiqqan; DBdan aniqlanadigan boshqa test yozuvlari hali filtrlangan.

`.audit/final-work` ROOT noto‘g‘ri hisoblanmagan: 21 mavjud rasm fayli shu worktree ichida topildi. Manba sidecardagi original DB yo‘li, ID va mavjud SHA256 dalillari mos. Brauzer tanlagan21 HTTPS responsive rasmning baytlari shu worktree fayllariga aynan teng. `HTTP200` bilan cheklanilmadi: naturalWidth/currentSrc va haqiqiy skrinlar ham tekshirildi.

## Amalga oshirilgan tuzatish

Mavjud `.audit/action-browser-20261010-090539/presentation.json` dalillari joriy nusxaga qaytarildi. Faqat uning `database` bog‘lanishi yangi nusxaga moslashtirildi. Avvalgi sidecar timestamp bilan zaxiralandi. Manba/tasdiq/litsenziya qaydlari saqlandi. Hech bir mahsulot, kategoriya yoki rasmning DBdagi tasdiq holati o‘zgarmadi; original suratlar almashtirilmadi.

Qayta qo‘llash vositasi:

```powershell
.\.venv\Scripts\python.exe -B tools/restore_presentation.py .audit/action-browser-20261010-090539 .audit/https-review
```

Vosita faqat `.audit` ichidagi mavjud bazalar bilan ishlaydi, ID/name/image/created_at mosligini va fayl hashini tekshiradi; qarama-qarshi dalilni ko‘r-ko‘rona almashtirmaydi. DBlarni read-only ochadi. Nusxa tayyorlashda bazaga bog‘langan sidecar ham saqlanishi kerak; boshqa bazaning sidecarini avtomatik tanlash mumkin emas.

**Tiklangan mahsulotlar:** #1–#20 va #22 (21ta). Jumladan #17 Minimalistik bel sumkasi, #18 Klassik charm kamar, #9 Bolalar sport kostyumi, #13 Nafas oluvchi sport futbolkasi, #14 Elastik yugurish losini, #15 Uniseks sport kostyumi, #16 Yengil shamolpo‘sh, #22 Yumshoq paypoq. To‘liq ID/nom/src/srcset/currentSrc ro‘yxati quyidagi browser resultda.

Bu mavjud mahsulotga bog‘langan namoyish rasmlarini qaytarishdir; ular haqiqiy sotilayotgan tovar yoki litsenziyasi tasdiqlangan surat sifatida qayta belgilanmadi.

## Amalda tekshirilgan

| Tekshiruv | Natija/dalil |
|---|---|
| Tashqi katalog1280/390 | PASS:23 asosiy ID bir martadan;21 rasm naturalWidth>0, placeholder emas, src/srcset/currentSrc qayd etildi. #23/#225 rasmsiz holati saqlangan. |
| Mahsulot va savat | PASS: #17/#18/#15 suratlari haqiqatan sumka/kamar/sport kostyumi ekanligi skrinlarda ko‘rildi; variant → savat tugmalari bajarildi; uchala mahsulot surati savatda1280/390 da mos. Buyurtma yaratilmagan. |
| Bosh sahifa kartalari | PASS:12 ko‘rsatilgan mahsulot rasmi yuklandi,1280/390 skrinlari; test mahsuloti yo‘q. |
| Test kolleksiyasi | PASS: #251 oddiy katalogda yo‘q, `/katalog?collection=tests`da saqlangan. Aniq mavjud test/provenance IDlari ishlatildi, nom bo‘yicha o‘chirish bo‘lmadi. |
| HTTPS fayllari | PASS: brauzer currentSrc bo‘yicha21 HTTP200 va lokal bayt/hash mosligi. |
| Helper regressiyasi | PASS:3 test — qayta bajarish/idempotent va DB o‘zgarmasligi, boshqa mahsulotga bog‘lanishni rad etish, o‘zgargan rasm hashini rad etish. Windowsda DB handle yopilishi ham tuzatildi. |
| Asl ma’lumotlar | PASS: preservation — asl/manba DB va89 rasm o‘zgarmagan. HTTPS bazasidagi catalog_products/product_images/categories ham oldingi backupga aynan teng. |
| Haqiqiy telefon | OCHIQ: foydalanuvchi qayta tekshirib tasdiqlamaguncha PASS emas.390px — Edge emulyatsiyasi. |

Asosiy browser dalili: `.audit/https-review/browser-1791795109761/` — `result.json`, `browser-errors.json` (bo‘sh), `catalog-{ID}-{1280,390}.png`, `product-{17,18,15}-{1280,390}.png`, `cart-{1280,390}.png`.

Bosh sahifa qo‘shimcha dalili: `.audit/https-review/browser-1791795236470/` — `home-{1280,390}.png`, `home-cards-{1280,390}.png`, `result.json`. Browser `passed` belgisi yuqoridagi aniq assertlarga tegishli, quyidagi hero masalasi PASS emas.

## Hali ochiq — yashirilmagan

- **Bosh hero:0 slayd, qora fon.** `banner_selection.eligible` arxiv namoyish suratini faqat `presentation.local_preview()` (loopback) muhitida qabul qiladi; tashqi domen bunday muhit emas. Asosiy assortimentda ushbu qoidaga mos tasdiqlangan banner surati yo‘q. Tasdiqlanmagan suratni ommaviy reklama sifatida ko‘rsatish himoyasi o‘chirilmadi. Tegishli sotuv/foto tasdig‘i yoki alohida tashqi namoyish siyosati zarur; bu band tugallangan emas.
- #23 **Sinov premium hudisi** — mavjud yo‘l oq ko‘ylakka tegishli, hudiga mos emas; boshqa mahsulot rasmini biriktirmadik. #225 **butsa** — mos surat yo‘q. Ikkalasi oddiy assortimentdagi mavjud yozuv sifatida saqlandi; nomida “Sinov” borligi uchun yashirilmadi. Shu mahsulotlarning haqiqiy suratlari kerak.
- Suratlarning savdo/litsenziya tasdig‘i avtomatik berilmadi. Click0/0, provider ishi tanaffusda. Umumiy dizayn va adminlar o‘zgarmadi.

## Qo‘llanish va yakuniy holat

Ilova kodi o‘zgarmadi; runtime hali `3d4d0fa`. Sidecar har so‘rovda o‘qiladi, shuning uchun server restarti kerak bo‘lmadi. HTTPSdagi haqiqiy rasmlar tuzatish aynan ishlayotgan serverga yetganini tasdiqlaydi. Yangi lokal commit vosita/test/hisobotlarni saqlaydi, maxfiy yoki ignored fixture fayllarini emas. Server5464 va tunnel14832 ishlayotgan holatda qoldirildi.

Tekshirish URLlari: https://haomarket.uz/ , https://haomarket.uz/katalog , https://haomarket.uz/savat . Mahsulotlarning aniq yo‘llari browser resultda. Kesh aybdor degan da’vo yo‘q; eski sahifani oddiy yangilash yangi server renderini oladi.
