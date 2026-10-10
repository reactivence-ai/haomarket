> 2026-10-10: tashqi HTTPS xarid qabuli yakunlandi. [HTTPS_PURCHASE_ACCEPTANCE.md](HTTPS_PURCHASE_ACCEPTANCE.md): HTTP308, desktop1280/mobil390 real Edge oqimi, buyurtmalar43/44, Secure sessiya va logout PASS. Profil chiqish tugmasi tiklandi. Waitress59305/PID5464 va tunnel ishlamoqda; Click0/0. Haqiqiy telefon, reboot/boot, monitoring, Click provider va #23/#225 materiallari ochiq.

## 2026-10-10 16:45: tashqi ulanish tiklandi

Yangi HTTPS-staging Waitress59305, alohida sinov DB, mavjud tunnel: apex/www200, health/katalog/rasm/static200. [Amaldagi holat va stop buyruqlari](TUNNEL_RESTORE_REPORT.md). Bu production mijoz bazasini chiqarish emas. HTTP redirect, to‘liq sessiya/browser/proxy qabuli, reboot va monitoring ochiq; Click o‘chiq. Quyidagi1033 qaydlari tarixiy.

## 2026-10-10: haqiqiy domen tekshiruvi

TLS PASS; ilova uchun HTTPS qabul FAIL:530/error1033, HAO tunnelida0 connection, eski59305 origin yopiq. Tashqi sessiya/xarid va mixed content hali tekshirilmadi; konfiguratsiya o‘zgarmadi. [Vaqt/URL/Ray dalillari va aniq konfiguratsiya farqi](HTTPS_ACCEPTANCE_REPORT.md). Oldingi lokal soak qaytarilmadi.

## 2026-10-10: Windows kuzatuv bosqichi

Task/supervisor, health endpoint va private bounded log tayyor; alohida Windows taskda start/stop/crash recovery sinaldi. Haqiqiy reboot/logon va tashqi HTTPS hali PASS emas. [Yagona dalil va aniq HTTPS qabul tartibi](SERVER_OPERATIONS_REPORT.md). Asosiy domen/tunnel/LAN saqlanadi.

## 2026-10-10: Waitress HTTP server - joriy holat

**BAJARILDI:** Waitress 3.0.2 + mavjud Handler uchun WSGI adapter; doimiy sessiya navbati, aniq proxy IPga ishonch, alohida LAN/HTTPS konfiguratsiya va managed stop.

**AMALDA TEKSHIRILDI:** 6 HTTP regressiya, 9 durable-runtime guruh, Edge login/savat/restart/profil/checkout; 8 parallel client, 30.91s, 418 request, p95 1437ms, p99 1938ms, HTTP/transport xatosi0. SQLite yozuv toqnashuvi, takroriy buyurtma, drain/restart va proxy spoof rad etilishi alohida nusxalarda sinaldi. Bu hosting sigimi emas.

**OCHIQ:** real HTTPS/proxy/sertifikat, OS service/autostart, monitoring/private disk ACL/backup va uzun production yuklama/DoS qabuli. #23/#225 materiallari, real telefon/PWA va biznes shartlari ochiq; Click tanaffusda. Tasdiqlangan dizayn saqlandi.

Yangi lokal server: http://127.0.0.1:61418/ . Asosiy LAN63473/origin56514 almashtirilmadi. Quyidagi avvalgi HTTP transport ochiq qaydlari tarixiy; joriy lokal holat [HTTP_SERVER_ACCEPTANCE.md](HTTP_SERVER_ACCEPTANCE.md), buyruqlar va rollback [HTTP_SERVER_RUNBOOK.md](HTTP_SERVER_RUNBOOK.md) da. Production deployment PASS emas.

---

# Hosting, HTTPS va email qabuli

**2026-10-10 yangilanishi:** sessiya/savat va rate-limit uchun private SQLite saqlash, managed konfiguratsiya/log/stop tayyor va alohida nusxada restart/parallel sinovdan o‘tgan. [Joriy dalil](DURABLE_RUNTIME_REPORT.md), [ishga tushirish](RUNTIME_RUNBOOK.md). Quyidagi “xotirada” qaydi eski import launcher va hozir tegilmagan LAN jarayoniga tegishli; yangi managed runtime uchun yopilgan. HTTP transport/HTTPS/production yuklama, autostart va tashqi xizmat qabuli hali ochiq.

