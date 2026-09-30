# HAO Market amalga oshirish rejasi

## Yagona vazifalar ro'yxati — 2026-09-30 davom ettirish

Joriy cheklov: yangi doimiy hisob/rol/panel yaratilmaydi. Mavjud sinov nusxasi va uning hisoblari qayta ishlatiladi. Quyidagi jadval keyingi ishning yagona manbai; tarixiy bo'limlar kontekst sifatida qoladi.

| Vazifa | Holat | Bog'liqlik | O'zgargan fayllar | Tekshiruv dalili | Qolgan muammo |
|---|---|---|---|---|---|
| A. Mavjud admin navigatsiyasi, mobil buyurtmalar, yagona status qoidasi | tekshirilgan | f651648 | server.py, admin_workflow.py, assets/marketplace.css, sw.js, test_admin.py | admin 10/10 HTTP/DB | Brauzer o'lchovlari F da |
| B. Universal kategoriya/xususiyat, variant/SKU, rasm va import | tekshirilgan | A | commerce.py, admin_catalog.py, storefront.py, server.py, test_commerce.py | commerce 4/4, release 5/5 HTTP/DB | Brauzer F da; Pillow talab qilinadi |
| C. Variant ombori, idempotent kirim/tuzatish/qaytarish | tekshirilgan | B | commerce.py, admin_workflow.py, server.py, test_commerce.py, test_admin.py | commerce 6/6, admin 10/10 | Brauzer F da |
| D. To'lov tasdig'i, davrli hisobot, katalog izchilligi | tekshirilgan | B,C | commerce.py, admin_reports.py, server.py, test_commerce.py | commerce 7/7, to'liq HTTP/DB oqim | Eski paid_at yo'q yozuvlar davrga taxminan qo'shilmaydi |
| E. Rasmiy protokolli Click, o'chiq adapter va testlar | amalga oshirilgan | D | click_payments.py, test_click.py, CLICK_READINESS.md | 3/3 lokal protokol testi | Merchant/sandbox, hosted checkout, reversal va expiry scheduler bloklangan; Click o'chiq |
| F. To'liq oqim, 320/360/390/768/1280 px, yakuniy audit | rejalashtirilgan | A–E | — | — | Brauzer imkoniyati aniqlanadi |

Holatlar: rejalashtirilgan / bajarilmoqda / amalga oshirilgan / tekshirilgan / bloklangan. Avtomatik va brauzer dalillari alohida ko'rsatiladi.

### Mavjud rollar va endpointlar xaritasi

| Rol | Sahifa / ko'rinadigan amallar | Yozuv endpointi / server vakolati |
|---|---|---|
| superadmin | /admin, /admin/users hisob yaratish va rol/status; /admin/audit | /admin/users[/id], users.manage; audit.read; mavjud rol to'plami |
| product_admin, superadmin | /admin/products yaratish, tahrirlash, arxiv | /admin/products[/id], products.manage |
| operator, superadmin | /admin buyurtma qidirish/status/tavsif | /admin/orders/id/status, orders.manage + status mashinasi |
| warehouse, superadmin | /admin ombor topshirig'i/qoldiq | /admin/orders/id/status, warehouse.manage; /admin/inventory/id, warehouse.manage |
| customer | katalog/mahsulot/sevimlilar/savat/checkout/profil/o'z buyurtmasi | CSRF, login va user_id egaligi; admin amallari 403 |
| seller | eski tarix faqat ko'rish | /seller/products* yozuvlari 403; rivojlantirilmaydi |

Yangi bo'limlar mavjud /admin navigatsiyasiga qo'shiladi, alohida ilova yoki parallel panel yaratilmaydi. Bu ish davomida doimiy admin hisob yaratilmaydi; avtomatik regressiyalarning sun'iy hisoblari faqat vaqtinchalik test nusxalarida.

Yangilangan: 2026-09-30. Model: mahsulotlarni ichki administratorlar kiritadi va boshqaradi. Mustaqil sotuvchi ro'yxatdan o'tishi, sotuvchi kabinetini kengaytirish, komissiya va sotuvchiga hisob-kitob keyingi bosqichga qoldiriladi. Eski seller_id va tarix saqlanadi; yetkazib beruvchi foydalanuvchi roli bilan tenglashtirilmaydi.

## Mavjud imkoniyatlarni qayta ishlatish

