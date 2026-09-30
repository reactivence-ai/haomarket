# HAO Market - joriy holat (2026-09-23)

## Eng yangi holat: 2026-09-30, ichki adminlar modeli

Quyidagi 2026-09-23 bo'limlari tarixiy. Joriy reja `IMPLEMENTATION_PLAN.md`, dalillar `REVIEW_REPORT.md` oxirida.

- Mahsulotlarni ichki administratorlar boshqaradi. Seller yozish endpointlari yopilgan; mustaqil sotuvchi ro'yxatdan o'tishi/kabineti keyingi bosqichga qoldirilgan.
- 1-bosqich nusxada bajarildi: server vakolatlari, superadmin hisob/rol/status boshqaruvi, mahsulot admini yaratish/tahrirlash/tavsif/manba/narx/arxivlash, amallar jurnali. Operator mavjud status zanjirida tayyorlash/jo'natish/yetkazishni ham bajaradi; qoldiqni faqat ombor/superadmin o'zgartiradi, sabab majburiy.
- Asl bazaning 14 jadvali o'zgarmagan. Migratsiya nusxada description/source ustunlari va admin_audit jadvalini qo'shadi; eski ID/yozuvlar saqlanadi.
- Joriy sinov URL: http://127.0.0.1:50631; admin kirish `/kirish?next=/admin`. Nusxa `.audit/manual-20260930-144940-597a/haomarket.db`. Eski 53457 serveri to'xtatilgan, fayllari saqlangan. Admin loginlar shu yangi nusxadagi ignored ADMIN_LOGIN.txt da.
- P0 8/8, P1 10/10, release 5/5, admin 9/9; adminning real brauzer ko'rinishi va pointer amallari hali tekshirilmagan.
- Keyingi bosqich: kategoriya/xususiyatlar, SKU va rasmlar; keyin variant ombori/qaytarish, alohida to'lov tasdig'i/Click va davrli hisobotlar. Universal katalog/dizayn/Click rejada qoladi.

Bu ishda sayt ommaga chiqarilmadi, real to'lov yoqilmadi. Asl DB dagi 14 jadval oxirgi ish oldi zaxira bilan teng. Asl rasm fayllari, mahsulotlar, foydalanuvchilar va buyurtmalar saqlandi.

## Bosqichlar va dalillar

| Bosqich | Fayllar | Tekshiruv |
|---|---|---|
| Boshlang'ich P0/P1 va backup | backups/finish-20260923-165542/ | P0 8/8, P1 10/10; ZIP/SQLite yaxlit |
| Umumiy dizayn va hisoblagich | server.py, assets/marketplace.css | Katalog/mahsulot/savat/checkout/profil bir xil header, viewport va stylesheet; har birida cart=3 tasdiqlandi |
| Rasm shaffofligi | server.py, assets/photo-pending.svg | ID 201 demo rasmini yashirish va original fayl saqlanishi HTTP testidan o'tdi; barcha bir xil image yo'llari dinamik aniqlanadi |
| Tasdiqlanmagan va'dalar | server.py | Faol bosh sahifa/katalog/mahsulotda Click, bepul yetkazish, 14 kun va 1-3 kun va'dalari yo'q; eski arxiv footer/header ishlatilmaydi |
| Xarid yo'li | tools/test_release.py | Variant -> add -> PATCH quantity=3 -> invalid address 422 -> saved address -> order total/variant/address tekshirildi |
| PWA | manifest.webmanifest, sw.js, offline.html, assets/pwa.js, assets/icon.svg, assets/icon-192.png, assets/icon-512.png | Manifest/ikonkalar/statik allowlist HTTP tekshirildi; JS VM da 8 kesh siyosati tekshiruvi o'tdi |
| Xavfsiz startup | server.py, .env.example | HAO_DB_PATH/HAO_ENV_FILE bilan nusxada python server.py ishga tushdi; mavjud yozuvlar o'zgarmadi; demo seed faqat opt-in |
| Git va hujjatlar | .gitignore, README.md, RESTORE.md, PROJECT_STATUS.md | git init; 7 tur maxfiy/runtime yo'llar git check-ignore dan o'tdi; remote/push yo'q; lokal commitlar keyingi review bosqichida yaratildi |