2026-09-30: lokal funksional sinovlar o'tgan; production deploy bajarilmagan. Ishga tushirish ruxsati va muhit ma'lumotlari kelmaguncha ommaviy xizmat ochilmaydi.

## Tayyorlangan

- `mailer.py`: `HAO_MAIL_MODE=smtp` bo'lganda STARTTLS yoki implicit TLS, sertifikat/hostname tekshiruvi, timeout va header validatsiyasi. Login faqat TLSdan keyin. Plaintextga tushish va provider xatosini foydalanuvchiga chiqarish yo'q. Standart `disabled`.
- `.env.example`: `HAO_SMTP_HOST`, `HAO_SMTP_PORT`, `HAO_SMTP_SECURITY=starttls|ssl`, `HAO_SMTP_FROM`, kerak bo'lsa `HAO_SMTP_USER` va `HAO_SMTP_PASSWORD`. Sirlar haqiqiy envda, Git/chatda emas. Lokal `log` rejimi haqiqiy email yubormaydi.
- Tasdiqlash va parol tiklash havolalari `HAO_BASE_URL` dan; Host headerdan olinmaydi. Ommaviy origin HTTPS bo'lishi shart; loopback HTTP faqat lokal sinovga.
- 6 lokal test: TLS tartibi, implicit TLS, noto'g'ri konfiguratsiya/header, provider xatosi, origin validatsiyasi, mavjud nusxa hisobining HTTP reset havolasi. Transport mock qilingan: real SMTP/delivery/SPF/DKIM/DMARC qabul qilinmagan.

Transport API manbasi: [Python smtplib](https://docs.python.org/3/library/smtplib.html).

## Productiondan oldingi texnik ishlar

1. Hosting/OS va domen tanlang; TLS sertifikati, reverse proxy, private bind/firewall, request limitlari, doimiy servis, health/monitoring va log redaksiyasini stagingda sozlang. Hozirgi `ThreadingHTTPServer` lokal prototip: uni proxy ortiga qo'yishning o'zi production tayyorligini isbotlamaydi. Production server adapteri va yuk/xavfsizlik qabuli muhitga mos alohida ish bo'lib qoladi. [Python http.server cheklovi](https://docs.python.org/3/library/http.server.html).
2. Hozir sessiya/savat va rate-limit hisoblagichlari jarayon xotirasida. Restartda yo'qolishi va ko'p workerda umumiy bo'lmasligini hisobga olib, production uchun barqaror sessiya/rate-limit saqlashni tanlang va sinang. Bu qism amalga oshirilgan deb belgilanmaydi.
3. SQLite va media uchun doimiy lokal disk, backup/retention va tiklash mas'ulini belgilang; production DBni OneDrive sinxronizatsiyali papkada ishlatmang. `MIGRATION_RUNBOOK.md` bo'yicha DB + media + konfiguratsiyani birga tiklang.
4. Mutlaq `HAO_DB_PATH`, `HAO_ENV_FILE`, barqaror maxfiy `HAO_APP_SECRET`, HTTPS `HAO_BASE_URL`, `HAO_COOKIE_SECURE=1`, `HAO_SEED_DEMO=0`, `HAO_CLICK_ENABLED=0`. SMTP faqat tasdiqlangan provayder va yuboruvchi bilan yoqiladi. Noto'g'ri BASE_URL ishga tushirishdan oldin `python -B -c "import server; server.mailer.base_url()"` orqali tekshiriladi (origin konsolga chiqarilmaydi).
5. Provayder tasdiqlagan SMTP endpoint/port/TLS turi, yuboruvchi domen va credentiallarni xavfsiz topshiring. Stagingdagi mavjud sinov hisobida email tasdiqlash/tiklash, havola origin/muddati, yuborish muvaffaqiyatsizligi va spamga tushmaslikni tekshiring. Hozir real email yuborilmadi.
6. Production ma'lumotlari bilan qabul, PWA OS install va Click provider sinovini alohida bajaring; deploy va trafikni almashtirish uchun egasining ruxsati kerak.

Bu ishlarni faqat tashqi credential kiritish deb hisoblamang: production serving/session arxitekturasi va Click outbound adapteri ham qolgan texnik ishlardir. Ularning muhit/protokol qarorlari noma'lum; joriy lokal ishlar ularni yopmaydi.
