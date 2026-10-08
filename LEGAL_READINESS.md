# Savdo va fiskal tayyorgarlik — 2026-10-08

## Ushbu bosqichdagi rasmiy manbalar tekshiruvi

Soliq qo‘mitasining [MXIK va o‘lchov birligi haqidagi xabari](https://gov.uz/oz/soliq/news/view/19440) noto‘g‘ri kod/birlik aylanma va tannarx ma’lumotlarini buzishini qayd etadi. [Chek tuzatish yo‘riqnomasi](https://gov.uz/oz/soliq/news/view/32233) MXIK, birlik, miqdor, komitent STIRi, to‘lov turi va QQS ma’lumotlarini ajratadi. Bu xabarlar barcha tovarlarga bitta QQS stavkasi qo‘llash yoki kodni taxmin qilish uchun asos emas. SKU/shtrix-kod/MXIK alohida qoldi; namuna mahsulotlarda rasmiy kod va soliq stavkasi o‘ylab topilmadi.

[O‘RQ-792 sahifasi](https://lex.uz/uz/docs/-6213382) ochildi, ammo 08.10.2026 sanasiga cheklangan versiya vositada ochilmadi; sahifada 12.12.2026 kelajak tahriri ham bor. Shu sabab bu qayd aniq sanaga oid to‘liq huquqiy qabul hisoblanmaydi. Quyidagi jadvaldagi aniq moddalar va mahsulotga tatbiq masalasi ishga tushirishdan oldingi mas’ul tekshiruvda qoladi.

**Kutilayotgan aniq ma’lumotlar:** yuridik nom/STIR/manzil/aloqa, soliq maqomi va tegishli stavka/imtiyoz, har haqiqiy mahsulotning rasmiy MXIK nomi va birligi, kerak bo‘lsa shtrix-kod/markirovka/sertifikat, tasdiqlangan oferta/kafolat/qaytarish shartlari, fiskal xizmat rekvizitlari va qabul sinovi. Bularning bo‘shligi kod bilan avtomatik to‘ldirilmaydi.

Bu texnik tekshiruv jadvali; barcha mahsulotlar qonuniy tasdiqlangan degani emas. Uzum yo‘riqnomasi platforma tajribasi, davlat qonuni emas. Lex sahifalarida kelajak tahrirlari ham bor; ishga tushirish sanasidagi tahrir va aniq assortiment bo‘yicha mas’ul tekshiruvi zarur. Sana bilan cheklangan Lex havolalarini olish vositasi bu safar ochmadi.

| Talab / jarayon | Rasmiy manba | Koddagi holat | Tashqi qabul / ma’lumot |
|---|---|---|---|
| Sotuvchi, tovar va oferta haqida ma’lumot | [O‘RQ-792, 9 va 16-moddalar](https://lex.uz/docs/-6213382), [221-I](https://lex.uz/docs/-4704) | `/admin/settings`: rekvizitlar, oferta, kafolat; bo‘sh matn ommaga chiqarilmaydi. Mahsulot tavsifi va kategoriya maydonlari bor | Yuridik nom, ro‘yxat/STIR, manzil, aloqa, tasdiqlangan oferta; tadbirkorlik maqomi tekshiruvi |
| Yakuniy narx va yetkazish | [O‘RQ-792, 21 va 25-moddalar](https://lex.uz/docs/-6213382) | Server mahsulot+yetkazishni hisoblaydi, buyurtmada narx/manzil/usul nusxasi saqlanadi | Haqiqiy hudud, tarif va muddat; sinov tarifi haqiqiy taklif emas |
| Qaytarish, nuqson va kafolat | [221-I](https://lex.uz/docs/-4704) | Qaytarish miqdori, omborga kirim va pul qaytarish alohida. Shartlar/kafolat matni sozlanadi | Mahsulotga tatbiq etiladigan tartib va muddat; barcha mahsulotlarga bir xil va’da yo‘q |
| Shaxsiy ma’lumotlar | [O‘RQ-547](https://lex.uz/docs/-4396419) | Server vakolatlari, CSRF, sessiya bekor qilish va shaxsiy sahifalarning no-store himoyasi mavjud | Qayta ishlash asosi, saqlash muddati, bazani joylashtirish/ro‘yxatga olish talabi, maxfiylik matni va production infratuzilmasi qabul qilinmagan |
| MXIK va o‘lchov birligi | [Soliq: milliy katalog](https://gov.uz/oz/soliq/news/view/14301), [Soliq-servis xizmati](https://api.soliq-servis.uz/taxservices/milliy-tasnif/) | ID, SKU, variant shtrix-kodi, mahsulot MXIK/rasmiy nom/birlik/manba/tekshiruv holati alohida. Buyurtma satrida kodlar nusxasi saqlanadi | Katalogda qo‘lda solishtirish mumkin; API xizmati e’lon qilingan, lekin chaqiriladigan endpoint, autentifikatsiya va shartnoma tasdiqlanmagan. API orqali tekshirildi degan holat yo‘q |
| Soliq stavkasi | [Soliq: chek tarkibi va tuzatish](https://gov.uz/oz/soliq/news/view/32233) | QQS metama’lumoti ixtiyoriy, avtomatik umumiy stavka yo‘q; checkout narxiga taxminiy soliq qo‘shilmaydi | Sotuvchining soliq maqomi, mahsulot stavkasi/imtiyozi va narx tarkibini hisobchi tasdiqlashi kerak |
| Fiskal chek | [VMQ-943](https://lex.uz/docs/-4603329) | Buyurtmada `fiscal_status=not_configured`; UI: «sozlash talab etiladi». To‘lov bu holatni o‘zgartirmaydi | Fiskal xizmat/shartnoma, kassa rekvizitlari, sotish/bekor/qaytarish cheklarining provider sinovi yo‘q |
| Markirovka | [VMQ-833](https://lex.uz/docs/-5205248), [VMQ-148](https://lex.uz/acts/-5936141), [VMQ-149](https://lex.uz/ru/docs/5937842) | Faqat tegishli kategoriya blankasida talab maydoni qo‘shiladi; oddiy barcode markirovka kodi hisoblanmaydi | Aniq tovar guruhi/ro‘yxat va amaldagi muddat; Asl Belgisi integratsiyasi amalga oshirilmagan |
| Litsenziya, sertifikat, cheklov | [O‘RQ-792, 8-modda](https://lex.uz/docs/-6213382), [221-I](https://lex.uz/docs/-4704) | `review`/`allowed`/`documents`/`blocked` holatlari. Yangi kartochka review holatida chiqmaydi. Ruxsat yoki hujjat asosini saqlash majburiy; auditda mas’ul va vaqt bor | Aniq mahsulot hujjati va tegishli normani mas’ul tekshiradi. Dastur mahsulotni o‘zidan-o‘zi «qonuniy» deb tasdiqlamaydi |

## Amaliy qoida

1. Assortiment hali tekshirilmagan bo‘lsa `review`: qoralama saqlanadi, yangi mahsulot e’lon qilinmaydi.
2. Oddiy ruxsat etilgan tovar uchun mas’ul `allowed` ni tanlab tekshiruv asosini yozadi.
3. Sertifikat/litsenziya/markirovka tegishli bo‘lsa admin aynan o‘sha kategoriyaga zarur maydonlarni qo‘shadi; operator `documents` va dalillarni to‘ldiradi. Hujjat haqiqiyligini dastur tasdiqlamaydi.
4. Sotish taqiqlangan yoki asosi yetishmagan tovar `blocked`/`review` holatida qoladi. Avvalgi mahsulotlar migratsiyada o‘chirilmaydi yoki avtomatik tasdiqlanmaydi; eski assortimentni tekshirish alohida qabul bandi.
5. Olti blanka boshlang‘ich maydonlar to‘plami: admin ularni tahrirlaydi, tegishli maydonni majburiy qiladi. Blankadagi har bir maydon barcha mahsulotlarga qonunan majburiy degani emas.

## MXIK tanlash jarayoni

Operator kartochkadagi rasmiy katalog havolasini ochadi, aniq mahsulot bo‘yicha tasnifni topadi va kod, nom, birlik, manba havolasini kiritadi. «Qo‘lda solishtirildi» faqat shu ish bajarilganda tanlanadi. Format tekshiruvi kodning haqiqiyligini tasdiqlamaydi. Kategoriyaga bitta kod avtomatik biriktirilmaydi. Keyingi API adapteri uchun rasmiy endpoint/auth shartnomasi, ruxsat va eskirgan kodlarni yangilash tartibi olinishi kerak.

Click holati va uning tashqi bloklari [CLICK_READINESS.md](CLICK_READINESS.md) da. Fiskal chek bilan Click callback tasdig‘i birlashtirilmagan.
