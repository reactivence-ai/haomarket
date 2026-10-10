## 2026-10-10: Waitress HTTP server - joriy holat

**BAJARILDI:** Waitress 3.0.2 + mavjud Handler uchun WSGI adapter; doimiy sessiya navbati, aniq proxy IPga ishonch, alohida LAN/HTTPS konfiguratsiya va managed stop.

**AMALDA TEKSHIRILDI:** 6 HTTP regressiya, 9 durable-runtime guruh, Edge login/savat/restart/profil/checkout; 8 parallel client, 30.91s, 418 request, p95 1437ms, p99 1938ms, HTTP/transport xatosi0. SQLite yozuv toqnashuvi, takroriy buyurtma, drain/restart va proxy spoof rad etilishi alohida nusxalarda sinaldi. Bu hosting sigimi emas.

**OCHIQ:** real HTTPS/proxy/sertifikat, OS service/autostart, monitoring/private disk ACL/backup va uzun production yuklama/DoS qabuli. #23/#225 materiallari, real telefon/PWA va biznes shartlari ochiq; Click tanaffusda. Tasdiqlangan dizayn saqlandi.

Yangi lokal server: http://127.0.0.1:61418/ . Asosiy LAN63473/origin56514 almashtirilmadi. Quyidagi avvalgi HTTP transport ochiq qaydlari tarixiy; joriy lokal holat [HTTP_SERVER_ACCEPTANCE.md](HTTP_SERVER_ACCEPTANCE.md), buyruqlar va rollback [HTTP_SERVER_RUNBOOK.md](HTTP_SERVER_RUNBOOK.md) da. Production deployment PASS emas.

---

# Mahalliy/staging serverni boshqarish

Ishchi kod: `.audit/final-work`. Production transporti hali qabul qilinmagan; ommaga ochmang. Asosiy63473/56514 serverini bu yo‘riqnoma bilan hozir almashtirmang.

## Hozirgi izolyatsiyalangan nusxa

PowerShellda ishchi kod katalogidan tekshirish:

```powershell
python -B tools/run_service.py --env .audit/durable-1791607292/test.env --profile lan --check
```

Mavjud test serverini tartibli qayta ishga tushirish (faqat shu fixture):

```powershell
python -B tools/restart_durable_review.py .audit/durable-1791607292
```

To‘xtatish:

```powershell
New-Item -ItemType File -Force .audit/durable-1791607292/run/stop.request
```

`run/run.json` yo‘qolishini va `service.log`da `stopped`ni kuting. Bu boshqa loyihani yoki LAN serverini to‘xtatmaydi. Qo‘lda foreground ishga tushirilsa Ctrl+C ham tartibli yopadi:

```powershell
python -B tools/run_service.py --env .audit/durable-1791607292/test.env --profile lan
```

Bitta portda ikkinchi instance boshlamang. Background PowerShell `Start-Process` ishlatilsa `-WindowStyle Hidden`, stdout/stderrni private runtime logga yo‘naltiring. PID/port `run/run.json`da; token/secret u yerga yozilmaydi.

## Yangi muhit uchun konfiguratsiya

- `HAO_DB_PATH`: oldindan migratsiya qilingan baza nusxasining absolut yo‘li. Asl bazani avtomatik migratsiya qilmaydi.
- `HAO_STATE_PATH`: **alohida**, private absolut SQLite yo‘li; sessiya, CSRF, savat, limit va lokal signing key mavjud. Uni public assetsga qo‘ymang/Gitga kiritmang.
- `HAO_RUN_DIR`: private absolut log/control katalogi. Har xizmatning o‘z katalogi bo‘lsin.
- `HAO_PORT`, `HAO_BASE_URL`: tanlangan port/origin; process faqat loopbackga bind qiladi. Mavjud LAN proxy o‘zgartirilmaydi.
- `HAO_CLICK_ENABLED=0`, `HAO_CLICK_HOSTED_ENABLED=0`, `HAO_SEED_DEMO=0`; SMTP hozir `HAO_MAIL_MODE=disabled`.
- LAN: HTTP base URL va `HAO_COOKIE_SECURE=0`. Bu Secure cookie/PWA install uchun HTTPS sinovi emas.
- Kelajak `--profile https-staging`: HTTPS base URL, `HAO_COOKIE_SECURE=1`, kamida32 belgili maxfiy **doimiy** `HAO_APP_SECRET`; alohida env/state/run/DB. Bu profil TLS terminator yaratmaydi; real HTTPS reverse proxy alohida sozlanadi va sinovdan o‘tadi.

LANda secret berilmasa state DBda bir martalik random key saqlanadi. HAO_APP_SECRET berilsa har restartda aynan o‘sha qiymat ta’minlansin. Secret/state faylini almashtirish yoki yo‘qotish sessiyalarni bekor qiladi. Ataylab kalit aylantirish maintenance jarayoni sifatida rejalashtirilsin.

Avval DB+media+konfiguratsiya+state zaxirasi; state backup juda maxfiy, alohida ACL/retention bilan. Eski session backupni tiklash bekor qilingan sessiyalarni qaytarishi mumkin: disaster restoredan keyin state sessiyalarini bekor qilish/kalit aylantirish kerak. Faqat sessiya saqlash uchun runtime faylni oddiy restartda tozalamang. SQLite backup API yoki to‘xtatilgan xizmatda nusxa oling. Production disk OneDrive/network share bo‘lmasin.

Eski import-based launcherlar HAO_STATE_PATH bermasa memory rejimida; ularni production yo‘li deb qabul qilmang. Mavjud xotira sessiyalarini avtomatik eksport qiladigan xavfli ko‘chirish kiritilmadi. LANdan yangi persistent processga ilk o‘tish maintenance paytida bir marta qayta login talab qiladi; keyingi odatiy restartlar sessiyani saqlaydi.

Rasmiy asos: [Python socketserver lifecycle](https://docs.python.org/3.12/library/socketserver.html), [HTTP server cheklovi](https://docs.python.org/3.12/library/http.server.html). Haqiqiy production/HTTPS/yuklama qabuli hali ochiq.
