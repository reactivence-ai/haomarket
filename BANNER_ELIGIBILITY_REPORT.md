# 2026-10-09 — bannerga mos mahsulotlar orasidan eng yangi beshtagacha

LAN: http://192.168.19.100:63473/

Tanlash tartibi: barcha faol asosiy assortiment → manbasi tekshirilgan mahsulot surati → paypoqni chiqarish → sifat/o‘lcham va keng kesilishga moslik → `created_at DESC, id DESC` → ko‘pi bilan5. Oldingi mahsulotlar ham ko‘riladi; `updated_at` tartibga ta’sir qilmaydi. Nomos mahsulotlar bilan son to‘ldirilmaydi. Adminning qo‘lda tanlash paneli yoki yangi jarayon qo‘shilmadi.

Hozir tanlanganlar:

| ID | Mahsulot | LAN brauzer natijasi |
|---|---|---|
| 19 | Paxtali beysbolka | 1280/390px: tanib bo‘ladigan surat, cover, o‘qiladigan shior; CTA shu mahsulotni ochdi |
| 18 | Klassik charm kamar | 1280/390px: kamar va to‘qa ko‘rinadi; CTA shu mahsulotni ochdi |
| 17 | Minimalistik bel sumkasi | 1280/390px: sumka shakli/fermuari ko‘rinadi; CTA shu mahsulotni ochdi |

#22 Yumshoq paypoq faqat bannerga kiritilmaydi; oddiy katalogdagi karta saqlandi. #20 sharfning tik surati keng bannerda mato detaliga aylangani uchun chiqarildi. Oldingi kiyimlarning mavjud tik rasmlari ham ehtiyotkor kesilish chegarasidan o‘tmadi; ularning kartalari, rasmlari va ma’lumotlari o‘zgarmadi. Shu sabab hozir3 slayd; sun’iy nusxa yoki majburiy beshlik yo‘q.

Texnik mezonlar: tur `attributes_json` ichidagi mavjud tur kalitlari, kategoriya/ota kategoriyadan olinadi; turi bo‘sh eski yozuvlarda nom ham ishlatiladi. Sinov mahsulotlari esa avvalgidek aniq provenance belgisi orqali chiqariladi. Surat kamida960×600; keng hero1400×420 kesilishida umumiy mahsulot surati balandligining kamida48% saqlanishi kerak. Beysbolka/kamar/sumka kabi ixcham shakllar uchun23% chegara qo‘llanadi; barcha aksessuarlarga umumiy istisno berilmaydi. Bu geometrik ehtiyotkor filtr, rasm mazmuni yoki haqiqiy sotuv tasdig‘ini avtomatik beradigan tizim emas. Joriy uchta slaydning mazmuni alohida vizual ko‘rib chiqildi.

**PASS:** 6 tegishli avtomatik test (`test_banner_selection.py`:4, `test_banner_composition.py`:2), filtrlash limitdan oldin, eski mos nomzodlar, tahrir vaqti ta’sir qilmasligi,5dan kam holat, paypoq/sifatsiz surat rad etilishi va aksessuarlar saqlanishi.

Brauzer dalili: [natija](.audit/action-browser-20261008-160951/browser-1791542309034/result.json), [barcha skrinshotlar](BANNER_ELIGIBILITY_GALLERY.html). Haqiqiy LAN DOM,1280/390px, barcha3 slayd,6 haqiqiy CTA bosishi va oxiridan boshiga avtomatik qaytish. Paypoqning oddiy katalogda qolishi ham haqiqiy sahifada tekshirildi. Jismoniy telefon — **TEKSHIRILMAGAN**.

Runtime o‘zgarishi faqat `banner_selection.py`da. CSS, hero shakli/cover/shior/tugma, karusel JS, kategoriya/katalog kartalari va Click sozlamalari o‘zgarmadi. Baza yoki rasm fayllariga tahrir kiritilmadi.
