# Qolgan tekshiruvlar — 2026-10-08

Boshlang‘ich commitlar: `929ab32`, `43abec9`. Oldingi bajarilgan ishlar [STAGES_REPORT.md](STAGES_REPORT.md) da saqlanadi. Ushbu hisobot u yerdagi naqd to‘lov, sessiya va PWA ochiq bandlarini yangilaydi; production qabuli o‘rnini bosmaydi.

## Muhit va chegaralar

Sinov sayti: http://127.0.0.1:63472/

Kirish: http://127.0.0.1:63472/kirish

Operator: http://127.0.0.1:63472/admin?view=operator

Omborchi: http://127.0.0.1:63472/admin?view=warehouse

Superadmin: http://127.0.0.1:63472/admin/users

Hisobot: http://127.0.0.1:63472/admin/reports?product_id=250

Audit: http://127.0.0.1:63472/admin/audit

Sinov buyurtmasi #40: http://127.0.0.1:63472/buyurtma/HAO-452809CC08

Alohida baza: `.audit/action-browser-20261008-143736/haomarket.db`. Manba 55600 nusxasi o‘zgarmadi. Yangi server faqat loopback uchun; ommaga chiqarilmadi. Mavjud hisoblar lokal LOGIN fayllaridan ishlatildi; yangi hisob/rol yaratilmagan. Parollar yoki tokenlar bu hisobotga kiritilmadi. Click runtime ikkala bayroq 0; haqiqiy pul/to‘lov provayderi ishlatilmadi.

`before-acceptance.db` va har restart oldidagi `before-upgrade-*.db` zaxiralari saqlangan. `preservation.json`: asl baza va manba nusxa barcha jadvallari teng; testdagi users to‘liq tiklangan; 89 eski rasm SHA orqali teng; SQLite integrity OK.

## Natijalar

| Band | Holat | Dalil / chegara |
|---|---|---|
| Yetkazish to‘lovni tasdiqlamasligi | PASS | #39 va #40 haqiqiy Edge formalarida yetkazildi; cash_on_delivery, payment event 0 |
| Vakolatli naqd pul tasdig‘i | PASS | Operator haqiqiy tugmasi; #40 uchun paid 50 000 so‘m, bitta event/audit |
| Ikki bosish va takroriy cash so‘rovi | PASS | Ketma-ket ikki pointer bosishi; o‘sha kalit bilan replay dublikat yaratmadi, boshqa kalit bilan takror 409 |
| Huquqsiz cash/refund | PASS | Omborchi sessiyasidan to‘g‘ridan-to‘g‘ri endpoint so‘rovlari 403; server tekshiruvi |
| Tovar qaytarish ≠ pul qaytarish | PASS | Omborchi 1 donani qaytardi, operator alohida refund qildi; tovar qaytishi o‘zi pul eventini yozmadi |
| Qisman/to‘liq refund, rezerv va qoldiq | PASS | #40: 2×25 000; 25 000+25 000 refund. Boshlanish stock3/reserved0, jo‘natilgach1/0, 1 dona restockdan keyin2/0, ikkinchi dona karantin, yakun2/0 |
| Takroriy return/refund | PASS | O‘sha kalitli replay event/qoldiqni takrorlamadi; boshqa kalitli qayta refund 409 |
| Tushum va audit = baza | PASS | #40: paid50 000/refund50 000/net0; 1 cash+2 refund auditi. #250 jami: paid100 000, refund100 000, net0, eski to‘lanmagan42 000 (yetkazish haqi bilan) |
| Rol o‘zgarishi eski/yangi sessiyada | PASS | Operator→omborchi real forma; eski sessiya403, yangi sessiyada mahsulot amali403; rol tiklangach eski sessiya ham403, yangi kirish ishladi |
| Hisobni bloklash va tiklash | PASS | Superadmin formasi; eski sessiya403, yangi login rad; users barcha ustunlari zaxira bilan teng tiklandi |
| Oxirgi faol superadmin | PASS | Bloklash haqiqiy forma orqali rad; rolni tushirish server409; yagona faol superadmin saqlandi |
| PWA manifest/installability | PASS | Edge154: manifest olindi, getInstallabilityErrors=[]; bu OS install dalili emas |
| Haqiqiy offline va maxfiy kesh | PASS | Sinov proxy tarmog‘i uzildi va brauzer offline qilindi. Profil/savat/checkout/buyurtma/admin/products/users: 7/7 umumiy offline sahifa; private cache0, online no-store7/7 |
| Eski worker → yangi | PASS | Alohida origin, haqiqiy eski v5 worker → joriy v6; eski HAO keshi ketdi, begona test keshi saqlandi; qayta online katalog ishladi |
| 360/390/768/1280 xarid amallari | PASS | Har kenglikda katalog→galereya→variant→savat+miqdor→manzil+tarif quote25 000. Kengliklar uchun alohida yangi buyurtma yuborilmadi; to‘liq buyurtma yuqoridagi #39/#40 da |
| PWA OS o‘rnatish/qayta ochish | TEKSHIRILMAGAN | Ushbu Edge CDP PWA.install buyrug‘ini qo‘llamadi; oddiy brauzer/OS qabuli kerak |
| Jismoniy telefon | TEKSHIRILMAGAN | Ekranlar Edge emulyatsiyasi; qurilma sinovi deb hisoblanmaydi |
| Noldan katta yetkazish haqini refund qilish | TEKSHIRILMAGAN | Bu qabulda sun’iy tarif0; tovar summasi refundi sinaldi. Yetkazish haqi bo‘yicha biznes qarori kerak, avtomatik to‘liq qaytarish deb da’vo qilinmaydi |