## Yakuniy testlar

- python -B tools/test_p0.py: 8/8 PASS.
- python -B tools/test_p1.py: 10/10 PASS, jumladan parallel checkout va transactional rollback.
- python -B tools/test_release.py: 3/3 PASS.
- tools/test_sw.mjs dagi siyosat Node VM modelida 8 tekshiruvdan o'tdi (real browser service worker emas).
- Asl database yozuvlari: 14 jadval o'zgarmagan.
- Hozircha brauzer vositasi apps/browsers ro'yxatini bo'sh qaytardi. Mobil/desktop screenshot, real tugma bosish, PWA install va offline rejim BRAUZERDA TEKSHIRILMAGAN.

## Ma'lumot kutilmoqda

| Qism | Kerakli ma'lumot | Hozirgi holat |
|---|---|---|
| Email | SMTP/API provayderi, jo'natuvchi domen/manzil, domen tasdiqlashi, production base URL; sirlarni xavfsiz lokal sozlash usuli | Tokenlar bor, real yuborish adapteri yo'q |
| To'lov | Click/Payme merchant shartnomasi va sandbox, webhook domeni, imzo talablari, refund/fiskal chek talablari | Real to'lov o'chirilgan; naqd usul bor |
| Naqd pul | Pulni kim qabul qilib tasdiqlashi, rollar va audit qoidasi | Delivered avtomatik paid qilinmaydi; tasdiqlash interfeysi kerak |
| Yetkazish | Hududlar, kuryer, tarif, muddat va bepul yetkazish shartlari | Manzil va status bor; tarif/tracking yo'q |
| Qaytarish | Tasdiqlangan muddat, istisnolar, xarajat va ariza jarayoni | 14 kun va'dasi yashirilgan |
| Mahsulot fotosuratlari | Mahsulot IDsi bilan mos, foydalanishga ruxsatli rasmlar va tasdiqlovchi shaxs | Umumiy rasmlar neytral belgi, qolganlari tasdiqlanmagan namuna sifatida |
| Administrator | Superadmin kim, rol berish/bloklash, mahsulot moderatsiyasi va audit siyosati | Operator/omborchi/sotuvchi bor; superadmin UI tugallanmagan |
| Huquqiy matnlar | Tasdiqlangan oferta, maxfiylik va ro'yxatdan o'tish shartlari | Eski shablon matnlari yuridik tasdiqdan o'tmagan; ommaviy ishga tushirishga tayyor deb hisoblanmaydi |

Sirlarni chat yoki Gitga joylamang. Akkaunt/provayder va biznes qoidasi tanlangach, maxfiy qiymatlar lokal himoyalangan konfiguratsiyaga kiritiladi.

## Keyingi mustaqil texnik ishlar

Brauzer ulanishi tiklanganda 360/390/768/1280px ko'rinishlar, klaviatura/fokus, real variant tanlash, ko'p tabdagi hisoblagich, PWA o'rnatish/yangilash/offline tekshirilsin. Joriy testlar HTTP/DB va SW modelini qamrab oladi; UI renderiga kafolat bermaydi. Ishlayotgan eski serverni yangi kodga o'tkazish alohida restartni talab qiladi.

## Keyingi review bosqichi

87 ta untracked fayl tekshirildi. HTML dagi eski CSRF, kuzatuv tokenlari, telefon va manzil nusxalari anonimlashtirildi. Mobil miqdor tugmalari 44px va cheklangan input kengligiga otkazildi. SW v2 offline cache hit, private/POST/navigation, no-store/private/redirect/query va scoped activation sinovlaridan otdi. P0 8/8, P1 10/10, release 3/3. Tafsilot: REVIEW_REPORT.md.
