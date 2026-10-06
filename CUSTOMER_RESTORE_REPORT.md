# Xaridor sahifalari va namoyish assortimenti — 2026-10-06

## Joriy havolalar

- Bosh sahifa: http://127.0.0.1:61460/
- Katalog: http://127.0.0.1:61460/katalog
- Ajratilgan test mahsulotlari: http://127.0.0.1:61460/katalog?collection=tests
- Suratli mahsulot: http://127.0.0.1:61460/mahsulot/keng-bichimli-qora-futbolka-2
- Savat: http://127.0.0.1:61460/savat
- Kirish: http://127.0.0.1:61460/kirish
- Profil: http://127.0.0.1:61460/profil
- Checkout: http://127.0.0.1:61460/rasmiylashtirish

Bu lokal namoyish serveri, ommaviy saytga chiqarilmadi. Baza: `.audit/final-work/.audit/action-browser-20261006-012021/haomarket.db` (asosiy loyiha ildizidan). Asl baza yoki ishlayotgan ommaviy server o‘zgartirilmadi. Yangi hisob/rol yaratilmadi. Admin kodlari va Click sozlamalari o‘zgarmadi; ikkala server jarayonida Click bayroqlari 0.

[Telefon va kompyuterdagi 16 ta sahifa surati](CUSTOMER_RESTORE_GALLERY.html).

## Bajarildi

- Tiklangan bosh sahifa banneri, ranglari va joylashuvi saqlandi. Kategoriya karuseli har 5 soniyada bitta kartaga o‘tadi; takroriy tasma orqali oxiridan boshiga silliq davom etadi. Tugmalar, tabiiy touch surish, hover/fokus/foydalanuvchi boshqaruvida to‘xtash, yashirin sahifada pauza va reduced-motion qo‘llandi. Klaviaturada fokus oladigan alohida to‘xtatish tugmasi bor.
- Katalog, mahsulot, savat, kirish, profil va checkout amaldagi funksional kontentni saqlagan holda arxivdagi oq yumaloq menyu, yashil HAO belgisi, HAOMARKET, shrift/ikonkalar va yumaloq kartalarga qaytdi. Savat suratlari mobil 80px, desktop 96px chegarasida qoldi; mahsulot galereyasi alohida katta.
- 15 test mahsuloti va 11 test kategoriyasi namoyishning asosiy ro‘yxatidan ajratildi. SQL o‘chirish/arxivlash yoki nomga qarab avtomatik yo‘qotish bajarilmadi. Adminlarda yozuvlar saqlanadi. Asosiy ko‘rinishda 39 faol mahsulot bor; ularning barchasi haqiqiy assortiment sifatida tasdiqlangan degani emas.
- Test mahsulot IDlari: **217–223, 226–233**. Dalillar: sintetik yetkazib beruvchi + yaratish auditi, sintetik rasm dalili + autosave auditi; 217/218 uchun aniq eski fixture sluglari va launcher kodi. Kategoriya IDlari: **1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12**; bog‘langan test mahsulotlari yoki yaratish auditi + saqlangan brauzer natijasi bilan aniqlangan. `Sport oyoq kiyimlari` (4), `atbey` (224) va `butsa` (225) saqlandi. Nomi «Sinov» bo‘lgan 23-mahsulot yetarli kelib chiqish dalili bo‘lmagani uchun ajratilmadi.
- Mahsulot ID **2–20** uchun arxiv HTMLdagi aynan ID + nom + bazadagi yagona rasm yo‘li + mavjud fayl tekshirildi. 19 eski demo surat namoyish nusxasida qayta ko‘rsatildi. Har birida namuna ekanligi bildiriladi. Boshqa mahsulot rasmi biriktirilmadi, `confirmed` yoki asl rasm yo‘li o‘zgartirilmadi. Bu haqiqiy tovar va foydalanish huquqini tasdiqlash emas.

## Suratlar yashirilishining sababi

`commerce.public_product` tasdiqlangan `product_images` bo‘lmasa neytral rasm qaytarardi; `prepare_page` ayrim eski/umumiy rasmlarni yana yashirardi. Eski fayllar mavjud bo‘lsa ham katalogga yetib kelmasdi. Tuzatish global tasdiqlash emas: faqat aniq `.audit` bazasiga bog‘langan `presentation.json` dalil xaritasi o‘qiladi. U boshqa baza nusxasiga avtomatik tatbiq etilmaydi. `tools/prepare_presentation.py` xaritani o‘qish rejimida tayyorlaydi; hech qanday baza yozuvi o‘zgarmaydi.

