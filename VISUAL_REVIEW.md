# Tayyor ko‘rinish qabuli — 2026-10-06

Asos: `dd9cea0`; faqat ko‘rinishdagi uch tuzatish qo‘shildi. Ishlayotgan ommaviy saytga tarqatilmadi.

## Dizayn bilan solishtirish

| Kelishuv | Amalda ko‘rilgan holat |
|---|---|
| Sodda, mahsulotga urg‘u berilgan bosh sahifa | Qidiruv, bitta tanlangan mahsulot, kategoriya va kartalar. Telefonning yuqori/bosh bo‘shliqlari qisqartirildi. Sun’iy mahsulot nomlari va rasmlar haqiqiy assortiment emas. |
| Ixcham kartalar | Desktop bir nechta ustun; mobilda rasm balandligi kamaytirildi, nom/narxga tezroq yetiladi. Mahsulot tafsilotidagi katta rasm saqlandi. |
| Menyu va ikonkalar | Katalog, sevimlilar, kabinet va savatning mavjud SVG ikonkali menyusi. Yangi menyu yaratilmagan. |
| Qulay galereya | Surat almashtirish va kattalashtirish/yopish real Edge tugmalari bilan sinovdan o‘tdi. |
| Kam qadamli admin | Mavjud yagona mahsulot muharriri va bo‘lim havolalari saqlandi. Sarlavhadagi texnik rol nomlari o‘zbekchalashtirildi; vakolatlar o‘zgarmadi. |

Fayllar: `assets/marketplace.css`, `server.py`; ko‘rinish sinovi `tools/test_browser.mjs`. Faqat ko‘rinish, galereya va savatga qo‘shish tekshirildi; buyurtma/status/Click testlari qayta bajarilmadi. Birinchi screenshot urinishida sinov variantni tanlamagani uchun savatga qo‘sha olmadi; avtomatlashtirish aniq mavjud variantni tanlashga tuzatildi. Bu ilova xatosi deb qayd etilmadi.

## Aniq biznes maydonlari

Qiymatlarni egasi tasdiqlashi kerak; noma’lum maydonlarga taxmin yoki nol yozilmaydi.

| Panel | Kerakli maydonlar |
|---|---|
| Operator `/admin/products` | Har mahsulot uchun nom, kategoriya, tavsif, manba/yetkazib beruvchi, o‘lchov birligi; kategoriya belgilagan brend/material va boshqa xususiyat qiymatlari. |
| Suratlar | Mahsulot IDsi, aynan shu mahsulot/rangga mos fayllar, asosiy surat/tartib, surat manbasi va foydalanish huquqi/moslik dalili. |
| Variantlar | O‘lcham/rang/boshqa variant qiymatlari, noyob SKU, narx (so‘m), mavjud bo‘lsa haqiqiy shtrix-kod. |
| Tasnif va savdo | `mxik`, `mxik_name`, `mxik_unit`, `mxik_source`, tekshiruv holati `mxik_status`; `trade_state`, `trade_evidence`; tasdiqlangan bo‘lsa `tax_rate`. Tasnif/QQS/sertifikatni egasi tekshirib beradi. |
| Ombor | Har SKU bo‘yicha kirim soni, kirim yoki tuzatish sababi; qaytarishda holat va sabab. Rezervni qo‘lda haqiqiy qoldiq deb kiritmang. |
| `/admin/delivery` | Hudud `name`, faollik `active`; har usul `name`, `region_id`, `fee` (butun so‘m), `eta` (muddat), faollik, o‘zgartirish sababi. Xizmat ko‘rsatilmaydigan manzillar ham aniqlashtirilsin. |
| `/admin/settings` | `seller_details`: yuridik nom/rekvizit va aloqa; `terms`: savdo/to‘lov/bekor qilish; `returns`: muddat, holat, istisnolar, xarajat va yetkazish haqini qaytarish; `privacy`: maqsad, saqlash muddati va murojaat; `warranty`: kafolat. |
| Qo‘shimcha matnlar | Zarur bo‘lsa `catalog_notice`, `delivery_notice`. Yetkazish matni tarif jadvali o‘rnini bosmaydi. |

## Tekshirilmagan va kutilayotgan

- Haqiqiy fotosurat/huquq va yuqoridagi biznes qiymatlari — **ma’lumot kutilmoqda**. [ID va nomlar](MISSING_REAL_PHOTOS.md), [barcha saqlangan yo‘llar](PHOTO_REVIEW_20261006.md).
- Jismoniy telefon, OS/PWA o‘rnatish — **tekshirilmadi**; suratlar 390/1280 px Edge emulyatsiyasi.
- Production server/sessiya qabuli va deploy — **tekshirilmadi**, oldingi reja saqlandi.
- Click ikkala flag 0; konfiguratsiya/provider/to‘lovga tegilmadi.
- Yangi hisob/rol yo‘q, baza sxemasi yoki mavjud mahsulot rasmlari o‘zgartirilmadi. Zaxira `.audit/visual-backup-1791262679`; restart ham nusxa oldi.

Joriy sayt/surat havolalari va yakuniy ko‘rinish natijasi quyida qayd etiladi.

## Amalda ochilgan sahifalar va suratlar

40 ta ko‘rinish tekshiruvi PASS; so‘ng faqat mahsulot sarlavhasi uchun 5 ta qayta tekshiruv PASS. Jami 16 yakuniy surat. Galereya: [VISUAL_GALLERY.html](VISUAL_GALLERY.html).

| Sahifa | Aniq URL | Telefon | Kompyuter |
|---|---|---|---|
| Bosh sahifa | http://127.0.0.1:61460/ | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/home-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/home-1280.png) |
| Katalog | http://127.0.0.1:61460/katalog | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/catalog-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/catalog-1280.png) |
| Mahsulot | http://127.0.0.1:61460/mahsulot/mahsulot-902eb6a7f676133c-233 | [Surat](.audit/action-browser-20261006-012021/browser-1791262888258/product-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262888258/product-1280.png) |
| Savat | http://127.0.0.1:61460/savat | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/cart-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/cart-1280.png) |
| Admin - Kategoriyalar | http://127.0.0.1:61460/admin/categories | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/admin-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/admin-1280.png) |
| Operator | http://127.0.0.1:61460/admin/products?edit=233 | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/operator-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/operator-1280.png) |
| Omborchi | http://127.0.0.1:61460/admin?view=warehouse&status=delivered | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/warehouse-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/warehouse-1280.png) |
| Superadmin | http://127.0.0.1:61460/admin/audit | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/superadmin-390.png) | [Surat](.audit/action-browser-20261006-012021/browser-1791262771383/superadmin-1280.png) |

Dalil: .audit/action-browser-20261006-012021/browser-1791262771383/result.json va .audit/action-browser-20261006-012021/browser-1791262888258/result.json.

Yakuniy saqlanish: asl baza barcha qatorlari oldingi original zaxiraga teng; sinov users/products/variants/images/orders/items yangi zaxiraga teng. Sinov PID 12444, ommaviy PID 27172; ikkala Click flag har ikkala jarayonda 0.
