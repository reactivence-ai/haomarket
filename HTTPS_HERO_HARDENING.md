# HTTPS rasm tiklanishini mustahkamlash va hero holati — 2026-10-12

**Nusxa tayyorlash/startup himoyasi bajarildi. Bo‘sh hero yakunlangan emas: tasdiqlangan, kompozitsiyaga mos foydalanish materiali yo‘q. Haqiqiy telefon qabuli OCHIQ.**

`HTTPS_PHOTO_RECOVERY.md` va `2d632e3` o‘qildi. Ish shu `.audit/final-work` worktree’da bajarildi; asosiy `master` almashtirilmadi. Tiklangan #1–#20 va #22 mahsulotlar, HTTPS presentation sidecari, rasm tasdiqlari va original media o‘zgarmadi.

## Qaytalanishdan himoya

- `tools/prepare_review_copy.py` aniq ko‘rsatilgan manba nusxani tekshiradi; yangi DBni SQLite read-only manbadan backup orqali ko‘chiradi. Mavjud target DB ustiga yozmaydi. ID/name/image/created_at va kategoriya identifikatsiyasi mos bo‘lishi shart.
- `presentation_bundle.py` DBga bog‘langan `presentation.json`, media SHA256, test/demo IDlar, yuklangan DB suratlari, banner source/desktop/mobile, private original referenslari va content-addressed responsive manifest/variantlarini tekshiradi. Boshqa worktree ichidagi nusxaga tegishli media va private original/response fayllarini ham ko‘chiradi. Bir ROOT ichidagi nusxalar shu tekshirilgan asset fayllaridan birgalikda foydalanadi.
- Targetda boshqa baytli media yoki qarama-qarshi dalil bo‘lsa jarayon rad etiladi. Sidecar barcha fayllar va bog‘lanishlar tekshirilgandan keyin e’lon qilinadi; `database` yo‘li targetga moslanadi, tasdiq/dalillar saqlanadi.
- `start_action_review.py` shu yagona tayyorlash vositasidan foydalanadi. `restart_manual_review.py` eski serverni to‘xtatishdan OLDIN preflight qiladi. Managed `run_service.py`, uning `--check` rejimi va to‘g‘ridan-to‘g‘ri `server.py` startupi portni ochishdan oldin media bog‘lanishlarini tekshiradi. Audit DBga sidecar yetishmasa start rad etiladi.
- Original DBdan yangi manual fixture yaratishda preview dalillari yo‘qligi bo‘sh, aniq DB-bound sidecar bilan qayd qilinadi; boshqa nusxadan tasdiq taxminan olinmaydi.

```powershell
# Ishchi papka: .audit/final-work
.\.venv\Scripts\python.exe -B tools/prepare_review_copy.py .audit/https-review .audit/new-review
# Agar target DB boshqa tayyorlangan audit worktree ichida bo‘lsa:
# yuqoridagi buyruqqa --target-root <target-worktree-root> qo‘shing.
.\.venv\Scripts\python.exe -B tools/run_service.py --env .audit/https-review/test.env --profile https-staging --check
```

Manbada kerakli material yo‘q bo‘lsa vosita to‘xtaydi; boshqa mahsulot surati yoki tasdiq yaratmaydi. Responsive fayllar avvalgi tayyorlash vositasi bilan ishlab chiqilgan bo‘lishi kerak; startup ularni yashirin qayta yaratmaydi.

## Hero’ni cheklayotgan aniq shart

`banner_selection.eligible()` arxiv `presentation_image`ni faqat `presentation.local_preview()` orqali qabul qiladi. Bu funksiya `HAO_DEMO_PREVIEW=1`, loopback hostname (`127.0.0.1/localhost/::1`) va Click0/0 talab qiladi. `https://haomarket.uz` loopback emas; shunchaki preview flagini yoqish ham bu himoyani ochmaydi. Bu noto‘g‘ri ROOT yoki responsive fayl xatosi emas.

