# To‘rt bosqich yakuni — 2026-10-08

Sinov sayt: http://127.0.0.1:55600/

Kod: `final-catalog-20261006` worktree. Ishchi o‘zgarishlar bekor qilinmadi. Sinov DB: `.audit/action-browser-20261006-155842/haomarket.db`; jarayon muhiti shu yo‘lga mos, seed=0, Click=0/0. Yangi hisob/rol yoki parol almashtirish yo‘q. [Desktop/360/390 ekranlari](STAGES_GALLERY.html).

## Natija va dalil

| Bosqich | Amalga oshirilgan | Avtomatik tasdiq | Haqiqiy brauzer formalari |
|---|---|---|---|
| Mahsulot blankasi | Ko‘p tanlov, birlik, meros maydonlar; kategoriya o‘zgarishida eski xususiyatlar himoyasi; variant xatosi forma ichida, qiymatlar saqlanadi; qoralama suratini galereyadan olish, fayl/auditni saqlash | Yangi `test_stages.py`, mavjud draft/variant/rasm/schema/import testlari | Admin kategoriya/quyi kategoriya/andoza, operator qoralama/qayta ochish/MXIK xatosi/takroriy SKU/kategoriya rad etilishi; #244 surat yuklash, asosiy/tartib/almashtirish/olish; #250 e’lon/arxiv/qayta e’lon |
| Vakolat | Mavjud taqsimot saqlandi; yangi parallel panel yoki rol yaratilmagan | Endpointlar, boshqa omborchi buyurtmasi, oxirgi superadmin, eski sessiya, audit | Admin/operator/omborchi/xaridor taqiqlangan yozuvlari rad etildi; superadmin operator vakolatini vaqtincha olib, eski sessiyada 403 olindi va rol tiklandi |
| Buyurtma/ombor | Mavjud tranzaksiyali oqim qayta yaratilmadi; qoldiq/rezerv/tarix tekshirildi | Parallel oxirgi dona, handoff/jo‘natish/kirim replay, rollback, bekor/return/cash/refund | #37: xaridor → operator → aynan mavjud omborchi #11 → yig‘ish/qadoqlash/jo‘natish/yetkazish → qaytarish; #38: rezerv → bekor qilish. Har bosqich profilga chiqdi |
| Hisobot | Kategoriya/mahsulot filtri; mas’ul omborchi bo‘yicha buyurtma va moliya jamlanmasi; to‘langan/to‘lanmagan/qaytarilgan summa; buyurtma summasida yetkazish, mahsulot summasida alohida | To‘langan va qisman qaytarilgan, to‘lanmagan, bekor buyurtmalar; kategoriya/mahsulot/mas’ul; rol chegarasi DB bilan solishtirildi | Sana/mahsulot/kategoriya/omborchi GET formalari, moliyani omborchidan yashirish, #37/#38 raqamlari bilan DB/UI tengligi |

**31 tegishli avtomatik test PASS:** 25 mavjud regressiya va 6 yangi test. Yangi testlar yakuniy dalili `.audit/actions-ea57f9167dfb`; mavjud regressiya dalillari `actions-c2e55f6b6436`, `actions-2e92e8b202c6`, `actions-5787723df818`, `actions-c5f5511588b5`. Bu katalog/rol/ombor/hisobot sinovlari; Click provider sinovi emas. Oxirgi dona testi mavjud xaridorning ikki sessiyasida bajarildi, yangi xaridor ham yaratilmagan.

## Tuzatilgan xatolar

