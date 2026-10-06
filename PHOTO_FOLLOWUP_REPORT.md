# Suratlarni to‘ldirish — 2026-10-06

Sinov: http://127.0.0.1:51747/

Katalog: http://127.0.0.1:51747/katalog?q=DEMO

Operator: http://127.0.0.1:51747/admin/products

[Desktop/mobil skrinshotlar va banner videosi](PHOTO_FOLLOWUP_GALLERY.html). [Barcha surat manbalari va litsenziyalari](PHOTO_SOURCES.md).

## Suratlar natijasi

| ID | Natija | Dalil / qolgan ish |
|---|---|---|
| 238 — DEMO Stol karnayi | 2 foto operator formasidan yuklandi | Bir Logitech Z130 juftligining old tomoni va tag qismi. Raimond Spekking, CC BY-SA 4.0. Bu yangi sotuv tovari fotosi sifatida tasdiqlanmadi; namuna suratda foydalanish izlari bor. |
| 240 — DEMO Kubiklar jamlanmasi | 2 foto operator formasidan yuklandi | Bir xil rangli plastik kubiklar, bir xil joylashuv, boshqa rakurs. Rameshng, CC BY-SA 3.0. Snap 2532 va 2534, vaqtlar 10:21:36 va 10:21:46; bir suratning nusxasi/cropi emas. |
| 239 — DEMO Qopqoqli kastryulka | **Tugallanmagan: bitta foto** | Pot (IMG 0264) saqlandi. Muallifning Pot 0261/0263 suratlarida tutqich/qopqoq farqi bor; aynan shu idishning ikkinchi rakursi topilmadi. Boshqa kastryulka yoki chizma qo‘yilmadi. |

Jami 7 mahsulotda **13 ta litsenziyali namuna foto**: 6 mahsulotda ikki rakurs, 239 da bitta. Hammasi `confirmed=0`. Namuna litsenziyasi haqiqiy sotiladigan SKU bilan moslikni tasdiqlamaydi. Mahsulotlarni qayta yaratish, yangi hisob, parol/rol o‘zgarishi yo‘q.

