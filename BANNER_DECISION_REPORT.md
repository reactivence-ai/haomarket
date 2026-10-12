# Banner uchun aniq qaror paketi — 2026-10-12

**Bajarilgan:** #17–#19 mavjud original suratlari ko‘rsatildi, kelib chiqish/tasdiq tekshirildi; mavjud dizaynda3 PK va3 mobil static namunalar tayyorlandi. **Ishlayotgan hero OCHIQ:** hali0 slayd, foto tasdiqlari qo‘yilmadi. **Haqiqiy telefon OCHIQ.**

[Original suratlar va olti namuna galereyasi](BANNER_DECISION_GALLERY.html). [Bir sahifadagi skrin](.audit/banner-decision/overview.png).

## Har bir mahsulot va aynan yetishmayotgan tasdiq

| ID/nom | Original manba | Mavjud surat | Yetishmayotgan tasdiq |
|---|---|---|---|
| #17 Minimalistik bel sumkasi | https://haomarket.uz/storage/products/demo/hao-0017.webp | [hao-0017.webp](assets/products/demo/hao-0017.webp) — bej bel sumkasi | Muallif/huquq egasi yoki yetkazib beruvchi shu suratdan ommaviy banner/reklamada foydalanishga ruxsat bergan dalil; tasdiqlovchi shaxs. Haqiqiy tovar sifatida chiqarilsa, aynan #17 sotiladigan buyumga mosligi ham tasdiqlanishi kerak. |
| #18 Klassik charm kamar | https://haomarket.uz/storage/products/demo/hao-0018.webp | [hao-0018.webp](assets/products/demo/hao-0018.webp) — jigarrang kamar | Shu kamar suratining foydalanish/litsenziya dalili va tasdiqlovchi shaxs; haqiqiy sotiladigan #18 tovariga mosligi. Arxivdagi “charm” nomi material tarkibini mustaqil tasdiqlamaydi. |
| #19 Paxtali beysbolka | https://haomarket.uz/storage/products/demo/hao-0019.webp | [hao-0019.webp](assets/products/demo/hao-0019.webp) — bej kepka | Shu kepka suratining foydalanish/litsenziya dalili va tasdiqlovchi shaxs; haqiqiy sotiladigan #19 tovariga mosligi. Arxivdagi “paxtali” nomi tarkib tasdig‘i emas. |

Uch original1122×1402. Arxiv URLlari kelib chiqish identifikatoridir; muallif yoki litsenziya manbasi deb talqin qilinmaydi. Tiklash dalili `restored/mahsulot_yumshoq-qishki-sharf-20.html`dagi tegishli mahsulot kartalari: bu faylda uch mahsulot ham tavsiya kartalarida bor, suratlar sharfga noto‘g‘ri biriktirilmagan. Kartadagi tegishli nom, noyob URL, mahsulot havolasi va local SHA256 mos.

## Cheklov sabablarini ajratish

1. **Oldingi tasdiq nusxaga ko‘chmay qolganmi? — topilgan dalil bo‘yicha YO‘Q.** Avval yo‘qolgan presentation sidecar `2d632e3`da tiklangan va hozir manbaga mos. Asl, worktree, manba review, HTTPS nusxa hamda mavjud biznes backup/test DBlaridan716 DB tekshirildi; tegishli #17–#19 uchun `product_images` foto yozuvi va foto tasdiq auditi topilmadi. Ikki ataylab yaroqsiz `p0` test `private.db` fayli o‘qilmadi; ular biznes baza emas.63 mos sidecar yozuvining barchasi bir xil “demo provenance, rights not approved” dalilini saqlagan. Hech qanday eski ruxsat qaydi tiklashga asos bo‘lmadi. Audit doirasi mavjud lokal dalillardir; undan tashqaridagi hujjat yo‘qligi da’vo qilinmaydi.
2. **Dastur tekshiruvi noto‘g‘rimi? — bu uch surat uchun xato isbotlanmadi.** Arxiv demo banner branchi `presentation.local_preview()`dagi loopback shartini talab qiladi. `https://haomarket.uz` tashqi hostname sabab bu branch to‘g‘ri rad etiladi. Tasdiqlangan uploads branchi uchun `confirmed=1`, mahalliy uploads yo‘li, `evidence`, `confirmed_by` va aynan vitrina surati talab qilinadi; bu mahsulotlar uchun bunday yozuv umuman yo‘q. Yo‘l prefiksini tekshirishga ham yetib bormasdan tasdiqlangan foto topilmaydi. Tekshiruvni ko‘r-ko‘rona chetlab o‘tish yoki suratlarni uploadsga ko‘chirib soxta tasdiqlash bajarilmadi.
3. **Surat manbasi/ruxsati haqiqatan noma’lummi? — tiklash manbasi MA’LUM; muallif/litsenziya va ommaviy banner huquqi HUJJATLASHTIRILMAGAN.** Arxivning o‘zi demo/namuna suratlarini qayd qiladi. U sotiladigan aynan shu buyumning haqiqiy fotosi ekanini isbotlamaydi. `PHOTO_REVIEW_20261006.md`, `PRESENTATION_PHOTOS.md`, `HOME_PRODUCT_PHOTOS.md` ham shu farqni saqlagan.

