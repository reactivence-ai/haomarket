## 2026-10-10: Waitress HTTP server - joriy holat

**BAJARILDI:** Waitress 3.0.2 + mavjud Handler uchun WSGI adapter; doimiy sessiya navbati, aniq proxy IPga ishonch, alohida LAN/HTTPS konfiguratsiya va managed stop.

**AMALDA TEKSHIRILDI:** 6 HTTP regressiya, 9 durable-runtime guruh, Edge login/savat/restart/profil/checkout; 8 parallel client, 30.91s, 418 request, p95 1437ms, p99 1938ms, HTTP/transport xatosi0. SQLite yozuv toqnashuvi, takroriy buyurtma, drain/restart va proxy spoof rad etilishi alohida nusxalarda sinaldi. Bu hosting sigimi emas.

**OCHIQ:** real HTTPS/proxy/sertifikat, OS service/autostart, monitoring/private disk ACL/backup va uzun production yuklama/DoS qabuli. #23/#225 materiallari, real telefon/PWA va biznes shartlari ochiq; Click tanaffusda. Tasdiqlangan dizayn saqlandi.

Yangi lokal server: http://127.0.0.1:61418/ . Asosiy LAN63473/origin56514 almashtirilmadi. Quyidagi avvalgi HTTP transport ochiq qaydlari tarixiy; joriy lokal holat [HTTP_SERVER_ACCEPTANCE.md](HTTP_SERVER_ACCEPTANCE.md), buyruqlar va rollback [HTTP_SERVER_RUNBOOK.md](HTTP_SERVER_RUNBOOK.md) da. Production deployment PASS emas.

---

# Sessiya, kirish cheklovi va server lifecycle — 2026-10-10

Boshlanish aca081e; buyurtma oqimi qayta yaratilmagan. Mobil dizaynning foydalanuvchi qabuli saqlanadi. Asosiy LAN63473/proxy PID3004 va origin56514/PID26116 qayta ishga tushirilmagan: undagi mavjud xotira sessiyalariga tegilmadi.

## Amalga oshirilgan

- `runtime_state.py`: mahsulot bazasidan alohida private SQLite; sessiya/CSRF/savat/auth_stamp va muddati saqlanadi. Cookie ID bazada SHA256 bilan indekslanadi. Imzo kaliti HAO_APP_SECRET dan, lokal muhitda u berilmasa bir marta private state DBda yaratiladi; restartda o‘zgarmaydi.
- Mavjud 2 soatlik sessiya muddati saqlandi. Chiqishda ID/CSRF rotatsiyasi, eski ID o‘chishi; user blok/rol/parol o‘zgarishida saqlangan sessiyalar bekor qilinadi. Har so‘rovdagi mavjud user/auth_stamp himoyasi qolgan. Kechikkan UPDATE o‘chirilgan sessiyani INSERT qilib tiklay olmaydi.
- Kirish va mavjud boshqa POST cheklovlari doimiy atomik hisoblagichga ko‘chirildi: IP+endpoint, odatda10/60soniya; mavjud autosave60 chegarasi saqlangan. To‘g‘ri/noto‘g‘ri login urinishlari birgalikda sanaladi, restart reset qilmaydi. Xabar qolgan soniyani o‘zbekcha ko‘rsatadi. X-Forwarded-For ko‘r-ko‘rona ishonchli deb olinmaydi.
- `BEGIN IMMEDIATE` hisoblagich va sessiya o‘zgarishlarini alohida jarayonlarda ham ketma-ket qiladi. Dinamik so‘rov uchun qisqa state tranzaksiyasi response headersgacha; POST body oldin o‘qiladi. Expired sessiya va60soniyadan eski urinishlar keyingi state so‘rovida indexed DELETE bilan tozalanadi. Server butunlay jim tursa tozalash keyingi so‘rovgacha kechikadi.
- `tools/run_service.py`: alohida LAN/HTTPS-staging profili, explicit env, absolut DB/state/run yo‘llari, read-only schema/quick_check, Click/seed o‘chiq talabi, cookie/baseURL/secret tekshiruvi. Faqat127.0.0.1 bind. Seed va katalog sync qilmaydi; migratsiya avval nusxada alohida bajariladi.
- Sirlarni chiqarmaydigan status/lifecycle logi:2MiB×5 faylgacha; request URL/body/cookie/contactlar yozilmaydi.20soniya socket timeout, SIGINT/SIGTERM yoki lokal `stop.request`, boshqa threaddan shutdown va tugayotgan handlerlarni kutish.
- `server.py` bevosita ishga tushirilganda ham DB yonida `.state.sqlite` default doimiy holat yo‘li ishlatiladi. Import qiluvchi eski test/preview launcher HAO_STATE_PATH bermasa tarixiy memory rejimida qoladi. Production/stagingga o‘tishda managed launcher shart; eski LAN jarayoni aynan shu sabab hozircha alohida.

## Amalda tekshirildi

Alohida `.audit/durable-1791607292/haomarket.db`, mavjud hisoblar nusxasi. Yangi admin/rol yo‘q. Sessiya DB `runtime.sqlite`. Asl yoki namoyish bazasiga yozilmadi. Sinov hisoblari yakunda oldingi ustun/hash/rol/status qiymatlariga tiklandi. Yangi buyurtma yaratilmadi.