## Tuzatilgan xatolar

1. **FAIL → PASS:** qisman refunddan keyin xaridor sahifasida faqat “To‘langan” ko‘rinib, qaytarilgan summa ajralmasdi. Endi “Qisman pul qaytarilgan”, qaytarilgan va qolgan to‘lov chiqadi. Ichki paid/refunded hisob qoidasi o‘zgarmadi. To‘lov tarixi o‘zbekchalashtirildi.
2. **FAIL → PASS:** bir soniyadagi status o‘tishlari faqat vaqt bo‘yicha saralangani uchun Jo‘natildi Yetkazildidan oldin ko‘rinardi. ID ikkilamchi tartib sifatida qo‘shildi; brauzerda Yetkazildi→Jo‘natildi→Qadoqlandi→Yig‘ilyapti→Yangi tasdiqlandi.

Umumiy dizayn, banner, rasmlar, admin vazifalari, to‘lov/ombor hisob algoritmi o‘zgarmadi. Avvalgi harness urinishlaridan birida xato sahifa sarlavhasi taxmini, mobil ketma-ket sinovda esa mavjud 10 POST/min himoyasi sabab 429 bo‘ldi. Harness haqiqiy javob/aria-busy tugashini kutishga va rate limitni hurmat qilishga tuzatildi; ilova himoyasi pasaytirilmadi. Yakuniy yugurishlar PASS, JS exception0.

## Dalillar va regressiya

Barcha quyidagi browser kataloglari `.audit/action-browser-20261008-143736/` ichida; `result.json`, `browser-errors.json` va PNGlar lokal saqlangan. [Tanlangan desktop/mobil ekranlar](REMAINING_ACCEPTANCE_GALLERY.html).

- `browser-1791452796193`: #40 real cash/return/refund oqimi, 36 ekran.
- `browser-1791452630902`: sessiya/rol/bloklash/oxirgi superadmin, 6 ekran.
- `browser-1791452682753`: PWA/offline/cache/upgrade, 8 ekran.
- `browser-1791453202173`: to‘rt kenglikdagi interaktiv xarid va DB/hisobot tengligi, 24 ekran.
- `browser-1791453586249`: yakuniy status tartibi/refund/hisobot qayta ko‘rigi, 12 ekran. Bu yugurish read-only sahifa qabuli; yangi buyurtma yaratmadi.
- `.audit/actions-99a5ce65de91`, `.audit/actions-f1e48ee1433b`: vakolatlar/navigatsiya, cash/return/report SQL, hisob bloklash/oxirgi admin, huquq va rol o‘zgarishining eski sessiyaga ta’siri — **5 regressiya testi PASS**.
- `.audit/actions-b8eef206ff8c`: yangi cash UI/status tartibi/partial/full/refund retry/stock testi — **1 test PASS**. Jami **6 noyob avtomatik test**; oldingi 31 test bu bosqichda to‘liq takrorlanmadi.

O‘zgargan fayllar: `server.py`; `tools/test_browser.mjs`; yangi `tools/browser_cash.mjs`, `browser_cash_review.mjs`, `browser_sessions.mjs`, `browser_pwa_acceptance.mjs`, `cash_snapshot.py`, `test_cash_acceptance.py`, `verify_cash_preservation.py`; ushbu hisobot/galereya, `FINAL_STATUS.md`, `IMPLEMENTATION_PLAN.md`, `PWA_ACCEPTANCE.md`. DB, LOGIN, `.env`, screenshotlar Gitga qo‘shilmaydi.

## Qolgan ishlar

- OS darajasida PWA o‘rnatish va qayta ochish; haqiqiy telefon qabuli: [PWA_ACCEPTANCE.md](PWA_ACCEPTANCE.md).
- Production xizmatini ishga tushirish, HTTPS/proxy/cookie/sessiya va SMTP qabulini alohida muhitda bajarish. Ushbu mahalliy PASS ularni yopmaydi.
- Yetkazish haqining qaytarilishi, tasdiqlangan yetkazish hududi/tarifi/muddati, qaytarish va savdo shartlari, savdo rekvizitlari — biznes ma’lumoti kutilmoqda.
- Haqiqiy assortiment surat/hujjat/MXIK/sertifikatlari; #239 aynan shu kastryulkaning ikkinchi rakursi; namuna suratlari haqiqiy SKU deb tasdiqlanmagan.
- Click/fiskal provider qabul sinovlari ochiq. Clickni davom ettirish talabi kelmaguncha 0/0; maxfiy kalitlar yangi chat/hisobotga kiritilmaydi. Oldingi ochilgan kalitlarni almashtirish talabi saqlanadi.
- Bannerning uzoq aylanishi va Uzum bilan bevosita vizual taqqoslash bu bosqichda qayta bajarilmagan; dizayn o‘zgarmadi.