1. Variant validatsiyasi oldin yalang‘och 409 sahifasiga olib chiqarardi. Endi 422 bilan operator formasi va kiritilgan SKU/nom/narx/shtrix-kod/xususiyatlar qaytadi; takroriy SKU tushunarli yoziladi.
2. Kategoriyani almashtirish eski mos kelmagan xususiyatlarni yo‘qotishi mumkin edi. Endi mahsulot va variantning oldingi qiymatlari yangi andozaga tekshiriladi; mos kelmasa yozish butunlay rad etiladi.
3. 320 px ichma-ich surat formasidagi file-input 333 px gacha chiqardi. Eni konteynerga moslandi. Eski brauzer keshi tufayli admin CSS/JS yangilanmasligi kontent xeshi bilan versiyalash orqali tuzatildi; qayta sinov aynan eski profil bilan o‘tdi.
4. Eski matnli kategoriyali kartochkada kategoriya tanlashdan oldin mavjud surat/variant bo‘limlari yashirinardi. Endi mavjud yozuvlarda bu bo‘limlar saqlanadi.
5. Variant auditining yangi qiymatlariga shtrix-kod ham qo‘shildi. Mahsulot yaratish sanasi va banner tartibi o‘zgartirilmadi.

## Brauzer dalillari

Mavjud lokal LOGIN/ADMIN_LOGIN hisoblari bilan native headless Microsoft Edge/CDP ishlatildi. DOM formalar to‘ldirildi, haqiqiy tugmalar bosildi, fayl tanlash inputidan yuklandi. Mahsulot yoki buyurtma yaratish uchun SQL/API ishlatilmadi; salbiy endpoint va replay so‘rovlari alohida tekshiruv sifatida yuborildi. DB faqat natija uchun o‘qildi. Test preview ro‘yxati faqat shu nusxadagi `presentation.json` ga yozildi.

- `browser-1791449127098`: #244 ko‘p tanlov/birlik/kategoriya/SKU; 6 ekran.
- `browser-1791449840897`: #250, variant #123, #37/#38 to‘liq oqim; 69 ekran, 320/360/390/768/1280 o‘lchovlari. Galereya kichik surat/modal/surish, savat miqdori/ortiqcha qoldiq, manzilsiz checkout, soxta summa, takror yuborish, status replay, profil, arxiv/audit/vakolat.
- `browser-1791450020948`: #244 suratlarni yuklash/almashtirish/tartib/asosiy/olish, ko‘p tanlov va hisobot; 21 ekran, JS exception va HTTP 5xx: 0.
- `browser-1791450174801`: #250 bo‘yicha yangi hisobotni DB bilan solishtirish; 6 ekran, JS exception va HTTP 5xx: 0.

Bu papkalar `.audit/action-browser-20261006-155842/` ichida. Oraliq muvaffaqiyatsiz urinishlar saqlandi: eski test galereya selektori, upload o‘rniga replacement input tanlanishi, boshqa mavjud omborchi IDsi tanlanishi testlarda tuzatildi; 320 px chiqish esa haqiqiy UI xatosi edi. Ular yakuniy PASS o‘rnida ishlatilmadi. Umumiy server logidagi 6 traceback — Windows `ConnectionResetError` (mijoz ulanishni yopgan); yakuniy qabulda ilova SQL/Python xatosi topilmadi. Butun oqim uchun konsol yozuvi oldindan yoqilmagan edi; konsol/5xx=0 xulosasi faqat oxirgi ikki ko‘rsatilgan qabulga tegishli.

## Buyurtma va hisobotning aniq yakuni

- #37: http://127.0.0.1:55600/buyurtma/HAO-4498829F31 — tarix `new → warehouse → packing → shipped → delivered`; 25 000 mahsulot + 17 000 **sun’iy sinov** yetkazish = 42 000 so‘m. To‘lov `cash_on_delivery`, to‘langan emas. Qaytarishda qoldiq yana 4, rezerv 0.
- #38: http://127.0.0.1:55600/buyurtma/HAO-449958FE5C — bekor, rezerv bir marta bo‘shadi.
- #250 hisobotida: yetkazilgan 1, bekor 1, tovar qaytarilgan 1; tasdiqlangan to‘lov 0, qaytarilgan pul 0, sof tushum 0, kutilayotgan to‘lov 42 000. Mahsulot bo‘yicha kutilayotgan 25 000; 17 000 yetkazish alohida.
- Naqd to‘lovni qayd etish va pul qaytarishning musbat summali holati avtomatik testda tekshirildi; bu ikki buyurtmaga naqd to‘lov browser orqali qayd etilmadi.