| Tekshiruv | Natija / dalil |
|---|---|
| Login → haqiqiy process stop/start → profil/savat/checkout | PASS, HTTP: token/sessiya va savat saqlangan; profil/checkout200 |
| Chiqish → restart → oldingi cookie replay | PASS, eski cookie profilga kira olmadi |
| Sessiya muddati tugashi | PASS, faqat test state DB muddati o‘tmishga surildi; restartdan keyin rad/prune. Ikki soat real kutish emas |
|10 noto‘g‘ri login → restart | PASS, keyingi urinish429 |
| Cheklov tugashi | PASS, real61soniya kutildi; keyingi urinish autentifikatsiyagacha yetdi (noto‘g‘ri parol401) |
|14 parallel HTTP urinish | PASS: aynan10×401,4×429; chegara oshmadi |
|4 process/18 store urinish | PASS:10 qabul,8 cheklov; alohida disposable state |
| Blok/rol o‘zgarishi va qayta tiklash | PASS, mavjud superadmin form endpointi; restartdan so‘ng eski sessiya rad, rol tiklash uni qaytarmaydi |
| Parol almashtirish | PASS, faqat nusxadagi mavjud hisob; eski sessiya restartda rad. Nusxa hisob yozuvi keyin to‘liq tiklandi |
| Logout/revoke/expiry/rollback/stable signing key | PASS,2 unit test `tools/test_runtime_store.py` |
| Oldingi revocation regressiyalari | PASS,2 tegishli `test_role_workflow` testi, `.audit/actions-e29d87fa88c4` |
| Konfiguratsiya | PASS:6 holat — LAN valid, noto‘g‘ri secure LAN, Click enabled, relative state, HTTPS secretsiz rad; HTTPS+secure+testsecret faqat --check valid |
| Brauzer | PASS, haqiqiy Edge login formasi → #22 variant43/savat1 → managed restart → shu browser profil/checkout → saqlangan savat.1280/390px PNGlar; telefon emulyatsiyasi |
| Saqlash | PASS, preservation helper: asl/source baza va89 oldingi rasm teng. LAN listener PIDlari oldingidek |

HTTP dalili: `result.json` (9 qabul guruhi), config `config-results.json`, launcher `run/service.log`, browser `browser-1791607480916/result.json` (6 amal) shu fixture ichida. Birinchi browser nusxasida eski presentation sidecar ko‘chmaganligi uchun paypoq placeholder ko‘rindi; asosiy saytda surat yo‘qolmadi. Mavjud sidecar aynan yangi DBga bog‘lanib ko‘chirildi va browser qabul qayta bajarildi. Yakuniy browser katalogi `browser-*` ichidagi eng oxirgi passed natija; ma’lumot o‘ylab topilmadi.

Yakuniy Edge dalili: `.audit/durable-1791607292/browser-1791607781672/result.json` PASS, browser-errors=[]; [desktop savat](.audit/durable-1791607292/browser-1791607781672/durable-cart-1280.png), [mobil savat](.audit/durable-1791607292/browser-1791607781672/durable-cart-390.png).

HTTP/parol/parallel testlari brauzerda bosilgan deb belgilanmaydi. Real brauzer tekshiruvi yuqoridagi qisqa login/savat/restart/profil/checkout yo‘li bilan cheklangan.

## Production holati va ochiq bandlar

**Production PASS emas.** Amaldagi adapter `ThreadingHTTPServer/SimpleHTTPRequestHandler`; Python [http.server rasmiy hujjati](https://docs.python.org/3.12/library/http.server.html) uni production uchun tavsiya etmaydi. Bu safar transportni WSGI/ASGIga katta qayta yozish o‘rniga mavjud adapterga mos mahalliy/staging lifecycle tayyorlandi. Faqat proxy ortiga qo‘yish bu cheklovni bartaraf qilmaydi.

[socketserver rasmiy hujjati](https://docs.python.org/3.12/library/socketserver.html) bo‘yicha shutdown serve_foreverdan boshqa threadda va server_close bilan; handler tugashini kutish aniq yoqilgan. Log rotation standart [RotatingFileHandler](https://docs.python.org/3.12/library/logging.handlers.html#rotatingfilehandler) orqali.

Qolganlari: productionga mos transport/adapter, yuklama va DoS qabuli; state tranzaksiyasi dinamik so‘rovlarni ketma-ket qilishining yuklama chegarasi; trusted proxy orqali haqiqiy client IP siyosati (hozir bevosita socket IP, LAN proxy ortidagi mijozlar bitta limitni bo‘lishadi); HTTPS/cookie amaliy tashqi qabul, Windows service/autostart/monitoring; disk ACL/backup/retention va crash/power-loss qabuli. State fayli OneDrive/network diskda production uchun ishlatilmasin. SMTP/PWA OS va jismoniy telefon qabuli ochiq.

Click ikkala bayrog‘i0, provider ishi tanaffusda. #23/#225 va [yagona materiallar ro‘yxati](CATALOG_MISSING_MATERIALS.md) o‘zgarishsiz ochiq. Domen/tunnel/firewall yoki haqiqiy to‘lovga tegilmadi.

Ishga tushirish/to‘xtash: [RUNTIME_RUNBOOK.md](RUNTIME_RUNBOOK.md). Izolyatsiyalangan ko‘rik: http://127.0.0.1:50945/; LAN namoyish http://192.168.19.100:63473/ o‘zgarmagan. Yangi persistent backend faqat yangi sinov serverida amalda yoqilgan; asosiy LANda sessiyalarni uzmaslik uchun hozircha eski process saqlanmoqda.