Tashqi domen uchun mavjud boshqa yo‘l: `product_images.confirmed=1`, `/assets/products/uploads/`dagi mavjud surat, bo‘sh bo‘lmagan `evidence`, `confirmed_by`, vitrinadagi aynan shu surat va `presentation_image=False`. 23 faol oddiy assortiment mahsulotining hech birida shu talabga mos surat yozuvi yo‘q. Arxiv kelib chiqish dalili sotuv/foto/litsenziya tasdig‘i emas. Tasdiq avtomatik qo‘yilmadi.

Qo‘shimcha kompozitsiya mezoni: kamida960×600; umumiy mahsulot uchun1400:420 cropdan kamida48% balandlik qolishi, ixcham kepka/kamar/sumka uchun23%. Paypoq turi hero uchun chiqarib tashlangan. **#19, #18, #17 mavjud suratlari kompozitsiya mezonidan o‘tadi: ularda aynan mahsulotga bog‘langan foydalanish huquqi/tasdiqlovchi shaxs va dalil yetishmaydi.** Qolgan mahsulotlarga quyida qo‘shimcha material cheklovi ham yozildi.

| ID | Mahsulot | Mavjud surat | Yetishmayotgan dalil/material |
|---|---|---|---|
| #225 | butsa | Yo‘q | Butsaning mos surati + foydalanish huquqi va tasdiq dalili. |
| #23 | Sinov premium hudisi | Yo‘q | Aynan shu mahsulotning mos surati + foydalanish huquqi va tasdiq dalili; #23 eski yo‘li oq ko‘ylakka tegishli. |
| #22 | Yumshoq paypoq | 641×972 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Paypoq turi hero uchun mos emas. |
| #20 | Yumshoq qishki sharf | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #19 | Paxtali beysbolka | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). |
| #18 | Klassik charm kamar | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). |
| #17 | Minimalistik bel sumkasi | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). |
| #16 | Yengil shamolpo‘sh | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #15 | Uniseks sport kostyumi | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #14 | Elastik yugurish losini | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #13 | Nafas oluvchi sport futbolkasi | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #12 | Issiq kapyushonli kurtka | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #11 | Qizlar uchun yozgi ko‘ylak | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #10 | Paxtali rangli futbolka | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #9 | Bolalar sport kostyumi | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #8 | Oversayz bej pidjak | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #7 | Yuqori belli klassik shim | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #6 | Kashmir kardigan | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #5 | Atlas midi ko‘ylak | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #4 | Yengil bomber kurtka | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #3 | To‘q ko‘k jinsi shim | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #2 | Keng bichimli qora futbolka | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |
| #1 | Klassik oq ko‘ylak | 1122×1402 | Mahsulotga bog‘langan foto/foydalanish huquqi dalili va tasdiqlovchi shaxs (`evidence`, `confirmed_by`, haqiqiy `confirmed`). Mavjud surat banner o‘lchami/crop mezonidan ham o‘tmaydi; mos keng kompozitsiyali surat kerak. |

Tasdiqlangan umumiy dizayn, eng yangi5 tagacha faol oddiy assortiment tanlash, avtomatik aylanish kodi, cover usuli va mahsulotga bog‘langan tugma renderi o‘zgartirilmadi. Mahsulotni faqat nomidagi “Sinov” so‘zi bilan yashirish yo‘q. Material taqdim etilib haqiqiy tasdiqlangandan keyin hero tanlovi va barcha talablar HTTPS’da qayta tekshirilishi kerak.

## Amaliy tekshiruv va skrinlar

Yangi managed Waitress PID **26364**, port **59305**, HTTPS staging profili. Tunnel PID **14832** ishlayapti. Parent commit `2d632e3`; ushbu hisobot bilan saqlangan hardening o‘zgarishlari runtimega tartibli stop/start orqali yuklandi. Aniq ishlayotgan8 kod fayli SHA256: `.audit/hero-hardening/runtime.json`; yakuniy verifikatsiyada diskdagi kod hashlariga mosligi tekshirildi.