`server.py`: login/sessiya/CSRF, catalog_products, product_variants, inventory, orders/order_items, payments, order_status_history va inventory_movements mavjud. Buyurtma rezervi, jo'natish, bekor qilish tranzaksiyalari va paid asosidagi tushum filtri qayta yaratilmaydi. Universal mahsulot tuzilmasi, katalog dizayni va Click integratsiyasi rejada qoladi.

## 1. Adminlar boshqaruvi va xavfsiz mahsulot boshqaruvi — bajarildi (nusxada)

- Serverda markaziy vakolatlar: superadmin, product_admin, operator, warehouse; noma'lum rolga ruxsat yo'q. Oddiy registratsiya faqat customer yaratadi.
- Superadmin mavjud hisobga rol/status beradi, admin hisobini yaratadi, amallar tarixini ko'radi. Oxirgi faol superadminni bloklash yoki vakolatini olib tashlash rad etiladi. Rol/status o'zgarsa eski sessiyalar bekor bo'ladi.
- Mahsulot administratoriga barcha mahsulotlar uchun yaratish/tahrirlash: nom, hozirgi matnli kategoriya, tavsif, manba/yetkazib beruvchi, narx va faollik. Yangi mahsulot boshlang'ich Standart/Asosiy variant bilan, nol qoldiqda yaratiladi; qoldiq ombor vakolatidir.
- Arxivlash active=0 orqali, tarixiy ID va order_items saqlangan holda. O'chirish endpointi yo'q. Sotuvchi yozish endpointlari yopiladi; tarixiy hisobot kodi hozircha saqlanadi.
- Muhim o'zgarishlar actor_id, vaqt, obyekt, amal, oldingi/keyingi qiymat va sabab bilan bir tranzaksiyada jurnalga yoziladi. Parol/tokenlar jurnalga tushmaydi.
- Qabul testi: rollar matritsasi, begona buyurtma, CSRF, oxirgi superadmin, sessiya bekor bo'lishi, narx/arxivlash, qoldiq vakolati, audit rollback va migratsiya takroriyligi.
- Dalil: `tools/test_admin.py` (9 guruh), P0/P1/release regressiyalari; to'rtta sinov roli bilan tirik server sahifalari HTTP orqali tekshirildi. Real brauzerda yangi admin formalarini bosish hali bajarilmagan.
- Sinov uchun `python -B tools/start_manual_review.py --staff`: yangi nusxada to'rtta sun'iy admin roli yaratadi, ma'lumotlarni ignored ADMIN_LOGIN.txt ga yozadi. Asl hisoblarning rollari o'zgartirilmaydi. Asl muhitning birinchi superadminini tayinlash keyingi migratsiya/runbook jarayonida alohida bajariladi.

## 2. Universal katalog va mahsulot kartasi — navbatdagi bosqich