[ID, nom, eski yo‘l, fayl va rasm holati inventarizatsiyasi](PRESENTATION_PHOTOS.md).

## Tekshiruv dalillari

- Edge/CDP haqiqiy brauzer: `.audit/action-browser-20261006-012021/browser-1791266048561/result.json`. 8 sahifa/bo‘lim × 320/360/390/768/1280 = 40 ekran tekshiruvi; 16 surat.
- Karusel 5 soniyalik haqiqiy intervalda 10 qadam, ikki to‘liq aylanish; hover pauza, reduced-motion, oldinga/orqaga tugmalar va CDP touch surish. Bu jismoniy telefon sinovi emas.
- Yakuniy kichik tuzatishdan keyin faqat bosh sahifa qayta tekshirildi: `.audit/action-browser-20261006-012021/browser-1791266275754/result.json` PASS, 10 ekran. Boshlang‘ich 12px ichki bo‘shliqdan chap tugma oxirgi kartaga o‘tishi tekshirildi; mobil menyu, qidiruv va kategoriya havolasi haqiqiy bosish bilan ishladi.
- Mavjud xaridor bilan kirish, profil, mahsulot galereyasini ochish/yopish, variant tanlab savatga qo‘shish, savatdagi aynan shu mahsulot surati va checkout sahifasi ochilishi tekshirildi. Ushbu brauzer yurishida yangi buyurtma yuborilmadi.
- 19 tiklangan suratning har biri HTTP 200. Asosiy ro‘yxatda isbotlangan FINAL/UITEST yozuvlari yo‘q; test kolleksiyasida saqlangan.
- `python -B tools/test_presentation.py`: **2/2 PASS** — aynan baza yo‘liga bog‘lash, asl/boshqa bazaga ta’sir qilmaslik, eski rasm yo‘li mos kelmay qolsa ko‘rsatmaslik, kolleksiyalarni ajratish.
- `python -B tools/test_final_catalog.py`: **6/6 PASS**, dalil `.audit/actions-581d8973d504`. Mavjud hisoblarning alohida nusxalarida mahsulot/tahrir, variant, ombor vakolati, checkout/buyurtma/narx/tarix shartlari regressiyasi. Bu safar Click provider sinovi bajarilmadi.
- Zaxira `.audit/customer-backup-1791265377/review.db`: namoyish bazasining **26 jadvali** bo‘yicha barcha qatorlar bir xil. Asl baza oldingi original zaxira bilan **14 jadval** bo‘yicha bir xil. Mavjud hisob/parollar, mahsulotlar va buyurtmalar saqlandi.

## Qolgan chegaralar

- 20 faol mahsulotda mahsulotga mos, tasdiqlashga yetarli surat yo‘q yoki dalil yetarli emas: **1, 22, 23, 201–216, 225**. Nomlar va sabablar inventarizatsiyada. Yangi haqiqiy surat/manba/foydalanish huquqi biznes tomonidan berilishi kerak.
- Tiklangan 19 ta arxiv demo rasmning haqiqiy tovar va foydalanish huquqi tasdig‘i kutilmoqda; bu fotosuratlarni ishlab chiqarish saytida tasdiqlangan deb ko‘chirmaslik kerak.
- Jismoniy telefon, foydalanuvchining avvalgi video/skrinshoti bilan bevosita solishtirish va ommaviy saytga chiqarish bajarilmadi. Bu topshiriqda adminlar, Click/provider, PWA yoki biznes shartlariga o‘zgartirish kiritilmadi; oldingi ochiq bandlar yopilmadi.

## O‘zgargan fayllar

`home_restore.py`, `assets/home-restored.js`, `assets/home-restored.css`, `assets/customer-restored.css`, `server.py`, `storefront.py`, `commerce.py`, `presentation.py`; dalil tayyorlash `tools/prepare_presentation.py`; testlar `tools/test_presentation.py`, `tools/browser_customer.mjs`, `tools/test_browser.mjs`; shu hisobot, surat inventarizatsiyasi/galereyasi va joriy holatga havola.
