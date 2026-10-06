# Final katalog: takroriy qabul tekshiruvi — 2026-10-06

`final-catalog-20261006`, alohida `.audit/final-work` worktree. Ushbu natijalar avvalgi hisobotni to‘ldiradi; productionga tarqatish bajarilmadi.

## Ochish uchun havolalar

- [Sinov sayti](http://127.0.0.1:61460/), [katalog](http://127.0.0.1:61460/katalog).
- [Kategoriya admini kirishi](http://127.0.0.1:61460/kirish?next=/admin/categories).
- [Operator kirishi](http://127.0.0.1:61460/kirish?next=/admin/products).
- [Omborchi kirishi](http://127.0.0.1:61460/kirish?next=/admin%3Fview%3Dwarehouse).
- [Superadmin kirishi](http://127.0.0.1:61460/kirish?next=/admin/users).
- Mavjud kirish ma’lumotlari faqat lokal `.audit/action-browser-20261006-012021/ADMIN_LOGIN.txt` va `LOGIN.txt` da. Hisobotda va Gitda parol yo‘q. Boshqa rol bilan ochiq sessiya bo‘lsa, chiqib tegishli mavjud hisob bilan kiring.

## Brauzerda bajarilgan

Microsoft Edge (headless, haqiqiy DOM tugmalari/CDP), mavjud hisoblar, faqat sinov bazasi. Dalil: [result.json](.audit/action-browser-20261006-012021/browser-1791260833982/result.json), `passed=true`. Mahsulot 232, variant 98, buyurtma 24.

| Jarayon | Natija va dalil |
|---|---|
| Admin kategoriya/xususiyatlar | Brend, O‘lcham, Rang yaratildi. Brend nomi «Mahsulot brendi»ga tahrirlandi, qayta ochilganda saqlandi; `brend` kaliti o‘zgarmadi. |
| Operator blankasi | Kategoriya maydonlari avtomatik chiqdi. Brend TEST, variant 42/qora kiritildi. SKU va shtrix-kod alohida saqlandi; MXIK alohida, bo‘sh/unverified qoldi. Qoralama katalogga chiqmagan. |
| Surat va nashr | Ikki sun’iy test tasviri yuklandi, dalil qaydi bilan test kartasi nashr qilindi. Bosh sahifa va katalogda ko‘rindi. Bu haqiqiy tovar surati qabuli emas. |
| Xaridor | Variant tanlash, galereya, savat, checkout bajarildi. Summa server yozuviga teng: 25 000 + sun’iy yetkazish 17 000 = 42 000 so‘m. |
| Operator → ombor | Aynan mavjud omborchi tanlandi; bitta topshiriq yaratildi. Xaridor profilida «Yig‘ilyapti» ko‘rindi. |
| Omborchi | Qadoqlandi → Jo‘natildi → Yetkazildi tugmalari bajarildi. Xaridor profilida yakuniy holat ko‘rindi. |
| Superadmin | Audit, huquqlar va hisobot sahifalari ochildi, turli kengliklarda tekshirildi. |

Har bosqichda bazadan faqat o‘qib olingan sakkiz checkpoint `result.json` ichida. Summalar bazada tiyin, jadvalda so‘m:

| Bosqich | Qoldiq | Rezerv | Buyurtma summasi |
|---|---:|---:|---:|
| Qoralama / nashr | 0 | 0 | — |
| Ombor kirimi | 4 | 0 | — |
| Checkout | 4 | 1 | 42 000 |
| Omborga topshirish | 4 | 1 | 42 000 |
| Qadoqlash | 4 | 1 | 42 000 |
| Jo‘natish | 3 | 0 | 42 000 |
| Yetkazish | 3 | 0 | 42 000 |

Tarix aynan `new → warehouse → packing → shipped → delivered`. Bitta kirim, bitta rezerv, bitta jo‘natish yozuvi. To‘lov `cash_on_delivery` bo‘lib qoldi, `paid` bo‘lmadi. Yetkazish va to‘lov alohida.

Brauzer sessiyalaridan yuborilgan oltita vakolatsiz POST serverda rad etildi: kategoriya admini mahsulot yaratishi 403; operator kategoriya yaratishi 403; operator qoldiq o‘zgartirishi 403; omborchi va xaridor mahsulot tahriri 403; operator qadoqlash o‘tishi 422. Faqat tugmalar yashirilishi bilan cheklanilmadi.

## Ekranlar va suratli dalillar

320, 360, 390, 768, 1280 px: 16 sahifa/bo‘lim × 5 kenglik = **80 tekshiruv**. 390 va 1280 px uchun 32 surat. Karta, galereya, zoom, touch, slaydni boshlash/to‘xtatish va reduced-motion tekshirildi. Savat rasmi mobilda 80×80, kompyuterda 96×96 px, yuklangan. Haqiqiy telefon apparatida sinov bajarilmadi.

| Sahifa | Telefon kengligi | Kompyuter |
|---|---|---|
| Kategoriya | [390](.audit/action-browser-20261006-012021/browser-1791260833982/category-admin-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/category-admin-1280.png) |
| Operator blankasi | [390](.audit/action-browser-20261006-012021/browser-1791260833982/operator-editor-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/operator-editor-1280.png) |
| Suratlar | [390](.audit/action-browser-20261006-012021/browser-1791260833982/operator-photos-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/operator-photos-1280.png) |
| Variant/SKU/shtrix-kod | [390](.audit/action-browser-20261006-012021/browser-1791260833982/operator-variants-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/operator-variants-1280.png) |
| MXIK | [390](.audit/action-browser-20261006-012021/browser-1791260833982/operator-codes-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/operator-codes-1280.png) |
| Bosh sahifa | [390](.audit/action-browser-20261006-012021/browser-1791260833982/home-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/home-1280.png) |
| Katalog | [390](.audit/action-browser-20261006-012021/browser-1791260833982/catalog-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/catalog-1280.png) |
| Mahsulot | [390](.audit/action-browser-20261006-012021/browser-1791260833982/product-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/product-1280.png) |
| Savat | [390](.audit/action-browser-20261006-012021/browser-1791260833982/cart-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/cart-1280.png) |
| Operator buyurtmalari | [390](.audit/action-browser-20261006-012021/browser-1791260833982/operator-orders-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/operator-orders-1280.png) |
| Xaridor: yig‘ilyapti | [390](.audit/action-browser-20261006-012021/browser-1791260833982/customer-picking-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/customer-picking-1280.png) |
| Ombor | [390](.audit/action-browser-20261006-012021/browser-1791260833982/warehouse-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/warehouse-1280.png) |
| Xaridor: yetkazildi | [390](.audit/action-browser-20261006-012021/browser-1791260833982/customer-delivered-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/customer-delivered-1280.png) |
| Audit | [390](.audit/action-browser-20261006-012021/browser-1791260833982/superadmin-audit-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/superadmin-audit-1280.png) |
| Huquqlar | [390](.audit/action-browser-20261006-012021/browser-1791260833982/superadmin-rights-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/superadmin-rights-1280.png) |
| Hisobot | [390](.audit/action-browser-20261006-012021/browser-1791260833982/reports-390.png) | [1280](.audit/action-browser-20261006-012021/browser-1791260833982/reports-1280.png) |

## Tuzatish va avtomatik regressiya

- `catalog_wizard.py`: SKU va shtrix-kod yoniga sodda o‘zbekcha izoh/misol; SKU, shtrix-kod, MXIKni aralashtirmaslik tushuntirildi.
- `tools/browser_final.mjs`, `tools/test_browser.mjs`: haqiqiy bosishdan oldin joylashuv barqarorlashishini kutish, tahrir/qayta ochish, endpoint rad javoblari, profil statuslari, rasm o‘lchami va fokuslangan surat dalillari.
- `tools/acceptance_snapshot.py`: shaxsiy ma’lumotsiz, read-only baza checkpointlari.
- `tools/test_final_catalog.py`: **6/6** (`.audit/actions-3d11c8c3107a`).
- `tools/test_role_workflow.py`: **9/9** (`.audit/actions-d7dc8b34520a`). Jami shu safar qayta bajarilgan **15 test**. Avvalgi 47 test qayta bajarildi deb hisoblanmaydi.
- Dastlabki ikki browser urinishida avtomatlashtirish muammosi bo‘ldi: layout barqarorlashmasdan bosish va desktop savatiga noto‘g‘ri 80 px chegara qo‘yish. Tuzatilgan sinov to‘liq o‘tdi; mavjud 96 px desktop CSS o‘zgartirilmadi.

## Saqlangan ma’lumotlar va chegaralar

Yakuniy read-only tekshiruv: asl `haomarket.db` barcha jadval/qatorlari `.audit/final-backup-20261006/original.db` ga teng. Sinov hisoblari va butsa 225 qayta ishga tushirish oldidagi nusxaga teng. Yangi hisob/rol/parol yo‘q. Asosiy worktree Git holati toza.

Sinov PID 32888, port 61460, baza `.audit/final-work/.audit/action-browser-20261006-012021/haomarket.db`. Eski ommaviy PID 27172, port 59305, baza `.audit/action-browser-20261002-140542/haomarket.db`, base URL `https://haomarket.uz`; unga yangi kod tarqatilmadi. Ikkala lokal server HTTP 200; ikkala jarayonda Click va hosted flaglari **0**. `.env` o‘zgartirilmadi, haqiqiy to‘lov boshlanmadi.

## Ochiq bandlar

- **Ma’lumot kutilmoqda:** haqiqiy mahsulot surati, mahsulotga mosligi va foydalanish huquqi dalili. Butsa 225 saqlangan, lekin uning haqiqiy yuklangan surati yo‘q. Sun’iy rasmli test real mahsulot qabuli emas.
- **Ma’lumot kutilmoqda:** haqiqiy MXIK/shtrix-kod va zarur sertifikatlar; savdo/qaytarish shartlari, haqiqiy yetkazish hududi/tarifi/muddati, sotuvchi/fiskal ma’lumotlar. Sun’iy tarif production tarifi emas.
- **Tashqi qabul kutilmoqda:** Click provider/sandbox, fiskal xizmat, avval ko‘ringan secretlarni yangilash; Click o‘chiq qoladi.
- **Tekshirilmagan:** jismoniy telefonda qabul va PWA o‘rnatish. Viewport/touch emulyatsiyasi o‘rnatish sinovi emas.
- **Rejada ochiq:** production server va sessiya ishlashi, deploy qabul bosqichi. Avvalgi ochiq bandlar bekor qilinmadi.
