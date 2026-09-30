# HAO Market P0 tuzatishlari

> Tarixiy dalil. Joriy yagona holat FINAL_STATUS.md da; eski ishga tushirish yoki ochiq-band ko‘rsatmalari o‘rniga MIGRATION_RUNBOOK.md va IMPLEMENTATION_PLAN.md dan foydalaning.

## Zaxira

`backups/p0-20260923-155026/` ichida `code.zip`, mustaqil `haomarket.db`, `sha256.json` va `RESTORE.txt` bor. Arxiv tekshirildi, baza `integrity_check` natijasi `ok`. Arxiv mahalliy konfiguratsiyani ham saqlaydi; uni tarqatmang.

Qayta tiklash: serverni to?xtating, joriy fayllarni alohida saqlang, `code.zip` ni loyiha ildiziga oching. Baza tiklashdan oldin joriy `.db`, `-wal`, `-shm` fayllarini birga boshqa joyga saqlang; so?ng zaxiradagi mustaqil `haomarket.db` ni qaytaring. Eski sidecar fayllarini tiklangan bazaga qo?shmang. Zaxiradan tiklash zaxiradan keyingi o?zgarishlarni ortga qaytaradi.

## Nima o?zgardi

- `server.py`: statik GET/HEAD faqat tasdiqlangan CSS/JS va mahsulot/kategoriya rasmlarini beradi. Qolgan loyiha fayllari, zaxiralar va testlar HTTP orqali ochilmaydi.
- Backend URL-encoded va brauzer yuboradigan multipart formalarni qabul qiladi. Fayl yuklash va juda katta/noto?g?ri formalar rad etiladi.
- Checkout serverda haqiqiy savatdan yaratiladi. Eski `restored/rasmiylashtirish.html` nusxasi faol checkout uchun ishlatilmaydi.
- Faqat joriy xaridorning saqlangan manzili tanlanadi; uning manzili, qabul qiluvchisi va telefoni buyurtmaga yoziladi. Yangi manzil ham kiritish mumkin; u buyurtmaga yoziladi, profilga avtomatik saqlanmaydi.
- Manzilsiz buyurtma yaratilmaydi. Click/Payme faol variant sifatida ko?rsatilmaydi va majburan yuborilsa ham qabul qilinmaydi. Faqat yetkazilganda naqd to?lash qolgan.

## Test

Loyiha papkasida: `python -B tools/test_p0.py`

8 test guruhi: statik GET/HEAD cheklovlari, multipart savat va miqdor, CSRF, noto?g?ri/kattalashgan forma, dinamik checkout summasi, naqd to?lov, manzil egaligi/majburiyligi, yangi va saqlangan manzilni yozish. Mavjud savat va integrity testlari ham bajariladi. Sinov faqat `.audit` ichidagi sun?iy bazani ishlatadi; asl baza ishlatilmaydi.

## Saytda tekshirish

1. Eski serverni odatdagi usul bilan to?xtating va loyiha papkasida `python server.py` orqali qayta ishga tushiring. Terminaldagi lokal URL ni oching. Startup avvaldan mavjud sxema/demo tayyorlash amallarini bajaradi.
2. Mahsulotni savatga qo?shing, miqdorni +/? bilan o?zgartiring. Summalarni solishtiring.
3. Xaridor sifatida kiring, profilga saqlangan manzil qo?shing. Checkout da shu manzil va to?g?ri summani tekshiring.
4. Yangi manzil tanlab manzilni bo?sh qoldiring: tushunarli xabar chiqishi, buyurtma yaratilmasligi kerak.
5. Test buyurtmasida saqlangan yoki yangi manzil bilan tasdiqlang. Buyurtma tafsilotida manzil va summa to?g?ri bo?lsin. Bu qadam ishlayotgan bazada haqiqiy buyurtma yozuvini yaratadi.
6. Click/Payme faol tanlov bo?lmasin. `.env`, `/haomarket.db`, `/server.py`, `/tools/test_p0.py` HTTP orqali ochilmasin.

## Qolgan ishlar

P1 masalalari ushbu ish doirasidan tashqarida: sotuvchi manfiy narxi/faollik keshi, ayrim Unicode xato javoblari, sessiya/parol himoyalari, variant tanlash, ombor izchilligi, SMTP va haqiqiy to?lov/yetkazish integratsiyalari. Brauzerda vizual E2E audit bajarilmagan; HTTP testlari brauzerning multipart formatini takrorlaydi.
