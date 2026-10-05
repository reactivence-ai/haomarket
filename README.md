# HAO Market - local development

Python 3.12 bilan tekshirilgan. Xavfsiz rasm yuklash uchun Pillow kerak (`python -m pip install -r requirements.txt`). Node faqat ixtiyoriy brauzer/SW testlariga kerak. Statik CSS/JS tayyor holda assets/ ichida.

2026-10-06: `final-catalog-20261006` tarmog‘i `.audit/final-work` ajratilgan worktree ichida, http://127.0.0.1:61460 nusxa bazasida tekshirilgan. Ommaviy domen eski ildizning 59305 sinov serveriga bog‘langan; yangi branch u yerga tarqatilmagan. **[FINAL_CATALOG_REPORT.md](FINAL_CATALOG_REPORT.md)** — amaldagi kod/test/screenshot va tashqi qabul holati. **[PRODUCT_ADMIN_GUIDE.md](PRODUCT_ADMIN_GUIDE.md)** — bitta sahifali operator yo‘riqnomasi. Quyidagi eski bosqichlar tarixiy; asl bazada server/migratsiya ishlatmang.

## Ishga tushirish (PowerShell)

```powershell
cd C:\Users\AORUS\OneDrive\Desktop\Haomarket
python -B tools/restart_manual_review.py .audit/manual-20260930-144940-597a
```

Mavjud sinov URL: http://127.0.0.1:50631. Launcher aynan shu fixture jarayonini tekshiradi, test bazasining backupini oladi, hisoblarni o'zgartirmasdan serverni yangilaydi. ADMIN_LOGIN.txt va LOGIN.txt faqat ignored fixture ichida.

Oddiy `python -B server.py` HAO_DB_PATH berilmasa asl bazaga migratsiya qiladi; joriy ishni tekshirish uchun uni ishlatmang. Mavjud .env ni almashtirmang. Yangi o'rnatishda .env.example dagi namunalardan foydalaning; haqiqiy sirlar Gitga yozilmaydi.

Server sxemani mavjud ma'lumotlarni o'chirmasdan tayyorlaydi. Demo mahsulot/foydalanuvchilar endi avtomatik kiritilmaydi. HAO_SEED_DEMO=1 faqat yangi, alohida demo bazani ataylab tayyorlash uchun. Mavjud bazada bu rejimni yoqmang.

- HAO_DB_PATH: alohida SQLite baza yo'li; berilmasa loyiha/haomarket.db.
- HAO_ENV_FILE: alohida konfiguratsiya yo'li; berilmasa loyiha/.env.
- HAO_MAIL_MODE=disabled va HAO_PAYMENT_MODE=disabled: tashqi xizmatlar ulanmagan holat.
- Ixtiyoriy TLS SMTP adapteri va production cheklovlari: DEPLOYMENT_READINESS.md. Haqiqiy provayder sinovi bajarilmagan.
- HAO_COOKIE_SECURE=0: faqat localhost HTTP sinovi uchun; ommaviy HTTPS sozlamalari alohida ko'rib chiqilishi kerak.

## Testlar

```powershell
python -B tools/test_role_workflow.py
python -B tools/test_panel_audit.py
python -B tools/test_delivery.py
python -B tools/test_mailer.py
```

Yuqoridagi joriy qabul to'plamlari mavjud fixture hisoblarini nusxalaydi; yangi hisob yaratmaydi. Eski P0/P1/release/admin to'plamlari oldingi shartnomalar uchun tarixiy harness bo'lib, ushbu yangi rol qabuli sifatida ishlatilmaydi. Node mavjud bo'lsa service-worker testini `node tools/test_sw.mjs` bilan ham bajarish mumkin.

## Ichki admin panelini sinash

Mavjud fixture va hisoblarni qayta ishlating; yuqoridagi restart launcher yangi hisob yaratmaydi. `/kirish?next=/admin` dan rolingiz bilan kiring. Mavjud `start_manual_review.py --staff` faqat alohida yangi test muhitini ataylab yaratish uchun; kundalik qayta ishga tushirishda ishlatilmaydi.

`/admin/categories` — mavjud product_admin kategoriya administratori; `/admin/products` va yangi buyurtmalar — operator; omborchi qoldiq va topshirilgan buyurtmani yig'ish/qadoqlash/jo'natish/yetkazishni boshqaradi. `/admin/users` va `/admin/audit` — superadmin nazorati. Yangi taqsimot va sinov URLi ROLE_WORKFLOW_REPORT.md da; eski sanali hisobotlar tarixiy. Mahsulot arxivlanadi, tarixi o'chirilmaydi. Seller onboarding keyinga qoldirilgan.

Reja: `IMPLEMENTATION_PLAN.md`. Hozirgi migratsiya va admin sinovlari faqat nusxalarda o'tkazilgan. Oddiy `python server.py` esa HAO_DB_PATH berilmasa asl bazada setup_db migratsiyasini bajaradi; ushbu bosqichni sinash uchun yuqoridagi launcher ishlatiladi.

## Dizayn va rasmlar

