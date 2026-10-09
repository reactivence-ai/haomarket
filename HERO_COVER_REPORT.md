# 2026-10-09 — faqat hero suratining joylashuvi

Sayt: http://192.168.19.100:63473/

Hero uchun tor o‘ng ustun, ichki bo‘shliq va `contain` bekor qilindi. `picture` va uning `img` elementi `position:absolute; inset:0; width:100%; height:100%` bilan butun bannerni egallaydi; surat `cover` orqali proporsiyasini saqlaydi. Desktop/mobil fokus nuqtalari alohida. Chetlari kesilishi qabul qilingan; original rasmlar almashtirilmagan. #22 suratdagi shaffof joylarda mavjud qora fon ko‘rinadi — yangi qora yon panel qo‘shilmagan.

Shior va CTA surat ustida; chapdan shaffoflashuvchi gradient, yaxlit qora panel yo‘q. Banner350/420px, yumaloq burchaklar va kategoriya kartalari saqlandi. Responsive `sizes` endi hero to‘liq kengligini hisoblaydi. Mahsulot kartalarining4:5/contain qoidalari, menyu, baza, karusel JS va Click sozlamalari o‘zgarmadi.

Brauzer tekshiruvi: haqiqiy LAN sahifasida1280 va390px, 22/20/19/18/17 slaydlar. Har biri uchun surat/picture koordinatalari va o‘lchami hero bilan tengligi, `cover`, responsive fayl yuklanishi, gorizontal chiqish yo‘qligi tekshirildi. 10 haqiqiy CTA bosishi alohida tabda aynan tegishli mahsulot URLini ochadi. Beshinchi slayddan birinchiga avtomatik qaytish kuzatiladi. Har surat o‘tish animatsiyasi tugagach skrinshotga olinadi; barcha10 ekran vizual ko‘rib chiqiladi.

Dalil: [brauzer natijasi](.audit/action-browser-20261008-160951/browser-1791541548431/result.json), [barcha desktop/mobil suratlar](HERO_COVER_GALLERY.html). Jismoniy telefon tekshirilmagan; bu Edge emulyatsiyasi.

Faqat rasm joylashuviga tegishli kod: `assets/home-restored.css`, `responsive_images.py` dagi `HERO_SIZES`. Tekshiruv yordamchilari yangi cover shartiga moslashtirildi; boshqa funksiyalar qo‘shilmadi.