- Superadmin: kategoriya daraxti, tiplashtirilgan xususiyatlar (matn/son/tanlov/o'lchov birligi), majburiy maydonlar. Eski category matni yo'qolmaydigan migratsiya.
- Mahsulot administratori: kategoriya tanlash, tavsif, manba/yetkazib beruvchi, bir nechta ruxsatli surat, tartib va tasdiqlash holati. Fayl turi/hajmi/dekodlash va xavfsiz nom; mavjud fayllar almashtirilmaydi/o'chirilmaydi.
- Variant/SKU: noyob SKU, kategoriya xususiyatlari kombinatsiyasi, variant narxi/faolligi. Hozirgi size/color moslik uchun saqlanadi. Tarixga bog'langan variantlar arxivlanadi; xarid vaqtida nom/SKU/xususiyat/narx snapshoti saqlanadi.
- Katalog dizayni: turli toifalar kartalari, xususiyat filtrlari, mobil ko'rinish va neytral/tasdiqlangan suratlarni halol ko'rsatish. Kiyimga xos o'lcham/rang barcha toifalarga majburlanmaydi.
- Test: eski 38 mahsulot va buyurtma bog'lanishlari saqlanishi, SKU ziddiyati, noto'g'ri atribut/surat, variant bo'yicha narx/qoldiq, mobil brauzer tekshiruvi.

## 3. Buyurtma, ombor va qaytarish — rejalashtirilgan

- Operator: yangi → tasdiqlangan → ombor/tayyorlash → jo'natilgan → yetkazilgan; ruxsat etilgan bosqichlarda bekor qilish. Mavjud status mashinasi va tranzaksiyalar kengaytiriladi.
- Ombor administratori: aniq variant bo'yicha kirim, inventarizatsiya, mavjud qoldiq, rezerv, jo'natilgan va qaytgan dona. Umumiy qoldiqni birinchi variantga yozadigan eski formani variant amallariga almashtirish.
- Har harakatda majburiy sabab, mas'ul, vaqt va buyurtma/kirim/qaytarish havolasi. Fizik stock_delta va reserved_delta alohida yuritiladi; eski reserve/release yozuvlari fizik sotuv deb yig'ilmaydi.
- Qaytarish: order_item bo'yicha qabul qilingan dona, takror qaytarishga cheklov, sifat qarori va qayta sotiladigan qoldiqqa kirim. Moliyaviy refund bilan ombor qaytishi alohida.
- Test: parallel rezerv, qoldiq yetishmasligi, takror jo'natish/qaytarish, qisman qaytarish, rollback, arxivlangan mahsulotning eski buyurtmasi.

## 4. To'lov va Click — rejalashtirilgan

- Yetkazish holati to'lov holatini avtomatik paid qilmaydi. Naqd tushumni alohida vakolatli tasdiqlash, vaqt/mas'ul/sabab va audit bilan qayd etish.
- Click merchant/sandbox shartlari aniqlangach rasmiy protokol asosida adapter: imzo, summa/valyuta, order ID, idempotent callback, takroriy/out-of-order xabarlar, refund/reconciliation.
- Sirlar faqat lokal himoyalangan konfiguratsiyada. Real to'lov tayyor bo'lmaguncha UI va serverda o'chiq. Soxta test tasdiqlash productionda ochilmaydi.
- Test: noto'g'ri imzo/summa, takror callback, paid buyurtmani bekor qilish → refund_pending, to'lanmagan buyurtma, naqd tasdiqni takrorlash. Sandbox dalillarisiz tayyor deb belgilanmaydi.

## 5. Variant va davr bo'yicha hisobotlar — rejalashtirilgan

- order_items, orders, payments va qaytarish yozuvlaridan mahsulot/variant bo'yicha sotilgan dona va sof tushum. Bitta sotilgan/sotilmagan belgisi qo'yilmaydi.
- Haqiqiy tushum: tasdiqlangan paid to'lov, bekor qilinmagan buyurtma; qisman refund ajratib ayriladi. Pending, cash_on_delivery, cancelled va refund_pending summalari tushumga qo'shilmaydi. Bir nechta payment yozuvi dona/summani ko'paytirmasligi shart.
- Joriy fizik qoldiq, rezerv, mavjud = stock-reserved; davrdagi jo'natilgan va qaytarilgan dona alohida ustunlar. Vaqt bo'yicha qoldiq kerak bo'lsa ochilish qoldig'i va jurnal asosida hisoblanadi.
- “Sotilmagan”: tanlangan davrda haqiqiy savdo yozuvi bo'lmagan mahsulot (barcha variantlar yig'indisi); umr bo'yi sotilmagan degani emas. Davr Asia/Tashkent chegaralari, savdo uchun paid_at, qaytarish uchun qaytarish sanasi aniq ko'rsatiladi.
- Test: davrdan tashqari savdo, nol savdo, ko'p variant, ko'p payment, to'lanmagan/bekor/refund va qisman qaytarish.

## 6. Boshqaruvni yakunlash va brauzer qabul testi — rejalashtirilgan

- Superadmin tizim sozlamalari: yetkazish hududi/tarifi, tasdiqlangan matnlar, katalog qoidalari; versiya va audit. Sirlar boshqaruv jadvali/jurnalida ko'rsatilmaydi.
- Jurnal filtrlari/eksport, hisobot vakolati, pagination, mobil admin, klaviatura/fokus, PWA maxfiylik va to'liq xarid oqimi.
- SMTP, oferta/maxfiylik, qaytarish qoidalari va ishlab chiqarish muhiti sozlamalari; real ishga tushirish alohida dalillar bilan.

## Har bosqich uchun bajarish tartibi

1. Asl bazaning o'qish rejimidagi fingerprinti va izolyatsiyalangan backup/nusxa.
2. Qo'shimcha, takror ishga tushiriladigan migratsiya avval nusxada; eski ustun/yozuvlar va IDlar saqlanadi. Runtime import asl bazaga yozmaydi.
3. Musbat/salbiy HTTP, DB invariantlari, vakolat va rollback testlari. Brauzer sinovi alohida belgilanadi.
4. REVIEW_REPORT.md va reja holatini yangilash, maxfiy ma'lumotsiz lokal commit.
5. Asl bazaga migratsiya bu ishda bajarilmaydi; sinov serveri doim alohida HAO_DB_PATH bilan ishlaydi.