Faol sahifalar server.py dagi umumiy page_shell bilan beriladi; assets/marketplace.css yagona moslashuvchan uslub. Ildizdagi app.js/styles.css eski prototip, faol sayt ularga ulanmagan. index.html va restored/ tarixiy shablonlar; server eski header/footer va tasdiqlanmagan reklamalarni faol ko'rinishdan olib tashlaydi. Bosh sahifa hozir jonli katalogni ko'rsatadi.

Asl mahsulot rasmlari va DB image qiymatlari saqlangan. Umumiy demo rasmlar ekranda neytral belgi bilan ko'rsatiladi; barcha boshqa tasdiqlanmagan fotosuratlar ham neytral ko'rsatiladi. Haqiqiy suratni tasdiqlash uchun mahsulot IDsi bilan egasi ruxsat bergan mos fayl kerak. Hozir barcha tasdiqlanmagan eski image qiymatlari neytral ko'rsatiladi. Uploadlar assets/products/uploads/ ichida, Gitdan tashqarida; runtime backupda DB bilan birga saqlang.

## PWA

manifest.webmanifest, 192/512 PNG ikonkalar va sw.js tayyor. Faqat ro'yxatdagi ommaviy statik fayllar offline keshga kiradi. Sahifa navigatsiyasi network-only; internet uzilsa shaxsiy ma'lumotsiz offline.html beriladi. Savat, kabinet, checkout, buyurtma, API, POST va queryli resurslar umumiy keshga yozilmaydi. Lokal localhost secure-context sifatida ishlashi mumkin; haqiqiy HTTPS deploy bu ishga kirmaydi. Keyingi statik o'zgarishlarda sw.js CACHE versiyasini yangilang.

Edge brauzerida loopback tarmoq uzilishi bilan umumiy offline fallback, shaxsiy kesh yo'qligi va v5 → v6 cache upgrade tekshirildi. PWA OS o'rnatilishi hali qo'lda tekshirilmagan. Joriy kesh hao-public-v6; qabul tartibi PWA_ACCEPTANCE.md da.

## Git

Mahalliy Git commitlari yaratildi; remote va push yoq. Git foydalanuvchi identifikatori sozlanmagani uchun commitlarda faqat shu buyruqlarga tegishli HAO Market Local texnik muallifi ishlatildi. .env, DB/sidecar, log, backups/ va .audit/ chiqarib tashlangan. .env.example sir saqlamasligi shart. Har bir keyingi commitdan oldin `git status --short` va `git diff --cached` ni ko'rib chiqing. Eski xom HTML captures Gitdan chiqarilgan; faol restored/ shablonlar saqlanadi.

## Tiklash va qolgan ishlar

RESTORE.md va PROJECT_STATUS.md ni o'qing. Eski P0_NOTES/P1_NOTES tarixiy hisobotlar; joriy holat PROJECT_STATUS.md da.

Commit xavfsizlik tekshiruvi: `python tools/check_commit_safety.py`. U staged fayl nomlari, saqlangan HTML tokenlari va kontakt markerlarini tekshiradi; topilgan qiymatlarni chiqarmaydi. Bu tekshiruv inson tekshiruvi ornini toliq bosmaydi.

## Yangi mavjud imkoniyatlar

- /admin/categories: daraxt va kategoriya maydonlari; /admin/products: brand/unit/source, variant SKU/narx/faollik, gallery; /admin/import: CSV matni -> tekshiruv -> preview -> tasdiq.
- /admin?view=warehouse: variant kirimi/tuzatish/jurnal; buyurtmada item qaytarishi. Fizik/rezerv/mavjud alohida.
- /admin?view=operator: ruxsatli keyingi holat; yetkazilgandan so'ng buyurtma tafsilotida naqd pul tasdig'i; qaytarilgan pul alohida qayd etiladi.
- /admin/reports: davrda sotuv/qaytish/jo'natish, joriy qoldiq/rezerv va sotilmagan; moliya faqat operator/superadmin. Mezoni IMPLEMENTATION_PLAN.md da.
- /admin/settings: mavjud superadmin vakolati bilan tasdiqlangan katalog/yetkazish/oferta/maxfiylik/qaytarish matnlari. Revision va audit bor; bo'sh matn e'lon qilinmaydi. Tarif avtomatik hisoblash mexanizmi emas.
- /admin/audit: qidiruv/mas'ul/sahifalash va shu sahifaning CSV eksporti (20 yozuvgacha, formula boshlanishlari escaped).

Click callback konfiguratsiyasi va cheklovlari `CLICK_READINESS.md` da. HAO_CLICK_ENABLED=0; checkout hozir cash-only. Lokal test adapteri real merchant sinovining o'rnini bosmaydi.

## Brauzer regressiyasi

Node 24 + o'rnatilgan Edge bilan: `node tools/test_browser.mjs .audit/manual-20260930-144940-597a`. Mavjud ignored loginlardan foydalanadi, nusxada sun'iy mahsulot/buyurtma yaratadi. PNG/result.json fixture ichida qoladi. `--smoke` qo'shilsa yozuv yaratmaydi, final audit/sozlamalar va offline holatni tekshiradi. Windows sandbox rendererga ruxsat bermasa brauzerni lokal ruxsatli muhitda bajaring; HTTP testni brauzer testi deb hisoblamang.
