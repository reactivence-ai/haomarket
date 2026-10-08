# Asl ma'lumotdan release nusxasiga o'tish va tiklash

## 2026-10-08: birlik ustuni va qayta bajarish dalili

`python -B tools/verify_stage_preservation.py` faqat zaxiraning yangi nusxasiga migratsiya qo‘llaydi; asl bazani read-only solishtiradi. `category_attributes.unit` bo‘lmasa bo‘sh ustun qo‘shiladi; eski JSON qiymatlar va ichki kalitlar qayta yozilmaydi. Ikki migratsiya, eski ustun/ID/narx/tarix/hisoblar tengligi, yangi `restored.db` ning zaxiraga tengligi tekshirildi. Dastlabki dalil: `.audit/stages-restore-1791449675/result.json`.

Zaxira `.audit/stages-backup-1791284316/`: `original.db`, `preview.db`, `uploaded-files.zip`; yangi sinov serveri esa `.audit/action-browser-20261006-155842/haomarket.db`. Har restart oldidan `before-upgrade-*.db` olinadi. Originalga migratsiya yoki sinov yozuvlarini ko‘chirish bajarilmagan. Tiklashda avval faqat tanlangan sinov serverini to‘xtating, uning joriy bazasini yangi backupga oling; eski backupni **yangi papkadagi yangi DBga SQLite backup API bilan** tiklang va shu davr kod/env bilan ulang. Ishlayotgan DB yoki eski WAL fayli ustidan nusxa bosmang. Repetitsiya skripti serverni o‘zi almashtirmaydi; asl login va production almashtirish qabuli quyidagi ochiq bandlarda qoladi.

**Hozir originalga migratsiya qo'llanmagan.** Migratsiya — yangi kod sxemasini original ma'lumotning nusxasiga qo'llash; sinov bazasini productionga ko'chirish emas. `.audit/manual-*`, `action-browser-*`, `actions-*` va `*-login.db` fayllari production manbasi bo'la olmaydi.

## Nusxada bajarilgan repetitsiya

```powershell
python -B tools/rehearse_migration.py --temporary-copy-login
```

Bu flag faqat foydalanuvchi vaqtinchalik sinov paroliga ruxsat bergani uchun ishlatildi. Oddiy `python -B tools/rehearse_migration.py` hisoblarni umuman o'zgartirmaydi. Asl mavjud hisob credentiallari xavfsiz lokal faylda bo'lsa `--credentials-file <lokal-fayl>` ishlatiladi (`Email:` va keyingi qatorda `Password:`); qiymatlar chiqarilmaydi. Flag bo'lmasa mavjud konfiguratsiyadagi parol faqat hash mos bo'lgandagina ishlatiladi; mos kelmasa login bloklangan deb qayd etiladi.

Skript ketma-ketligi:

1. Original `haomarket.db` ni `mode=ro` bilan o'qiydi, SQLite backup API orqali yangi `.audit/migration-* /before.db` oladi. Integrity va har jadvalning eski ustunlari/yozuvlari bo'yicha fingerprint qayd etiladi.
2. `git archive HEAD` dan `release.zip` va alohida release papka tayyorlaydi. `.env`, review DBlar, login fayllari va ignored test uploadlar arxivga kirmaydi. Faqat original DBda ko'rsatilgan media fayllari qo'shimcha ko'chiriladi; hashlar manifestga yoziladi. Zaxira papkasi maxfiy operatsion artefakt hisoblanadi, Gitga kiritilmaydi.
3. Backupdan ishchi DB yaratadi; `server.setup_db()` ni izolyatsiyalangan env bilan ikki marta bajaradi. Eski ID/ustun/yozuvlar o'zgarmagani va ikkinchi migratsiyada sxema/indeks/yozuvlar aynan bir xil ekanini tekshiradi.
4. Aynan arxivdan ochilgan kod bilan serverni ishga tushiradi. `HAO_DB_PATH` nusxaga, `HAO_ENV_FILE` alohida muhitga; `HAO_SEED_DEMO=0`, `HAO_CLICK_ENABLED=0`, mail/payment disabled. Jarayonning haqiqiy DB yo'li process environment orqali tekshiriladi.
5. Katalogni HTTP tekshiradi. Login uchun ruxsat berilgan usuldan foydalanib mavjud operator va omborchi orqali buyurtmalar, ombor, hisobotlar va buyurtma tafsilotini o'qiydi. Hech qanday biznes yozuvi yaratilmaydi.
6. Tiklash uchun boshqa nusxada mahsulot narxini ataylab o'zgartiradi, server to'xtagan paytda **before.db** backup API bilan tiklanadi. Original sxema/indeks/yozuvlar bilan tenglik tekshiriladi. Qayta migratsiya ikki marta, yangi server va HTTP login/sahifalar takror tekshiriladi.
7. Original DB va manba surat hashlarini yakunda qayta solishtiradi. Natijalar `result.json`, `fingerprints.json`, `backup-manifest.json` da; sir/PII chatga chiqarilmaydi.

`--temporary-copy-login` ishlatilsa `haomarket.db` (migratsiya) va `restored.db` (tiklangan/migratsiya) parollari o'zgarmaydi. Ularning alohida `forward-login.db` va `restored-login.db` nusxalarida faqat mavjud operator/omborchi hash/saltlari almashtiriladi. Boshqa barcha user maydonlari va barcha boshqa jadvallar tengligi tekshiriladi. Bu asl parol bilan login qabulini almashtirmaydi.

