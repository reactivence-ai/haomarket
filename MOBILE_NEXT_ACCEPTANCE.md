# Mobil qabul va keyingi bosqich — 2026-10-13

Ishlayotgan sayt: https://haomarket.uz/ . Ishlayotgan kod versiyasi `5a87e4b`; Waitress PID27868, origin127.0.0.1:59305; Cloudflare tunnel PID14832. Click0/0. Server va tunnel foydalanuvchi tekshiruvi uchun ishlayapti.

## Checkpoint: haqiqiy telefon

**QABUL QILINDI — faqat ko‘rinish.** Foydalanuvchi haqiqiy telefondagi ko‘rinishni yaxshi deb tasdiqladi. Dalil: ushbu chatdagi 2026-10-13 topshirig‘i; `.audit/mobile-next/phone-checkpoint.json`. Bu to‘liq xarid, telefon PWA o‘rnatilishi, inventar fotosi yoki litsenziya tasdig‘i emas. Oldingi hisobotlarda telefon ko‘rinishi ochiq degan qayd shu doirada yangilandi.

## Tuzatishlar

19-oktabr15:29:27 (Toshkent) `expires_at=1792405767` muddati `.audit/https-review/banner-demo-permission.json`ga qo‘yilgan; `authorized_at=1791800967`dan roppa-rosa7 kun. `public_demo_banner.py`dagi `MAX_DURATION=7*24*60*60` yordamchi tomonidan kiritilgan sun’iy sinov chegarasi edi. Foto manbasi yoki litsenziyadan kelmagan.

Foydalanuvchi topshirig‘i asosida sun’iy7 kunlik limit va ushbu siyosatning `expires_at` maydoni olib tashlandi. Avvalgi/joriy dalil `.audit/mobile-next/permission-before.json` va `permission-after.json`. Demo ruxsati bekor qilinmaguncha ishlaydi; `enabled:false` bilan bekor qilish saqlangan. Haqiqiy foydalanuvchi/manba muddatli cheklovi keyin alohida kiritilsa, ixtiyoriy `expires_at` hanuz tekshiriladi va muddati o‘tishi bloklanadi.

#17–#19 allowlist, aniq DB/origin/mahsulot identifikatori, original rasm bog‘lanishi/SHA256, Secure muhit, Click0/0 va seed0 himoyalari saqlangan. `mode=temporary_demo_only`, `not_photo_or_license_approval=true` saqlangan. Hech bir foto/tovar/litsenziya tasdiq maydoni o‘zgartirilmadi. Panel, banner dizayni, manifest yoki workerga ishlab chiqarish o‘zgarishi kerak bo‘lmadi.

## Amalda tekshirildi

| Tekshiruv | Natija va doira |
|---|---|
| Operator → ko‘p surat | **PASS**, mavjud operator va mavjud DEMO#236; alohida DB nusxasi. Ikki mavjud rakurs qayta yuklandi; original fayllar saqlandi, yangi suratlar tasdiqsiz0. Bir vaqtda multi-select emas, mavjud forma orqali ketma-ket ikki yuklash. |
| Asosiy surat/tartib | **PASS**, asosiy surat#53 tanlandi, ikkinchi surat tartibi2; 4 suratli galereya DB tartibiga mos. 1280/390px katalog, mahsulot, savatda bir xil asosiy rasm. |
| Xatoda qiymatlar | **PASS**, surat manbasi>500 belgida422: manba/tartib/asosiy tanlov saqlangan. MXIK validatsiyasi va haqiqiy Edge offline aloqa xatosida nom/MXIK maydonlari saqlangan. Faylni brauzer xavfsizligi tufayli qayta tanlash kerakligi mavjud formadagi xabarda yozilgan. |
| Banner eng yangi5 | **PASS**,4 mavjud maqsadli test:6 mos nomzoddan eng yangi5; yangi7-chi mos mahsulot keyingi o‘qishda darhol beshlikka kirdi, nofaol qilinganda chiqdi; tahrir sanasi tartibni o‘zgartirmaydi, nofaol/tasdiqsiz/noto‘g‘ri yo‘l/test mahsuloti chiqariladi.2 kompozitsiya testi: kichik/nomaqbul suratlar filtrlanadi,3 mos bo‘lsa3 qoladi. Qoidalar har sahifa so‘rovida qayta hisoblanadi. |
| Tashqi HTTPS demo | **PASS**, haqiqiy Edge1280/390:19→18→17→19 avtomatik, har o‘lchamda qo‘lda boshqaruvsiz qo‘shimcha to‘liq aylanish;6 haqiqiy CTA bosishi joriy mahsulotga ochildi. Surat cover, dizayn va controls o‘zgarmadi. Bu demo qabuli. |
| PWA yangilanish | **PASS**, Windows Edge’da real v5→v6 worker update; yangi worker faollashib eski public cache o‘chdi, unrelated test cache saqlandi. Alohida localhost proxy/origin; o‘rnatilgan OS ilovasida tekshirilmagan. |
| PWA offline/privacy | **PASS**,7 private/account/cart/checkout/order/admin yo‘nalishida public offline fallback; private cache yozuvi0. Private online response `no-store`. Offline buyurtma yuborish formasi yo‘q; buyurtma yuborildi degan natija yo‘q.4 kenglikda fallback overflow yo‘q. |
| Manifest | **PASS**, Edge manifest xatosiz, installability errors[]. Bu OS o‘rnatildi degani emas. |