## Saqlash va migratsiya

**Kod commit:** `929ab32`. O‘zgargan ilova fayllari: `commerce.py`, `admin_catalog.py`, `catalog_wizard.py`, `product_editor.py`, `admin_reports.py`, `server.py`, `assets/admin-catalog.js`, `assets/marketplace.css`. Yangi regressiya: `tools/test_stages.py`. Brauzer qabul skriptlari `tools/browser_stage_catalog.mjs`, `browser_stage_review.mjs`, `browser_stage_reports.mjs`; mavjud `browser_final.mjs`, `browser_fulfillment.mjs`, `test_browser.mjs` yangi galereya va hisob yaratmaslik rejimiga moslandi. `verify_stage_preservation.py` faqat nusxada migratsiya/tiklash dalilini beradi. Reja, tezkor yo‘riqnoma, huquqiy tayyorgarlik, migratsiya tartibi, yakuniy holat va checkpoint yangilandi.

`.audit/stages-backup-1791284316/` asl DB, oldingi preview va uploads zaxirasini saqlaydi. `.audit/stages-restore-1791450352/result.json`: asl 14 jadval, oldingi preview, 89 eski media fayli, mavjud hisob/rol/hash/salt/status teng; nusxada migratsiya 26 jadval, eski ustunlar teng, ikkinchi bajarish teng, restore yangi DBda zaxiraga teng. Asl DB migratsiya qilinmadi. [Tartib](MIGRATION_RUNBOOK.md).

## Manzillar

- Kategoriya admini: http://127.0.0.1:55600/kirish?next=/admin/categories
- Operator: http://127.0.0.1:55600/admin/products?edit=250
- Buyurtmalar: http://127.0.0.1:55600/admin?view=operator
- Omborchi: http://127.0.0.1:55600/admin?view=warehouse
- Superadmin: http://127.0.0.1:55600/admin/users va http://127.0.0.1:55600/admin/audit
- Hisobot: http://127.0.0.1:55600/admin/reports?product_id=250

Har sahifa mos mavjud hisobni talab qiladi. Login sirlarini faqat lokal ignored fayllardan oling; hisobot/Gitga kiritilmagan.

## Tekshirilmagan va tashqi ma’lumot kutilayotgan

- Jismoniy telefon, production servis/sessiya barqarorligi, tashqi HTTPS/SMTP/PWA o‘rnatish qabuli bu bosqichda bajarilmadi. Ekran emulyatsiyasi jismoniy telefon sinovi emas. Bannerning ikki to‘liq aylanishi qayta sinalmadi; dizayn/karusel kodi o‘zgarmadi.
- Haqiqiy assortiment fotosi, huquqi va hujjatlari; #239 kastryulkaning ikkinchi haqiqiy rakursi. Bu safar litsenziyali karnay namunalari faqat test mahsulotlariga operator orqali yuklandi, `confirmed=0`; real inventar deb tasdiqlanmadi.
- Haqiqiy yuridik/STIR/soliq/MXIK/birlik/zarur sertifikat, oferta/qaytarish/kafolat va yetkazish hudud/tarif/muddatlari — [aniq ro‘yxat va rasmiy manbalar](LEGAL_READINESS.md). Sanaga cheklangan Lex tahriri vositada ochilmadi; to‘liq huquqiy qabul deb ko‘rsatilmaydi.
- Click ikkala bayrog‘i 0. Provayder qabul sinovi, tashqi callback va maxfiy kalit yangilash bo‘yicha oldingi ochiq bandlar saqlanadi. Fiskal xizmat va haqiqiy to‘lov bajarilmagan.
- Asl bazadagi login/rollar bilan productionga o‘tish qabuli alohida; ushbu tekshiruv mavjud **sinov** hisoblari bilan o‘tdi. Test DB, hisoblar, mahsulotlar yoki tariflar productionga ko‘chirilmaydi.