Joriy dalil: `.audit/migration-20260930-172810-eb42/result.json`; baseline 5c9e84c; 14 eski jadval, 25 noyob media fayli saqlangan. Migratsiya/tiklash va vaqtinchalik nusxa paroli bilan HTTP qabul PASS. Brauzer va asl parol bilan login ushbu repetitsiyada tekshirilmagan.

## Haqiqiy o'tish tartibi — hali bajarilmagan

2026-09-30 qo'shimcha repetitsiya: `f6766c8`, `.audit/migration-20260930-180506-8a79/result.json`. Media alohida `media.zip` ga zaxiralandi; release nusxasidagi fayl ataylab buzilib, 25 fayl arxivdan tiklandi va hashlar tengligi tasdiqlandi. Maxfiy konfiguratsiya faqat ignored papkada zaxiralanib/tiklandi, serverga yuklanmadi; original konfiguratsiya tengligi saqlandi. To'ldirilgan sintetik biznes sozlamalari alohida `settings-recovery.db` nusxasida buzilib, backupdan to'liq tiklandi. Asl nusxaga bu sintetik qiymatlar kiritilmadi.

HTTP qabuldan tashqari tiklangan `restored-login.db` da Edge read-only qabuli o'tdi: mavjud operator/omborchi login, katalog/buyurtmalar/ombor/hisobotlar, 40 viewport o'lchovi (`browser-1790773543600/result.json`). Vaqtinchalik parollar faqat shu nusxada; asl parol qabuli hali ochiq. Joriy URL va ertangi qadamlar FINAL_STATUS.md da.

1. FINAL_STATUS.md dagi yetishmayotgan biznes/hosting/admin ma'lumotlarini to'ldiring. Birinchi superadminni kimga tayinlash bo'yicha qaror oling: originalda operator/warehouse bor, superadmin/product_admin yo'q. Migratsiya rol bermaydi. Asl mavjud login bilan nusxadagi qabulni tugating.
2. Reliz commitini mahkamlang; shu commit bilan yangi original nusxada repetitsiyani qaytaring. `.audit` ichidagi eski ma'lumotni reliz bazasi sifatida olmang. Yangi sxemadagi eski paid_at yoki yetkazish narxlarini taxmin bilan to'ldirmang.
3. Kelishilgan oynada yozuvlarni to'xtating. Ishlayotgan jarayon, DBning mutlaq yo'li, kod commitini qayd eting. SQLite backup API bilan **yakuniy originaldan** yangi backup oling; faol WAL bor bazani oddiy Copy-Item bilan yolg'iz ko'chirmang. Kod, DB va kerakli mediaga SHA-256 manifest tayyorlang; sir konfiguratsiyasini alohida himoyalangan joyda saqlang.
4. Yangi release papkada faqat tasdiqlangan kod, originaldan backup va original media bo'lsin. Mutlaq `HAO_DB_PATH`, `HAO_ENV_FILE`, demo seed=0, Click=0 ni tekshiring. Kutilmagan jadval/user/product soni bo'lsa to'xtang. Import/seed funksiyalarini ishga tushirmang.
5. Faqat shu release DB nusxasida `python -B -c "import server; server.setup_db()"` bajaring; ikkinchi bajarishda o'zgarish bo'lmasin. Eski ustunlar, ID, narx, tarix, user/hash/salt, integrity va media manifestni baseline bilan solishtiring.
6. Shu release env bilan `python -B server.py` ishga tushiring. Production uchun doimiy servis va HTTPS reverse proxy alohida sozlanadi; lokal previewni ommaviy servis deb qabul qilmang. `HAO_COOKIE_SECURE=1` faqat haqiqiy HTTPS muhitda, barqaror maxfiy app secret esa xavfsiz envda saqlanadi.
7. Mavjud asli hisoblar bilan katalog/buyurtma/ombor/hisobotni o'qib qabul qiling. Haqiqiy suratlar, biznes matnlari va yetkazish tariflarini tasdiqlangan qiymatlar bilan admin orqali kiriting; sinov nusxasidagi tariflarni ko'chirmang. Sozlanmagan tarifda checkout bloklanishi kutilgan holat.
8. Qabul dalili va egasining ishga tushirish ruxsatidan keyin trafikni yangi releasega o'tkazing. Eski baza/kod/backup saqlansin. Click tashqi adapter va provider qabuligacha o'chiq qoladi. SMTP/HTTPS/PWA qabulini alohida qayd eting.

## Rollback

1. Yangi yozuvlarni to'xtating va serverni to'xtating. Muammoli reliz bazasini diagnostika uchun alohida backup qiling; zaxiradan keyingi buyurtmalarni yo'qotish oqibatini mas'ul bilan aniqlang.
2. Hashi tekshirilgan mos **eski kod + DB + media** ni yangi bo'sh tiklash papkasiga joylang. Eski `-wal/-shm` ni mustaqil tiklangan backupga qo'shmang; ishlab turgan bazani bosib yozmang.
3. Env DB yo'lini tiklangan nusxaga ulang, seed/Click o'chiq bo'lsin. Shu backup davridagi kodni ishga tushiring, integrity/login/katalog/buyurtma/ombor/hisobotni tekshiring; keyin trafikni qaytaring.
4. Backupdan keyingi yozuvlarni avtomatik birlashtirmang. Bu repetitsiya DBni to'liq tiklash va yangi kod bilan qayta migratsiyani tasdiqladi; production trafikni almashtirish, eski reliz kodiga real rollback va backupdan keyingi buyurtmalarni kelishtirish hali operatsion qabul talab qiladi.
