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
