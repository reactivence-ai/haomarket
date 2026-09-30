# HAO Market P1 natijalari

> Tarixiy dalil. Joriy yagona holat FINAL_STATUS.md da; eski ishga tushirish yoki ochiq-band ko‘rsatmalari o‘rniga MIGRATION_RUNBOOK.md va IMPLEMENTATION_PLAN.md dan foydalaning.

## Zaxira va ma'lumotlar

P0 kod arxivi va asosiy baza yaxlitligi tekshirildi. Eski manifestdagi vaqtinchalik SQLite -shm fayli checksum farqi asosiy baza buzilishi emas; asosiy DB va ZIP checksum mos.
Yangi zaxira: `backups/p1-20260923-160547/` (`code.zip`, `haomarket.db`, `sha256.json`).
Yakuniy solishtirish: asl bazaning barcha 14 jadvali P1 oldidagi zaxira bilan bir xil. P1 yozuvli testlari `.audit` ichidagi vaqtinchalik BAZA NUSXASIDA bajarildi; test ma'lumotlari faqat nusxaga yozildi.

## Tuzatishlar

1. Musbat va chegaralangan narx yaratish/tahrirlashda majburiy. Mahsulot faolligi va narxi sahifa, savat va checkout uchun bazadan tekshiriladi. Eskirgan statik mahsulot sahifasiga fallback olib tashlandi.
2. Variant tanlash majburiy. Boshqa mahsulot varianti yoki noma'lum ID almashtirilmaydi, rad etiladi. Savat kaliti product:variant; buyurtmada variant, o'lcham va rang saqlanadi. Qo'shish, miqdor o'zgarishi, tezkor xarid va checkout qoldiqni tekshiradi.
3. Checkout rezervi va status amallari BEGIN IMMEDIATE tranzaksiyalarida. Jo'natishda variant va umumiy ombor qoldig'i, rezerv, harakat jurnali va status tarixi izchil o'zgaradi. Bekor qilish rezervni bo'shatadi; to'lanmagan to'lov cancelled, avval paid bo'lgan to'lov refund_pending bo'ladi. Haqiqiy refund integratsiyasi bu ishda qo'shilmagan.
4. Bloklangan hisob login va faol sessiyada rad etiladi. Parol almashtirish/tiklash barcha eski sessiyalarni bekor qiladi. Sessiya parol/email iziga ham bog'langan. Email almashganda tasdiqlash bekor bo'ladi, eski tokenlar yaroqsizlanadi va yangi tasdiqlash talab qilinadi.
5. UTF-8 HTML/JSON xatolari standart HTTP status matni bilan beriladi. SQLite ziddiyat/bandlik holatlari mos 409/503 bilan qaytadi.
6. Sotuvchi tushumi faqat paid to'lovli, bekor qilinmagan buyurtmalardan olinadi. Yetkazildi statusi pul olinganini tasdiqlamaydi; avtomatik paid qilinmaydi.

## Testlar

`python -B tools/test_p1.py`: 10/10 o'tdi.
- Narx va nofaol mahsulot.
- Aniq variant va qoldiq.
- Buyurtma hayot sikli va takroriy statusni rad etish.
- Ko'p mahsulotli amalda xato chiqsa to'liq rollback.
- Bloklangan hisob, bir nechta sessiya va parol.
- Parol tiklash va email almashtirish.
- Unicode HTML/JSON xatolari.
- Sotuvchi tushumi filtri.
- Parallel checkout: 1 dona uchun faqat bitta muvaffaqiyatli buyurtma.
- Qayta tasdiqlash, tokenni takror ishlatish va boshqa mahsulot varianti.

`python -B tools/test_p0.py`: 8/8 o'tdi. Ichida mavjud savat va integrity tekshiruvlari ham o'tdi. Savat testi endi UI dagi aniq mavjud variantni tanlaydi.

Brauzerda tekshirilmagan. Bu natijalar HTTP va baza testlaridir.

## Qo'lda tekshirish

Bularni alohida sinov bazasida bajaring:
- Sotuvchida 0/manfiy narx rad etilishi va nofaol mahsulot havolasi 404.
- Mahsulotda o'lcham/rang tanlash, savat miqdori, checkout va buyurtmada aynan shu variant.
- Qoldiq yetmaganida tushunarli xabar.
- Operator/omborchi status ketma-ketligi; jo'natish va bekor qilishda qoldiq.
- Ikki brauzer sessiyasi: birida parol almashtirish ikkinchisini ham chiqarishi.
- Bloklangan hisob va emailni qayta tasdiqlash.
- Sotuvchi tushumida pending/cancelled hisoblanmasligi.

Eski serverni to'xtatib yangi kod bilan qayta ishga tushirish kerak. Ushbu ishda asl bazali server ishga tushirilmadi.

## Cheklovlar

Haqiqiy SMTP, Click/Payme, refund, naqd pul qabul qilinganini alohida tasdiqlash interfeysi va kuryer integratsiyasi qo'shilmagan. Email tekshiruvi token mexanizmi sinovdan o'tdi, haqiqiy pochta yetkazilishi emas. Eski bazada avvaldan qolgan tarixiy noto'g'ri yozuvlar avtomatik qayta yozilmadi. O'zgartirishlar yangi amallarni nazorat qiladi.