[To‘liq qidiruv dalili](.audit/banner-decision/evidence-search.json). Original SHA256: #17 `6bb87ade729dfa89a5dd4f2d9d6af6d7e3286ab6bafae9daf8eb56c465c78df4`; #18 `bc0682a73b9cd99643c1d57970284d0af139b1da495cc2cf2601f28e8c283172`; #19 `e4071be6acc01aa6d29dbba3c131ac4a3129d5cbf006b7707894f25c0fb819ef`.

## Namunalar — alohida tekshirilgan

`tools/build_banner_review.py` ommaviy HTTPS HTMLni o‘qib, ayni `home_products.banner()` renderi bilan har mahsulot uchun bittadan static HTML yaratdi. CSS, header, gradient, matn, tugma va kategoriya kartalari saqlandi. `tools/browser_banner_review.mjs` faqat brauzer xotirasida shu hujjatlarni renderladi. JavaScript olib qo‘yilgan, autoplay simulyatsiyasi yo‘q. Ishlayotgan serverning javobi yoki konfiguratsiyasi almashtirilmagan.

| Mahsulot | PK1280px | Mobil390px |
|---|---|---|
| #17 | [PK skrin](.audit/https-review/browser-1791800001517/preview-17-1280.png) | [Mobil skrin](.audit/https-review/browser-1791800001517/preview-17-390.png) |
| #18 | [PK skrin](.audit/https-review/browser-1791800001517/preview-18-1280.png) | [Mobil skrin](.audit/https-review/browser-1791800001517/preview-18-390.png) |
| #19 | [PK skrin](.audit/https-review/browser-1791800001517/preview-19-1280.png) | [Mobil skrin](.audit/https-review/browser-1791800001517/preview-19-390.png) |

Olti namunaning barchasida rasm yuklangan, `object-fit:cover`; picture va image koordinata/o‘lchamlari hero bilan1px ichida teng. PK hero1185×420, mobil358×350, gorizontal overflow yo‘q. Shu namunalarda “Mahsulotni ko‘rish” hrefi aynan #17, #18, #19 sahifalariga mos. Bu real sayt CTA click/autoplay qabuli emas. PK’da yaqin crop buyumning yuqori/past qismini kesadi; mobil namunalarda buyum to‘liqroq ko‘rinadi. Barcha olti skrin va umumiy galereya vizual ko‘rildi.

[Oxirgi preview natijasi](.audit/https-review/browser-1791800206827/result.json): `mode:STATIC_REVIEW_ONLY`, `preview_layout_passed:true`, `production_hero_passed:false`, `physical_phone:false`; live0 slayd oldin/keyin. Browser errors bo‘sh.

## Ochiq qaror — bitta aniq savol

**Ko‘rsatilgan #17–#19 arxiv suratlarini haomarket.uz’dagi tashqi sinov bannerida faqat demo namuna sifatida ishlatishni tasdiqlaysizmi, haqiqiy tovar surati yoki foto/litsenziya tasdig‘i deb belgilanmasdan?**

Bu javob tashqi sinovda arxiv suratini demo sifatida ko‘rsatish siyosati uchun aniq qaror bo‘ladi; u mualliflik huquqini, haqiqiy tovar mosligini yoki DBdagi `confirmed`ni avtomatik tasdiqlamaydi. Demo qarori berilsa, keyingi tuzatish faqat ushbu DBga bog‘langan3 ID, aniq surat hashlarini va belgilangan tashqi sinov hostini qamrab olishi kerak. Barcha boshqa21 suratning tasdiq holati saqlanadi.

Haqiqiy savdo banneri uchun esa foydalanuvchi huquq egasi/yetkazib beruvchi ruxsatining manbasi yoki hujjatini, aynan sotiladigan buyumga mosligini va tasdiqlovchi shaxsni berishi kerak. Bunday dalil topilmadi, shuning uchun hozir sayt banneri ochilmadi. Yetarli demo siyosati qarori yoki haqiqiy hujjat kelgach, faol/oddiy assortimentdagi eng yangi5 tagacha mos mahsulot tanlovi, avtomatik almashish, cover va joriy mahsulotga real tugma click HTTPS’da PK/mobil qayta tekshiriladi.

## Saqlangan va tekshirilgan holat

Ishlayotgan versiya `1a7bad1` runtime SHA256 bilan mos; bu bosqich runtime kodini o‘zgartirmadi va restart talab qilmadi. Server PID26364/port59305 va tunnel PID14832 ishlayapti. Asl/manba/HTTPS biznes DB jadvallari oldingi preservation snapshotga teng; presentation va336 bog‘liq media/private original/responsive fayl ham oldingi hashga teng. Tiklangan21 surat qayta o‘zgartirilmadi. [Preservation dalili](.audit/banner-decision/preservation.json). Click0/0 saqlangan. Haqiqiy telefon qabuli foydalanuvchi tasdig‘igacha OCHIQ.


2026-10-12 yangilanish: foydalanuvchining alohida vaqtinchalik demo ruxsati bilan [ishlayotgan HTTPS karusel](DEMO_CAROUSEL_REPORT.md) **PASS**, runtime `84f7327`.19→18→17→19 PK/mobil autoplay/loop va real tugmalar tekshirildi. Bu eski0-slide holatidan keyingi demo natija; haqiqiy foto/litsenziya va jismoniy telefon qabuli OCHIQ. Asl/manba/HTTPS biznes bazalari va21 surat saqlangan; Click0/0.