Demo#236ga mavjud sinov manbasi suratlari va ularning asl evidence matni ishlatildi: Juan de Vojníkov, CC BY-SA3.0, Wikimedia Ironed_blue_T-shirt_(001)/(002). Bu haqiqiy sotilayotgan SKU fotosini tasdiqlash emas. Mahsulot nomi/tavsifi, variant/narx/qoldiq/holat, buyurtmalar va boshqa operatsiyalar saqlandi. Yangi foydalanuvchi yoki rol yaratilmadi.

**12 zarur avtomatik test PASS:** demo6, banner4, kompozitsiya2. Panel va PWA testlari faqat o‘z alohida DB nusxalariga yozdi. Panel testining birinchi urinishida yashirin lazy galereya suratini ko‘rinadigan deb kutish test timeoutini keltirdi; test ko‘rinadigan suratlar yuklanishini kutishga tuzatildi, toza nusxada qayta PASS. Ilova xatosi sifatida qayd qilinmadi.

## Ochiq masalalar

**Windows OS PWA o‘rnatilishi va alohida oynasi TEKSHIRILMAGAN.** Ushbu Edge CDP `PWA.install` buyrug‘ini taqdim etmaydi (`wasn't found`). `computer-use` SKILL.md/guidance o‘qildi, lekin ushbu sessiyada majburiy `node_repl` vositasi mavjud emas; Windows install UI boshqarilmadi. App oynasida qayta ochish va o‘rnatilgan app update/offline qabuli ham ochiq. Hozirgi worker update/offline dalili Windows brauzeri uchun.

Windows’da: Edge’da HTTPS saytni oching → manzil satridagi o‘rnatish belgisi yoki menyu **Apps → Install this site as an app** → ilova oynasini yoping/qayta oching → Internet uzilganda private sahifalar offline xabar berishini tekshiring. Shu natija foydalanuvchi tasdig‘igacha ochiq.

**Android/iPhone PWA o‘rnatilishi TEKSHIRILMAGAN.** Android Chrome: sayt → menyu → Install app/Add to Home screen. iPhone Safari: sayt → Share → Add to Home Screen. Ikonkadan ochib, alohida oynani va offline xabarni kuzating. Telefonning hozirgi vizual tasdig‘i bu install qabulini yopmaydi.

#17–#19 haqiqiy mahsulotga moslik/manba/foydalanish huquqi dalillari hali tasdiqlanmagan. #23 mos hudi surati va #225 butsa materiallari haqidagi oldingi ochiq bandlar saqlangan. Demo ruxsati foto tasdig‘iga aylantirilmadi.

## Dalillar va saqlanish

[PK/mobil skrinlar](MOBILE_NEXT_GALLERY.html).

- Panel brauzer dalili: `.audit/action-browser-20261013-160856/browser-1791889770336/result.json`.
- PWA brauzer dalili: `.audit/action-browser-20261013-160519/browser-1791889870653/result.json`.
- Tashqi HTTPS karusel dalili: `.audit/https-review/browser-1791889678990/result.json`.
- `.audit/mobile-next/{panel,pwa,https}-evidence.json`: tegishli natijalarning nusxasi.
- `.audit/mobile-next/verification.json`: original/manba/HTTPS barcha biznes jadvallari oldingi baseline bilan bir xil; foto tasdiqlari o‘zgarmagan; presentation va336 media dependency fayli (jami337) bir xil; tiklangan21 surat saqlangan; tasdiqlangan dizayn/karusel kodlari bir xil; runtime kod hash’lari mos; Click0/0, HTTPS health200.
