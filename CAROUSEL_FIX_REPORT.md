# Karusel pauzasi va eski JS keshi — 2026-10-06

URL: http://127.0.0.1:61460/

## Qayta hosil qilingan sabab

Eski «karusel tekshirildi» hisobotiga tayanmasdan, yangi Edge profilida joriy sahifa tekshirildi. `.audit/action-browser-20261006-012021/browser-1791267541155/result.json` dalili:

- JS HTTP 200, ishga tushgan, 5 original + 5 nusxa karta. Desktop scroll qadami 304px. Dastlab avtomatik yurish 64 → 368px bo‘lgan.
- O‘ng tugma bosilgach 672px. Sichqoncha tashqariga chiqarildi; hover=false, reduced-motion=false, sahifa ochiq. **10,5 soniyadan keyin ham 672px**: fokus tugmada qolgan. `carousel.contains(document.activeElement)` avtomatik taymerga cheksiz taqiq bo‘lgan. Oldingi sinov tugmadan keyin avtomatik qaytishni tekshirmagan.
- Console/runtime xatosi qayd etilmadi. Eski JS javobi `Cache-Control: public, max-age=86400`; keyingi ochishda `fromDiskCache=true`, `fromServiceWorker=false`. Demak disk keshi ham eski kodni saqlash xavfiga ega. Bu aynan foydalanuvchining ochiq brauzer sessiyasi tekshirildi degani emas: muammo alohida Edge profilida qayta hosil qilindi.
- Amaldagi `sw.js` v6 faqat ruxsat etilgan ommaviy resurslarni keshlaydi; `home-restored.js` bu ro‘yxatda yo‘q. HTML network-first; queryli JS service worker tomonidan ushlanmaydi.

## Tuzatish

- Sichqoncha/touchdan qolgan fokus pauzani abadiy saqlamaydi. Klaviaturadagi ko‘rinadigan fokus, hover, faol surish, reduced-motion, yashirin sahifa yoki foydalanuvchi tanlagan «to‘xtatish» pauzasi alohida hisoblanadi.
- Boshqaruv tugashi/hoverdan chiqish bilan bitta 5000ms taymer qayta o‘rnatiladi. Touch uchun sintetik mouseenter doimiy hover qilib qoldirmaydi; pointerup/cancel ishlanadi. Oldinga/orqaga uzluksiz tasma saqlandi. Qadam haqiqiy kartalarning offset farqidan olinadi.
- `home_restore.py` JS mazmunidan SHA-256 versiya chiqaradi: `/assets/home-restored.js?v=...`. JS javobi `no-cache`. Kod o‘zgarsa oddiy sahifa yangilash yangi manzilni oladi; barcha keshlarni o‘chirish yoki service worker himoyalarini o‘zgartirish talab qilinmaydi.
- Banner, ranglar, CSS, karta ko‘rinishi, adminlar va Click sozlamalariga tegilmadi.

## Qabul dalili

Yangi Edge/CDP yurishi: `.audit/action-browser-20261006-012021/browser-1791267724679/result.json` — **PASS**, console/runtime xatosi **0**. Eski JS disk keshi va `hao-public-v6` service worker saqlangan oldingi diagnostika profili qayta ishlatildi. Oddiy `Page.reload`, keshni o‘chirmasdan: yangi `?v=6d9ddd1842a6` HTTP 200, disk=false, worker=false; sahifa esa service worker nazoratida. Worker keshida karusel JS yo‘q.

| Tekshiruv | Amalda kuzatilgan natija |
|---|---|
| Desktop 1280px, ikki aylanish | 64 → 368 → 672 → 976 → 1280 → 64 → 368 → 672 → 976 → 1280 → 64; qadam 304px |
| Tor ekran 390px, ikki aylanish | 12 → 284 → 556 → 828 → 1100 → 12 → 284 → 556 → 828 → 1100 → 12; qadam 272px |
| O‘ng/chap tugma → sichqoncha tashqarida | Ikkala ekranda fokusni qo‘lda olib tashlamasdan avtomatik siljish qaytdi |
| Hover | 5,3 soniya qimirlamadi, tashqariga chiqilgach qayta siljidi; ikkala ekran |
| Haqiqiy CDP touchStart/move/end | Qo‘lda surildi va qo‘yib yuborilgach avtomatik siljish qaytdi |
| Reduced-motion | Avtomatik harakat to‘xtadi; tugma ishladi; sozlama olib tashlangach avtomatik siljish qaytdi |

Taymer sun’iy tezlashtirilmadi: desktop/tor ekran har biri 10 × 5,15 soniya kuzatildi. So‘ng pauza/qaytish amallari tekshirildi. Jismoniy telefon sinovi bajarilmadi; brauzerdagi tor viewport va touch emulyatsiyasi ishlatildi.

[Ekran yozuvini ochish](CAROUSEL_RECORDING.html): haqiqiy brauzerning **170,7 soniyalik** 348 kadrli screencast manbasi, real vaqt MP4 hamda **4× tezlashtirilgan qisqa nusxa**. Videodagi harakat sahifadan yozilgan; animatsiya qayta yasalmagan. Manbalar shu browser katalogidagi `frames.json`, `carousel-real-time.mp4` va `carousel-review-4x.mp4`.

## Saqlanish va fayllar

Zaxira: `.audit/carousel-backup-1791267534/` (kod va review.db). Namoyish bazasining 26 jadvali va asl bazaning 14 jadvalidagi barcha qatorlar zaxiralar bilan teng. Faqat 61460 sinov serveri qayta ishga tushirildi; mavjud hisob/parollar saqlandi. Ikkala Click bayrog‘i 0.

Ilova fayllari: `assets/home-restored.js`, `home_restore.py`, `server.py` (faqat shu JS cache headeri). Tekshiruv vositalari: `tools/browser_carousel.mjs`, `tools/test_browser.mjs`, `tools/encode_carousel_recording.py`.
