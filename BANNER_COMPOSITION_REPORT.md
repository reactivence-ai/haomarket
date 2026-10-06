# Bosh banner kompozitsiyasi

2026-10-06. Sinov: **http://127.0.0.1:51747/**.

[20 ta ekran dalili va video](BANNER_COMPOSITION_GALLERY.html) · [Rasm manbalari, litsenziya va promptlar](BANNER_COMPOSITION_ASSETS.md).

## Bajarildi

Oldingi CSS rasmni banner kengligining 52% qismida `contain` bilan ko‘rsatgan; tor fotosurat atrofida katta qora maydon qolgan. Endi alohida landscape/portrait banner kompozitsiyalari `<picture>` orqali tanlanadi, rasm butun bannerni `object-fit: cover` bilan qoplaydi. Har rasm uchun desktop/mobil `object-position` saqlash qo‘llab-quvvatlanadi; tanlangan kadrlarda desktop markaz, mobil yuqori markaz mos keldi.

Chap tarafdagi desktop va pastki mobil gradient matn o‘qilishini saqlaydi. Menyu, lime rang, shior, yumaloq banner va kategoriya karuseli saqlangan. Nom, narx yoki o‘tkazish boshqaruvlari qo‘shilmadi. 360px da kubiklarning cheti kesilishi banner balandligini moslash bilan tuzatildi; shior mahsulot pastki qismidan ajratildi. Kategoriya kartalari CTAni yopmaydi.

Banner tartibi **242 → 241 → 240 → 239 → 238**. Oldingi yaratilgan sana/ID bo‘yicha beshlik qoidasi o‘zgarmadi. Alohida rasm tanlash bazaga yozmaydi; asosiy mahsulot surati almashtirilsa, unga bog‘langan eski kompozitsiya avtomatik qo‘llanmaydi. Demo preview ruxsatisiz bu AI kompozitsiyalar ishlatilmaydi.

**Muhim:** banner fonlari built-in imagegen bilan mavjud litsenziyali namuna fotosuratlardan tayyorlangan AI tahrirlardir. Har slaydda kichik “AI kompozitsiyali sinov namunasi” belgisi bor. Haqiqiy inventar fotosi sifatida tasdiqlanmadi. Galereyadagi asl suratlar o‘zgarmadi.

## Tekshiruvlar

- Edge brauzerida 5 slayd × 360/390/675/1280px: rasm yuklandi, banner maydoni qoplandi, shior/CTA banner ichida, CTA usti ochiq, gorizontal chiqish yo‘q. Barcha slaydlarning kesilishi, bo‘shliqlari va matn ko‘rinishi skrinshotlarda alohida ko‘rildi.
- 1280 va390px da har slayddagi CTA haqiqiy bosish orqali ayni mahsulot sahifasini ochdi: jami10 bosish. To‘rtta o‘lchamda20 havola mosligi tekshirildi.
- Aylanish: **1280 va390px da har birida ikki to‘liq real aylanish PASS**. Har5 soniyalik almashishda kuzatilgan indekslar `0,1,2,3,4,0,1,2,3,4,0`. Yakuniy dalil `.audit/action-browser-20261006-135812/browser-1791282207058/result.json`:20 ekran tekshiruvi, ikki autoplay sinovi, JavaScript exception yo‘q, passed=true. Video haqiqiy CDP screencast kadrlaridan vaqt tamg‘alari bilan yig‘ildi; alohida4x nusxa tezlashtirilgan deb belgilangan.
- Avtomatik regressiya: `tools.test_presentation`, `tools.test_home_products`, `tools.test_photo_storefront` — **15 PASS**; `tools/test_banner_selection.py` — **3 PASS**. Jami18. Demo chegarasi, asosiy rasmga bog‘liqlik, noto‘g‘ri CSS pozitsiyasi va immutable beshlik tekshirildi.
- Reduced-motion CSS/JS qoidalari saqlangan. Statik skrinshotlar reduced-motion yoqilgan holatda, slaydlarni klaviatura bilan tanlab olingan. Yangi alohida uzun reduced-motion qabul sinovi bajarilmadi.
- Oraliq yozuv diskdagi joy yetishmasligi (`ENOSPC`) bilan to‘xtadi. Shu urinishlarning vaqtinchalik brauzer profillari tozalandi; bazalar va skrinshot/video dalillari o‘chirilmadi.

## Saqlanish dalillari

Zaxira: `.audit/banner-composition-backup-1791281219/`. Sinov bazasining27 jadvali zaxira bilan bir xil; mahsulot sanasi/narxi/surati, hisoblar, variant/qoldiq, buyurtma/to‘lov yozuvlari saqlandi. Asl bazaning14 jadvali va avvalgi51197 nusxaning27 jadvali oldingi zaxiralar bilan bir xil. Faqat51747 sinov serveri qayta ishga tushirildi. Runtime baza yo‘li `.audit/action-browser-20261006-135812/haomarket.db`; Click bayroqlari **0/0**. Admin hisoblari/rollari, admin amallari va to‘lov konfiguratsiyasi o‘zgartirilmadi.

## O‘zgargan fayllar

`assets/home-restored.css`, `home_products.py`, `banner_selection.py`, `presentation.py`, `tools/test_presentation.py`, `tools/test_browser.mjs`, yangi `tools/browser_banner_composition.mjs`; ushbu hisobot, asset manbalari, galereya va `FINAL_STATUS.md`. Lokal ignored qo‘shimchalar:10 banner PNG va ayni sinov bazasining `presentation.json` xaritasi.

## Tekshirilmadi / ma’lumot kutilmoqda

Jismoniy telefon sinovi bajarilmadi. Texnoo skrinshotlari ushbu muhitda mavjud bo‘lmagani uchun bevosita yonma-yon vizual taqqoslash bajarilmadi; foydalanuvchining yozma kompozitsiya talablari qo‘llandi. Ommaviy saytga AI demo aktivlar ko‘chirilmadi. Haqiqiy SKU uchun tasdiqlangan keng desktop/mobil banner suratlari kerak; bu namuna fonlar ularning o‘rniga tasdiq emas. 239 kastryulkaning ikkinchi haqiqiy rakursi va oldingi production/PWA/biznes/provider qabul bandlari ochiq qoladi.
