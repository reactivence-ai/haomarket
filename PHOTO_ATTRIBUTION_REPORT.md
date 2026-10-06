# Surat yozuvlari va alohida manbalar sahifasi

2026-10-06. Sinov: http://127.0.0.1:51747/ . Manbalar: http://127.0.0.1:51747/surat-manbalari . [Desktop/mobil ekran dalillari](PHOTO_ATTRIBUTION_GALLERY.html).

**Bajarildi:** banner, bosh sahifa/katalog kartalari va mahsulot galereyasidagi AI/sinov/tasdiqlanmagan yozuvlar hamda takroriy Foto/Manba/Litsenziya/WebP satrlari olib tashlandi. Ularning HTML bloklari ham chiqarildi, bo‘sh caption yoki credit konteyneri qolmadi. Mahsulotning o‘z nomi/tavsifidagi mavjud DEMO matni o‘zgartirilmadi.

Yangi `/surat-manbalari` sahifasi footerning ixcham havolasidan ochiladi. 13 ta mahsulot fotosi va 10 ta desktop/mobil banner kompozitsiyasi — jami 23 qayd. Har qaydda ayni rasm eskizi, fayl havolasi, mahsulot ID/nomi, muallif, manba, litsenziya va o‘zgartirishlar bor. Banner tahriri uchun original asos foto ham bog‘langan. AI tahrir/demoning tasdiqlanmagan holati shu sahifada ochiq ko‘rsatiladi. Manba URLlari xavfsiz HTTP(S) bilan cheklangan, matn HTMLdan himoyalangan.

Mavjud to‘rtta manba yozuvida ikki muallif ismining eski kodlash xatosi tuzatildi: Juan de Vojníkov va Frank C. Müller. Boshqa manba/litsenziya maydonlari saqlandi. Asosiy metadata test bazasining `presentation.json` faylida qoladi; yangi sahifa faqat o‘qiydi.

**Brauzerda tekshirildi:** Edge, 1280/360/390px — bosh sahifa, katalog, #238 mahsulot va manbalar sahifasi; kerakmas yorliqlar yo‘q, gorizontal chiqish yo‘q, footer havolasi bittadan. 23 qayd rasm fayliga to‘g‘ri bog‘langan. Kichik suratdan asosiy suratga o‘tish, modal ochish/yopish, 360/390px da surish, variant tanlab savatga qo‘shish o‘tdi. Bosh sahifa/katalog kartalari alohida ko‘rildi. 22 skrinshot, JavaScript exception yo‘q. Dalil: `.audit/action-browser-20261006-135812/browser-1791283462565/result.json`.

**Avtomatik:** `tools.test_photo_sources`, `tools.test_presentation`, `tools.test_home_products`, `tools.test_photo_storefront` — 17 PASS; `tools/test_banner_selection.py` — 3 PASS. Jami 20. Surat-manba bog‘lanishi, HTML/URL xavfsizligi, demo cheklovi, mavjud variant/savat va banner tanlash regressiyalari tekshirildi.

**Saqlanish:** `.audit/credits-backup-1791283127/` zaxirasi olindi. Sinov bazasining 27 jadvali zaxira bilan bir xil. Surat `confirmed`, demo/trade holati, sanalar, narx/qoldiq, hisoblar/rollar, buyurtmalar o‘zgarmadi. Yozuvlarni yashirish tasdiqlash yoki ommaviy sotuvga chiqarishga bog‘lanmagan. Asl bazaga yozilmadi. Faqat 51747 nusxa qayta ishga tushirildi; Click 0/0. Surat fayllari, karusel JS va savat ishlovchisi o‘zgarmadi.

**O‘zgargan fayllar:** `home_products.py`, `home_restore.py`, `storefront.py`, `server.py`, yangi `photo_sources.py`; `tools/test_browser.mjs`, `tools/browser_photo_sources.mjs`, `tools/test_photo_sources.py`; ushbu hisobot, galereya va `FINAL_STATUS.md`. Lokal ignored sidecarda faqat muallif nomlari kodlanishi tuzatildi.

**Tekshirilmadi:** jismoniy telefon; bu bosqichda karuselning ikki to‘liq aylanishi qayta yozilmadi (karusel kodi o‘zgarmagan, oldingi video saqlangan). Admin amallari qayta bajarilmadi: vakolat kodi o‘zgarmadi, baza taqqoslash holatlar saqlanganini tasdiqlaydi. Oldingi haqiqiy suratlar, 239 ikkinchi rakursi, biznes/production/PWA/Click provider ochiq bandlari saqlanadi. Oldingi banner hisobotidagi inline AI belgisi haqidagi qayd tarixiy; hozir ma’lumot “Surat manbalari” sahifasida.
