# Bosh sahifa dizaynini tiklash — 2026-10-06

Joriy karusel tuzatishi: [fokus/kesh sababini qayta hosil qilish va yangi qabul dalili](CAROUSEL_FIX_REPORT.md), [haqiqiy ekran yozuvi](CAROUSEL_RECORDING.html). Oldingi test tugma bosilgandan keyingi avtomatik davom etishni qamramagan; bu kamchilik yangi tekshiruvda tuzatildi.

Keyingi bosqich: [xaridor sahifalari, avtomatik karusel va suratlar bo‘yicha joriy hisobot](CUSTOMER_RESTORE_REPORT.md). Quyidagi qo‘lda boshqariladigan karusel va faqat bosh sahifaga tegishli ko‘lam oldingi bosqich dalilidir.

URL: http://127.0.0.1:61460/

Manba: mavjud `index.html` / `restored/1.html`, `assets/original/app.css`, eski qora futbolka banneri va kategoriya rasmlari. Foydalanuvchi tilga olgan yangi skrinshot/video fayli bu sessiyada ko‘rinmadi; ular bilan bevosita/pikselma-piksel solishtirish bajarilmadi. HTMLdagi aynan «Uslubingiz. Yangi kayfiyat.» dizayni qaytarildi.

## Bajarildi

- Oq yumaloq menyu, HAOMARKET belgisi, qidiruv/ikonkalar, eski shrift/ranglar va katta banner.
- Banner tagidagi rasmli kategoriya karuseli; kategoriya havolalari joriy katalogning nomli filtriga mos. Sonlar bazadan hisoblanadi.
- Katta 4:5 rasmli kartalar: desktop 4, mobil 2 ustun. Kartalar joriy faol mahsulotlarning nom/narx/tasdiqlangan media natijasidan yaratiladi; variant tanlash joriy mahsulot sahifasida.
- Banner va kategoriya rasmlari bezak resurslari; mahsulotlarga yozilmadi yoki avtomatik tasdiqlanmadi. Haqiqiy surat yo‘q kartalarda mavjud neytral/sinov tasviri saqlanadi.
- «Bepul yetkazish», «14 kun qaytarish», «Click orqali to‘lov», tekshirilmagan mavsum/populyarlik va’dalari qaytarilmadi.
- Eski karusel `pointerdown`da pointer capture qilib link bosilishini yutardi. Faqat bosh sahifaga xos arrow/keyboard karuseli bilan almashtirildi; native touch scroll saqlandi. Qolgan sahifalarning JS/CSSi o‘zgarmadi.

## Tekshirilgan

Edge/CDP: `.audit/action-browser-20261006-012021/browser-1791264571620/result.json` PASS. Bosh sahifa va kartalar bo‘limi × 320/360/390/768/1280 = **10 ko‘rinish tekshiruvi**. Mobil menyu, qidiruv, karusel oldinga tugmasi va kategoriya linki brauzerda bosildi. Bu jismoniy telefon testi emas.

- [Kompyuter: banner/menyu](.audit/action-browser-20261006-012021/browser-1791264571620/home-restored-1280.png)
- [Telefon: banner/menyu](.audit/action-browser-20261006-012021/browser-1791264571620/home-restored-390.png)
- [Kompyuter: mahsulot kartalari](.audit/action-browser-20261006-012021/browser-1791264571620/home-products-1280.png)
- [Telefon: mahsulot kartalari](.audit/action-browser-20261006-012021/browser-1791264571620/home-products-390.png)

Qo‘shimcha: `/`, `/index.html`, yangi CSS/JS, `/katalog`, `/savat` — HTTP 200; katalog yangi home CSSni yuklamaydi; server renderidagi mavjud savat soni 7 bilan tekshirildi. Boshqa buyurtma/admin/PWA testlari o‘zgarmagani uchun qayta bajarilmadi. Eski to‘liq oqim harnessidagi home assertion yangi banner/karuselga moslandi; butun oqim bu safar qayta o‘tgan deb belgilanmaydi.

## Saqlanish va fayllar

Zaxira: `.audit/home-backup-1791264353/`, restart zaxiralari ham mavjud. Asl baza hamda sinov bazasi **barcha jadval/qatorlari** oldingi nusxalarga teng. Hisob/rol/parol, surat birikmalari, narx/qoldiq/buyurtma o‘zgarmadi. Ommaviy 59305 server saqlandi; bu dizayn unga tarqatilmadi. Sinov PID 17580, alohida DB `.audit/action-browser-20261006-012021/haomarket.db`. Har ikkala serverda Click ikki flag 0; .envga tegilmadi.

Fayllar: `home_restore.py`, faqat home uchun `assets/home-restored.css`, `assets/home-restored.js`; `server.py` home route/qobiq va ikki statik fayl allowlisti; tegishli browser harnesslar va hisobotlar. Umumiy `marketplace.css`, original HTML/CSS/JS va boshqa sahifa rendererlariga tegilmadi.

Kutilmoqda: ilova qilingan deb ko‘rsatilgan video/skrinshot bilan bevosita solishtirish; haqiqiy mahsulot suratlari/huquqlari va oldingi biznes ma’lumotlari. Ular dizaynni tiklash davomida taxmin bilan to‘ldirilmadi.
