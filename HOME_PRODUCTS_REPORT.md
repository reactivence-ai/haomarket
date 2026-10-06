# Bosh sahifa: mahsulot banneri va asosiy assortiment

2026-10-06. Ish `final-catalog-20261006` worktree ichida, boshlang‘ich commit `038187f` ustida bajarildi. Eski dizayn, menyu va kategoriya karuselining resurslari saqlandi.

## Ochish

- Bosh sahifa: http://127.0.0.1:64211/
- Asosiy katalog: http://127.0.0.1:64211/katalog
- Sinov kolleksiyasi: http://127.0.0.1:64211/katalog?collection=tests
- Yozuvli qabul uchun alohida nusxa: http://127.0.0.1:53679/
- [Desktop/mobil suratlar va ekran yozuvi](HOME_PRODUCTS_SCREENSHOTS.html)
- [Suratlar: ID, nom, baza va render yo‘li](HOME_PRODUCT_PHOTOS.md)

64211 bazasi: `.audit/action-browser-20261006-113741/haomarket.db`; 53679 bazasi: `.audit/action-browser-20261006-120601/haomarket.db`. Bu URLlar lokal kompyuter uchun. Admin hisoblari va rollar yaratilmagan, parollar almashtirilmagan. Asl baza hamda 59305 dagi ommaviy serverga tegilmagan.

## Tuzatilgan sabablar

1. 64211 nusxasida oldingi bazaga aniq bog‘langan `presentation.json` yo‘q edi. Shu sabab oldingi sinov filtri va arxiv rasmlari ishlamagan. Endi bosh sahifa va katalog bir xil `presentation.visible()` qoidasidan foydalanadi: mavjud audit/manba/surat dalili va aniq fixture IDlari. Launcher yaroqli manifestni nusxaga mos yo‘l bilan olib o‘tadi. Nomga qarab mahsulot o‘chirilmaydi.
2. Doimiy futbolkali banner o‘rnida faol, asosiy assortimentdagi mavjud suratli mahsulotlar chiqadi. Har slayd joriy nom, variantlardan hisoblangan narx, aynan shu mahsulot rasmi va sahifa havolasiga ega. Arxiv demo surati alohida belgilangan; haqiqiy tovar yoki huquq tasdig‘i emas.
3. Oddiy mahsulotning ichki `Standart / Asosiy` varianti ham tanlov deb hisoblanayotgan edi. Endi bitta shunday variant savatga bevosita qo‘shiladi. Haqiqiy variant ma’lumoti yoki bir nechta variant bo‘lsa, mahsulot sahifasiga olib boradi. Qoldiq bo‘lmasa xarid tugmasi o‘chiq; serverning mavjud qoldiq/faollik tekshiruvlari saqlangan.
4. Touch ishlatilganda avvalgi mouse-hover pauzasi qolishi mumkin edi. Touch boshlanishida eski hover holati tozalanadi; sichqoncha qayta harakatlanganda pauza tiklanadi. Pointer chiqishi yoki surish tugashidan so‘ng 5 soniyalik taymer qaytadi. Klaviatura fokusi, alohida pauza, yashirin tab va reduced-motion hisobga olinadi.
5. Yo‘q rasm fayli ommaviy mahsulotda singan rasmga aylantirilmaydi; galereyadan ham yo‘q fayl chiqarib tashlanadi. Bosh sahifa/katalogdagi suratsiz karta ixcham “Surat tayyorlanmoqda” belgisiga ega. Mavjud fayl yoki bazadagi rasm yo‘llari o‘zgartirilmagan.
6. 768 px da kichik bosish maydonlari topildi; bosh sahifa menyusi va yangi boshqaruvlar kamida 44 px qilindi. JS va CSS URLlari fayl mazmuni bo‘yicha versiyalanadi. Service worker queryli yangi aktivlarni ushlab qolmaydi; HTML tarmoqdan olinadi.

## Bajarildi va tekshirildi