Manbalar: [Z130 old tomoni](https://commons.wikimedia.org/wiki/File:Logitech_Z130-8049.jpg), [Z130 tag qismi](https://commons.wikimedia.org/wiki/File:Logitech_Z130-8051.jpg), [kubiklar 2532](https://commons.wikimedia.org/wiki/File:Toy_blocks_-_Snap_2532.JPG), [kubiklar 2534](https://commons.wikimedia.org/wiki/File:Toy_blocks_-_Snap_2534.JPG). Original fotosuratlar operatorning fayl inputidan yuborildi; ilovaning odatiy WebP konvertatsiyasi ishladi. Eski fayllar o‘chirilmagan.

## Banner va galereya

Yangi beshlik: **242 → 241 → 240 → 239 → 238**, yaratilgan sana/ID tartibida. Oddiy surat tahriri mahsulotni yangi mahsulotga aylantirmadi. Faqat mos fotosuratli mahsulot tanlanadi; beshtadan kam bo‘lsa mavjudlari. Demo chizma endi eski lokal preview sozlamasida ham banner uchun mos deb olinmaydi. Ommaviy saytning test mahsulotlarini yashirish qoidasi saqlangan.

Menyu, oq/qora/lime ranglar, shior, banner shakli, kategoriya karuseli va CSS o‘zgartirilmadi. Mahsulot kartasi va galereyaning oldingi yangi boshqaruvi saqlandi: kichik surat tanlash; asosiy suratni bosib modal ochish; ×/Escape bilan yopish; mobil surish. Alohida kattalashtirish, matnli oldingi/keyingi va ko‘rsatish/yopish tugmalari yo‘q; accessibility uchun ikonkalarning aria-label nomlari saqlanadi.

## Tekshiruvlar

- Mavjud operator bilan 4 surat almashtirish; 6 juftlikda ikkinchi suratni asosiy qilib saqlash, birinchisini qaytarish va xaridor sahifasida tekshirish. Narx/variant/qoldiq/rezerv/buyurtma yozuvlari oldingi snapshot bilan bir xil.
- 1280/360/390 px: barcha mahsulotlar galereyasi; surat tanlash, modal ochish/yopish, Escape, ikki suratli mahsulotlarda mobil surish va modal ikonkalari. Mahsulot/savat ekranlari yangilandi. Bu safar yangi buyurtma yoki yangi savat miqdori yaratilmagan — avvalgi savat saqlangan.
- 1280 va 390 px: bannerning ikki to‘liq aylanishi kuzatildi va video yozildi; har gal `0,1,2,3,4,0,1,2,3,4,0`. Beshta CTA tegishli mahsulotga olib o‘tdi; reduced-motion avtomatik aylanishni to‘xtatdi.
- 360 px da ham ikki to‘liq aylanish PASS. Barcha 5 CTA 1280/360/390 px da bosildi: 15 havola PASS. 13 surat HTTP 200/image-webp; JavaScript exception yo‘q. Eski matnli boshqaruvlar yo‘qligi haqiqiy DOMda tekshirildi. Faqat 239 va 238 lokal previewga vaqtincha qoldirilganda 2 slayd chiqdi va 5 soniyadan keyin ikkinchisiga o‘tdi; oldingi konfiguratsiya `finally` orqali qaytarildi.
- **17 maqsadli avtomatik test PASS:** presentation/home/gallery — 14, banner saralash/cheklovlar — 3. Alohida regressiya: eski demo chizma rad etiladi, ikkita mos foto bo‘lsa aynan ikkita slayd qoladi, nofaol yoki boshqa yo‘ldagi surat rad etiladi. Avvalgi boshqa test natijalari bu bosqichda qayta bajarilgan deb hisoblanmaydi.

Sinov DB: `.audit/action-browser-20261006-135812/haomarket.db`. Oldindan `before-photo-followup-*.db` zaxirasi olindi. Click 0/0; haqiqiy to‘lov yo‘q. Asl baza va oldingi 51197 manba nusxasi saqlanadi.

Dalillar shu fixture ichida: `browser-1791279908677/result.json` — operator, galereya, desktop/mobil banner va video; `browser-1791280159082/result.json` — 360px aylanish, 15 CTA, 13 HTTP rasm, eski boshqaruvlar yo‘qligi va 2 slayd holati; `photo-followup-integrity.json` — asl bazaning 14, 51197 manbaning 27 jadvali bir xil. Test nusxadagi users, variants, stock/rezerv, orders/items, payments, warehouse_tasks va tarix saqlangan.

## Ochiq bandlar

**Ma’lumot kutilmoqda:** 239 dagi aynan shu kastryulkaning boshqa rakursi va undan foydalanish huquqi. Hozirgi qidiruvda topilmadi; “suratlar vazifasi to‘liq tugadi” deb belgilanmaydi.

**Tekshirilmadi:** jismoniy telefon. **Uzum bilan bevosita solishtirilmadi:** jonli mahsulot galereyasi, modal o‘lchami, mobil swipe xulqi va karta o‘lchamlari. Oldingi o‘rganishda Uzum CAPTCHA qaytargan; bu bosqichda cheklov chetlab o‘tilmadi. HAO natijasi foydalanuvchi talablariga qarshi tekshirildi, Uzumning aynan nusxasi deb ko‘rsatilmaydi.

O‘zgargan kod: `banner_selection.py` — chizmani qat’iy chiqarib tashlash. Dalil vositalari: `tools/browser_photo_refresh.mjs`, `tools/browser_photo_extra.mjs`, `tools/test_photo_storefront.py`. Hujjatlar: ushbu hisobot, ekran galereyasi, `PHOTO_SOURCES.md`, `FINAL_STATUS.md`. Admin/backend mahsulot yaratish va Click kodi o‘zgarmadi.
