# Avtomatik oxirgi beshlik — 2026-10-06

Joriy talab qo‘lda banner tanlash talabini almashtirdi. Manzil: http://127.0.0.1:64211/ . [Suratlar va video](BANNER_AUTO_GALLERY.html).

## Amalga oshirildi

- Banner faqat asosiy assortimentdagi faol/arxivlanmagan, mosligi va huquqi tasdiqlangan yuklangan suratga ega mahsulotlardan olinadi. Test mahsulotlari, tasdiqlanmagan/demo suratlar va yo‘q fayllar kirmaydi.
- `created_at DESC, id DESC` tartibida ko‘pi bilan 5 ta. Sana teng bo‘lsa katta ID avval. `updated_at` ishlatilmaydi; muharrirning mavjud UPDATE amali ham `created_at` ni o‘zgartirmaydi (`product_editor.py:85`). Beshtadan kam bo‘lsa mavjudlari chiqadi.
- Har sahifa ochilishi/yangilanishida beshlik bazadan qayta hisoblanadi. Yangi mos mahsulot eng eskisini chiqaradi; nofaol mahsulot o‘rnini navbatdagi mos mahsulot egallaydi. Ochiq sahifadagi 5 soniyalik taymer slaydlarni almashtiradi; alohida jonli katalog polling qo‘shilmagan.
- Adminning qo‘lda tanlash formasi va uni saqlash kodi olib tashlandi. Eski POST manzili vakolatli hisobga 410 qaytaradi; endi tanlovni yozmaydi. Oldingi `home_banner` jadvali/tarix ma’lumotlari o‘chirilmagan, avtomatik saralash ularga qaramaydi; yangi baza uchun bu keraksiz jadval yaratilmaydi.
- Katta fon rasmi, oq-yashil shior, mahsulotga olib boruvchi tugma, 5 soniya/0,8 soniyalik yumshoq o‘tish va reduced-motion saqlandi. CSS/karusel JS, menyu, kategoriya karuseli va kartalar o‘zgarmadi.

## Tekshiruv

7 avtomatik test PASS: beshlik, yaratilgan sana, tahrirning tartibga ta’sir qilmasligi, teng sanali ID tartibi, nofaol/suratsiz/demo/test yozuvlarini chiqarish, kamroq mahsulot, eski admin formasi/endpoint, mahsulot kartalari regressiyasi.

Yozuvli sinov faqat http://127.0.0.1:61680/ dagi `.audit/action-browser-20261006-125947/haomarket.db` nusxasida. Mavjud hisoblar saqlandi. Mahsulotlar 236–241 — avtomatik fixture yordamida yaratilgan **sun’iy grafikalar**, haqiqiy assortiment yoki haqiqiy surat tasdig‘i emas. Operator mahsulot yaratish formasi bu safar qayta bajarilmadi. Brauzer bazadagi o‘zgarishlarning natijasini tekshirdi:

- Dastlab `[240,239,238,237,236]`; 241 qo‘shilgach `[241,240,239,238,237]`.
- Eng eski 236 nomi va `updated_at` o‘zgartirilganda tartib saqlandi.
- 241 arxivlanganda `[240,239,238,237,236]`; faollashtirilganda yangi beshlik qaytdi. Desktop va mobil ko‘rinishlarda tekshirildi.
- 320/360/390/430/768/1280 px: gorizontal chiqish yo‘q, suratlar yuklandi, o‘tkazish boshqaruvlari yo‘q.
- Yakuniy brauzer yozuvi PASS: desktop va mobilda har biri `[0,1,2,3,4,0,1,2,3,4,0]`, besh mahsulot bilan ikki to‘liq aylanish. Beshta slayd tugmasi bosilib tegishli mahsulot URLi ochildi; manzillar HTTP 200. Reduced-motion holatida slayd o‘zgarmadi.

Dalillar: `.audit/action-browser-20261006-125947/browser-1791273742282/`; 64211 ning bo‘sh holati `.audit/action-browser-20261006-113741/browser-1791273785070/`. Zaxira va baza solishtiruvi `.audit/banner-auto-backup-1791273587/`.

Asl baza va 64211 dagi barcha jadval/qatorlar zaxiraga teng. Yozuvli nusxadagi hisoblar ham teng. Yangi admin yoki rol yaratilmagan. Ikkala serverda Clickning ikkala bayrog‘i 0.

## Kutilayotgan bandlar

64211 asosiy assortimentida talabga mos tasdiqlangan haqiqiy surat hali yo‘q. Shu sabab shior/katalog havolasi turadi; demo surat avtomatik reklama yoki haqiqiy surat sifatida tasdiqlanmadi. Mos faol mahsulot va tasdiqlangan surat paydo bo‘lgach qo‘lda banner tanlamasdan keyingi sahifa yuklanishida chiqadi. Haqiqiy foto bilan yakuniy vizual qabul va jismoniy telefon sinovi bajarilmagan. Oldingi biznes/production/PWA/Click ochiq bandlari saqlanadi.

O‘zgargan fayllar: `banner_selection.py`, `home_restore.py`, `admin_catalog.py`, `commerce.py`, `tools/test_banner_selection.py`, `tools/test_browser.mjs`, `tools/banner_auto_fixture.py`, `tools/browser_banner_auto.mjs`, ushbu hisobot/galereya va `FINAL_STATUS.md`.