| Band | Dalil / holat |
|---|---|
| 320/360/390/430/768/1280 px | Edge brauzeri: 19 slaydning har biri uchun matn/surat/boshqaruv ustma-ust emas, gorizontal chiqish yo‘q. 12 ta asosiy sahifa surati. |
| Tugmalar, surish va pauzadan qaytish | Edge: oldingi/keyingi, indikator, mobil touch, hover pauza/qaytish, reduced-motion va Home klavishi — PASS. |
| Har 5 soniyada ikki to‘liq aylanish | Yakuniy Edge yozuvi — PASS. 1280 va 390 px da har biri `0→1→…→18→0→1→…→18→0`: 19 slayd, ikkitadan to‘liq aylanish. Console/runtime xatolari yo‘q. |
| Mahsulot yaratish va surat yuklash | Faqat 53679 nusxasida mavjud operator/omborchi/xaridor hisoblari. Mahsulot 238, variant 104, kategoriya 20. Haqiqiy tovar fotosi emas: o‘zimiz yaratgan, sinov ekani yozilgan tasvir. |
| Banner/karta/katalog/mahsulot/savat mosligi | Yangi rasmli mahsulot chiqdi; nom, 25 000 → 31 000 so‘m va asosiy surat tahrirlangach yangilandi. Galereya va savat shu rasmni ko‘rsatdi. |
| Xarid amallari | Sevimlilar tugmasi, oddiy mahsulotni kartadan savatga qo‘shish, keyin “Katta” variantiga o‘tkazib mahsulot → variant → savat oqimi brauzerda o‘tdi. |
| Faollik | 238 arxivlangach banner, kartalar va oddiy katalogdan yo‘qoldi. Yozuv va fayllar saqlandi. |
| Test yozuvlarini saqlash | 64211 da 17 test mahsuloti: 217–223 va 226–235. Yozuvli nusxadagi qabul yozuvlari 236–238 ham aniq ID bilan test sifatida belgilandi; 238 arxiv. |
| Avtomatik regressiya | 5 yangi home testi + 2 presentation testi + 6 mavjud final-catalog testi — 13 PASS. Bitta/nol slaydda boshqaruv yo‘qligi, escaping, oddiy/haqiqiy variant, qoldiqsiz karta, yo‘q rasm, nomsiz dalilli filtr va nusxa bog‘lanishi tekshirildi. |
| Asl ma’lumotlar | Asl bazadagi 14 jadval va 64211 dagi 26 jadval qatorlari zaxira bilan aynan teng. Yozuvli nusxada mavjud `users` qatorlari ham teng. |
| Click | Ikkala ishchi sinov jarayonida `HAO_CLICK_ENABLED=0`, `HAO_CLICK_HOSTED_ENABLED=0`. Click kodi/sozlamalari o‘zgartirilmagan; to‘lov yuborilmagan. |

Yozuvli brauzer dalili: `.audit/action-browser-20261006-120601/browser-1791271346798/result.json` — PASS, 25 viewport tekshiruvi / 10 surat. Mahsulot yaratish va yuklash avvalgi davomli urinishlarda bajarilgan; diagnostik muvaffaqiyatsiz urinishlar saqlangan. Yakuniy davom ettirish mavjud 238 yozuvi bilan bajarildi. Hisob yaratilmadi, buyurtma yoki to‘lov yuborilmadi.

Qisqa interaksiya dalili: `.audit/action-browser-20261006-113741/browser-1791271488128/result.json` — PASS. Unda avtomatik ikki aylanish qayta bajarilmagan (`laps=[]`); bu dalil ikki aylanish o‘rnini bosmaydi.

Yakuniy ikki aylanish/tugma/touch/reduced-motion/klaviatura dalili: `.audit/action-browser-20261006-113741/browser-1791271556910/result.json` — PASS. 968 haqiqiy brauzer kadri: 420 soniyalik real vaqt yozuvi va 105 soniyalik 4x ko‘rish nusxasi shu papkada; video ochilib, mobil kadr ham ko‘rildi. `.audit/action-browser-20261006-113741/browser-1791271915454/result.json` — ixcham katalog/mahsulot placeholderi, alohida pauza/boshlash va yana 10 viewport / 4 surat — PASS. Galereyada jami 26 ta desktop/mobil surat bor.

Zaxira va saqlanish dalili: `.audit/hero-backup-1791270348/`, `preservation.json`, `photo-chain.json`. Serverni yangilashlar oldidan launcher alohida `before-upgrade-*.db` nusxalari oldi.

## Ma’lumot kutilmoqda / tekshirilmadi

- Asosiy 39 faol mahsulotning birortasi uchun haqiqiy tovar fotosi va foydalanish huquqi bu vazifada tasdiqlanmadi. 19 tasi aniq eski ID/nom/yo‘lga mos arxiv demo; qolgan 20 tasiga mos surat kerak. Boshqa tovar yoki kategoriya rasmi qayta biriktirilmagan.
- Operator tomonidan haqiqiy tovarning egasi bergan surat bilan qabul qilish uchun o‘sha surat va huquq dalili kerak. Lokal grafik yuklash testi bu tashqi ma’lumotni almashtirmaydi.
- Jismoniy telefon ishlatilmadi. Mobil natijalar Edge viewport va touch emulyatsiyasi.
- Production, sessiya/monitoring, haqiqiy tariflar/savdo shartlari, PWA o‘rnatish va Click provider qabuli bo‘yicha oldingi ochiq bandlar saqlanadi. Bu vazifa ularni yopmaydi.

## O‘zgargan fayllar

`home_products.py`, `home_restore.py`, `presentation.py`, `commerce.py`, `storefront.py`, `server.py`; `assets/product-hero.js`, `assets/home-restored.css`, `assets/customer-restored.css`; `tools/prepare_presentation.py`, `tools/start_action_review.py`, `tools/test_browser.mjs`, `tools/browser_hero.mjs`, `tools/browser_hero_product.mjs`, `tools/test_home_products.py`; ushbu hisobot, surat inventari/galereyasi va `FINAL_STATUS.md`.