Tashqi URL: https://haomarket.uz/ . Edge/CDP1280×950 va390×950:

- **Rasmlar PASS:** har o‘lchamda21 katalog rasmi `naturalWidth>0`, HTTPS200; tanlangan responsive baytlar lokal fayllarga aynan teng, SHA256 qayd qilindi. Browser error ro‘yxati bo‘sh; gorizontal overflow yo‘q.
- **Hero OCHIQ:** boshlanishida va7,5s keyin0 slayd. Aylanish hamda to‘liq banner qoplashini tasdiqlash uchun haqiqiy slayd yo‘q. Tugma `/katalog`ga ketadi; bu joriy mahsulot tugmasi PASS emas. `hero_passed:false` alohida yozilgan.
- **Haqiqiy telefon OCHIQ:**390px Edge emulyatsiyasi foydalanuvchining jismoniy telefon tasdig‘i o‘rnini bosmaydi.

[Skrin PK oldin](.audit/https-review/browser-1791796421812/hero-1280-before.png), [PK7,5s keyin](.audit/https-review/browser-1791796421812/hero-1280-after.png), [mobil oldin](.audit/https-review/browser-1791796421812/hero-390-before.png), [mobil7,5s keyin](.audit/https-review/browser-1791796421812/hero-390-after.png). [HTTPS natijalar](.audit/https-review/browser-1791796421812/result.json), [browser errors](.audit/https-review/browser-1791796421812/browser-errors.json). Skrinlar vizual ko‘rildi: banner ikkala o‘lchamda ham qora, boshqa tasdiqlangan dizayn saqlangan.

Nusxa/media regressiyasi4/4, avvalgi restore helper3/3, banner seleksiyasi4/4 PASS. Alohida real `.audit/hero-hardening-copy` nusxa tayyorlandi:336 dependency tekshirildi. Shu nusxada sidecar vaqtincha olib qo‘yilganda managed `--check` exit1 bilan startupni rad etdi; qayta qo‘yildi. Ishlayotgan HTTPS nusxasidagi sidecar tegilmagan. Boshqa ROOTga haqiqiy surat/responsive ko‘chirish, idempotentlik, DB o‘zgarmasligi, noto‘g‘ri bog‘lanish/hash, yo‘q responsive va conflicting target fayl unit sinovlarda tekshirildi.

Asl/manba/HTTPS DBlaridagi barcha biznes jadvallar before/after hashlariga aynan teng. HTTPS sidecar va336 media/private original/responsive fayllar hashlariga aynan teng; oldingi89 surat preservation tekshiruvi ham PASS. Dalillar: `.audit/hero-hardening/before.json`, `eligibility.json`, `runtime.json`, `final.json`. Buyurtma yoki rasm tasdiq yozuvi yaratilmagan.

Tashqi HTTPS `/healthz`200 va `{"status":"ok"}` TLS verifikatsiya bilan tekshirildi. Oddiy Python User-Agent dastlab403 oldi; brauzer User-Agent bilan200. Bu birinchi403 yashirilmaydi, xizmat health xatosi deb ham talqin qilinmaydi. Dastlab sandboxdagi Edge/CDP `Page.enable` timeout bo‘ldi; sandbox tashqarisidagi qayta tekshiruvlar yuqoridagi dalillarni berdi.

Click0/0. Asl baza saqlangan. Server va tunnel ishlayotgan holatda qoldirildi. Bo‘sh hero va jismoniy telefon qabuli bajarildi deb belgilanmadi.


2026-10-12 yangilanish: foydalanuvchining alohida vaqtinchalik demo ruxsati bilan [ishlayotgan HTTPS karusel](DEMO_CAROUSEL_REPORT.md) **PASS**, runtime `84f7327`.19→18→17→19 PK/mobil autoplay/loop va real tugmalar tekshirildi. Bu eski0-slide holatidan keyingi demo natija; haqiqiy foto/litsenziya va jismoniy telefon qabuli OCHIQ. Asl/manba/HTTPS biznes bazalari va21 surat saqlangan; Click0/0.
