# HAO Market - local development

Python 3.12 bilan tekshirilgan. Ishlash uchun uchinchi tomon Python paketi yoki Node kerak emas. Statik CSS/JS tayyor holda assets/ ichida. Bu mahalliy loyiha; ommaga deploy qilinmagan.

## Ishga tushirish (PowerShell)

```powershell
cd C:\Users\AORUS\OneDrive\Desktop\Haomarket
python -B server.py
```

Terminal ko'rsatgan 127.0.0.1 URL ni oching. Standart port 8081; .env dagi HAO_PORT uni o'zgartirishi mumkin. Mavjud .env ni almashtirmang. Yangi o'rnatishda .env.example dan foydalaning; haqiqiy sirlarni Gitga yozmang.

Server sxemani mavjud ma'lumotlarni o'chirmasdan tayyorlaydi. Demo mahsulot/foydalanuvchilar endi avtomatik kiritilmaydi. HAO_SEED_DEMO=1 faqat yangi, alohida demo bazani ataylab tayyorlash uchun. Mavjud bazada bu rejimni yoqmang.

- HAO_DB_PATH: alohida SQLite baza yo'li; berilmasa loyiha/haomarket.db.
- HAO_ENV_FILE: alohida konfiguratsiya yo'li; berilmasa loyiha/.env.
- HAO_MAIL_MODE=disabled va HAO_PAYMENT_MODE=disabled: tashqi xizmatlar ulanmagan holat.
- HAO_COOKIE_SECURE=0: faqat localhost HTTP sinovi uchun; ommaviy HTTPS sozlamalari alohida ko'rib chiqilishi kerak.

## Testlar

```powershell
python -B tools/test_p0.py
python -B tools/test_p1.py
python -B tools/test_release.py
python -B tools/test_admin.py
```

P0 sun'iy bazani, P1/release asl bazaning .audit ichidagi vaqtinchalik nusxasini ishlatadi. Shaxsiy yozuvlar konsolga chiqarilmaydi; test foydalanuvchilar faqat nusxada yaratiladi. Node mavjud bo'lsa service-worker testini `node tools/test_sw.mjs` bilan ham bajarish mumkin.

## Ichki admin panelini sinash

`python -B tools/start_manual_review.py --staff` yangi alohida baza nusxasini va superadmin/product_admin/operator/warehouse sinov hisoblarini yaratadi. Launcher bergan URLda `/kirish?next=/admin` ni oching. Hisoblar faqat shu nusxaning ignored `ADMIN_LOGIN.txt` faylida; ularni Gitga/chatga ko'chirmang. Oddiy xaridor hisobi `LOGIN.txt` da qoladi.

`/admin/users` — superadmin hisob/rol/status boshqaruvi; `/admin/products` — mahsulot administratori; `/admin/audit` — superadmin amallar tarixi. Superadmin bosh sahifasidan buyurtma va omborning mavjud panellari ochiladi. Mahsulot qoldig'i alohida ombor vakolatidir; mahsulot arxivlanadi, tarixi o'chirilmaydi. Seller yozish amallari yopilgan, mustaqil sotuvchi rivojlantirish keyinga qoldirilgan.

Reja: `IMPLEMENTATION_PLAN.md`. Hozirgi migratsiya va admin sinovlari faqat nusxalarda o'tkazilgan. Oddiy `python server.py` esa HAO_DB_PATH berilmasa asl bazada setup_db migratsiyasini bajaradi; ushbu bosqichni sinash uchun yuqoridagi launcher ishlatiladi.

## Dizayn va rasmlar

Faol sahifalar server.py dagi umumiy page_shell bilan beriladi; assets/marketplace.css yagona moslashuvchan uslub. Ildizdagi app.js/styles.css eski prototip, faol sayt ularga ulanmagan. index.html va restored/ tarixiy shablonlar; server eski header/footer va tasdiqlanmagan reklamalarni faol ko'rinishdan olib tashlaydi. Bosh sahifa hozir jonli katalogni ko'rsatadi.

Asl mahsulot rasmlari va DB image qiymatlari saqlangan. Umumiy demo rasmlar ekranda neytral belgi bilan ko'rsatiladi; boshqa fotosuratlar mosligi tasdiqlanmaguncha namuna deb belgilanadi. Haqiqiy suratni tasdiqlash uchun mahsulot IDsi bilan egasi ruxsat bergan mos fayl kerak.

## PWA

manifest.webmanifest, 192/512 PNG ikonkalar va sw.js tayyor. Faqat ro'yxatdagi ommaviy statik fayllar offline keshga kiradi. Sahifa navigatsiyasi network-only; internet uzilsa shaxsiy ma'lumotsiz offline.html beriladi. Savat, kabinet, checkout, buyurtma, API, POST va queryli resurslar umumiy keshga yozilmaydi. Lokal localhost secure-context sifatida ishlashi mumkin; haqiqiy HTTPS deploy bu ishga kirmaydi. Keyingi statik o'zgarishlarda sw.js CACHE versiyasini yangilang.

PWA o'rnatilishi va real offline rejim brauzerda hali tekshirilmagan.

## Git

Mahalliy Git commitlari yaratildi; remote va push yoq. Git foydalanuvchi identifikatori sozlanmagani uchun commitlarda faqat shu buyruqlarga tegishli HAO Market Local texnik muallifi ishlatildi. .env, DB/sidecar, log, backups/ va .audit/ chiqarib tashlangan. .env.example sir saqlamasligi shart. Har bir keyingi commitdan oldin `git status --short` va `git diff --cached` ni ko'rib chiqing. Eski xom HTML captures Gitdan chiqarilgan; faol restored/ shablonlar saqlanadi.

## Tiklash va qolgan ishlar

RESTORE.md va PROJECT_STATUS.md ni o'qing. Eski P0_NOTES/P1_NOTES tarixiy hisobotlar; joriy holat PROJECT_STATUS.md da.

Commit xavfsizlik tekshiruvi: `python tools/check_commit_safety.py`. U staged fayl nomlari, saqlangan HTML tokenlari va kontakt markerlarini tekshiradi; topilgan qiymatlarni chiqarmaydi. Bu tekshiruv inson tekshiruvi ornini toliq bosmaydi.
