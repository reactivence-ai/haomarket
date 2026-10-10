# Waitress ishga tushirish va qaytish tartibi

**Keyingi bosqich:** Windows test task/supervisor, avtomatik tiklanish, health va yangi start/stop/rollback buyruqlari [SERVER_OPERATIONS_REPORT.md](SERVER_OPERATIONS_REPORT.md) da. Ushbu eski qo‘lda ishga tushirish tartibi saqlanadi; asosiy server tasklari o‘zgartirilmagan.

2026-10-10. Ishchi papka: `C:\Users\AORUS\OneDrive\Desktop\Haomarket\.audit\final-work`.
Bu ko‘rsatma asosiy LAN/domenni almashtirmaydi. [Sinov natijalari va chegaralar](HTTP_SERVER_ACCEPTANCE.md).

## Muhit

Yangi muhit uchun `python -m venv .venv`, keyin `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. Joriy lokal venv tayyor (Pillow mavjud system-site-packagesdan, Waitress 3.0.2 venvda). Oddiy `python server.py` eski diagnostik transportni ochadi; yangi managed server quyidagi buyruq orqali ishlaydi.

`config/lan.env.example` va `config/https-staging.env.example` alohida namunalar. Nusxasini ignored lokal envga saqlang. `HAO_DB_PATH`, `HAO_STATE_PATH`, `HAO_RUN_DIR` mutlaq va alohida yo‘llar; baza oldindan migratsiya qilingan nusxa bo‘lsin. Managed startup migratsiya/seed bajarmaydi. State fayli signing key va sessiyalarni saqlaydi: sir sifatida himoyalang, veb/media ichiga qo‘ymang. Production uchun OneDrive/network disk ishlatmang.

## Hozirgi alohida sinov serveri

URL: http://127.0.0.1:61418/

PowerShell, ishchi papkadan:

```powershell
# Konfiguratsiyani tekshirish (server ochmaydi)
.\.venv\Scripts\python.exe -B tools/run_service.py --env .audit/durable-1791608332/test.env --profile lan --check

# Faqat server to‘xtagan bo‘lsa, foreground ishga tushirish
.\.venv\Scripts\python.exe -B tools/run_service.py --env .audit/durable-1791608332/test.env --profile lan
```

Ayni portda ikkinchi nusxa ochmang. Foregroundda Ctrl+C yoki boshqa PowerShellda:

```powershell
New-Item -ItemType File -Force .audit/durable-1791608332/run/stop.request
```

`run/run.json` yo‘qolishi va process chiqishini kuting. Faol so‘rovlarga 30s, task shutdown 30s, javob bufferiga 5s beriladi; majburiy process kill oddiy to‘xtatish emas. Restart uchun mavjud cheklangan helper:

```powershell
.\.venv\Scripts\python.exe -B tools/restart_durable_review.py .audit/durable-1791608332
```

Faqat ushbu fixture boshqariladi. Log `run/service.log`, 2MiB × 5; event/status/davomiylik, token/parol/forma/URL qiymatlari yozilmaydi. DB va state restartda saqlansin. `HAO_APP_SECRET` ni har startda yangidan yaratmang.

## Kelajakdagi HTTPS

`HAO_BASE_URL=https://example.test`, `HAO_COOKIE_SECURE=1`, barqaror private `HAO_APP_SECRET` (kamida32 belgi), `HAO_TRUSTED_PROXY` aniq proxy IP, `HAO_HTTP_THREADS=4`; Click0/0, seed0. Namuna domenni haqiqiy tashqi origin bilan almashtirish kelajakdagi alohida deploy ishidir. Hozir hech narsa domen/tunnelga qo‘llanmadi.

Waitress faqat127.0.0.1ga bind qiladi. Shu kompyuterdagi proxy uchun127.0.0.1 ishonch manbai: boshqa lokal jarayon ham shu ishonch chegarasida bo‘lishini hisobga oling. Proxy internetdan kelgan X-Forwarded-Forni qo‘shib yubormay, haqiqiy remote IP bilan almashtirsin. Faqat X-Forwarded-For va X-Forwarded-Proto ruxsat etilgan; begona proxy headerlari tozalanadi. Host konfiguratsiyadagi origin bilan tekshiriladi.

`config/nginx-https.conf.example`: TLS sertifikat yo‘llari, fixed Host, overwrite client IP/proto, request limit/timeouts; faqat namuna. Sertifikat, nginx -t va tashqi real HTTPS hali tekshirilmagan. LAN profili proxy headeriga ishonmaydi va HTTP cookie ishlatadi; HTTPS-staging esa HTTP/mos kelmagan Hostni rad etadi. LAN xavfsiz cookie konfiguratsiyasi sifatida ishlatilmasin.

## Oldingi versiyaga qaytish

1. Faqat yangi sinov instance’ni yuqoridagi stop bilan to‘xtating. Asosiy LANga tegmang.
2. DB va private state’ni to‘xtagan holatda, media/originallar va lokal env bilan birga yangi private backupga nusxalang. Ishlayotgan SQLite faylni oddiy copy qilmang; SQLite backup API yoki stopdan keyingi nusxa ishlating.
3. Zarur bo‘lsa alohida checkout yarating: `git worktree add --detach .audit/rollback-runtime 60a6373`. Hozirgi ishchi o‘zgarishlarni reset qilmang.
4. Shu checkoutning `tools/run_service.py` faylini mavjud venv Python orqali mutlaq env yo‘li bilan ishga tushiring. Envdagi DB/state/run yo‘llari mutlaq bo‘lsin. Shu bosqich biznes baza sxemasini o‘zgartirmagan: joriy DB/state saqlanadi, yangi buyurtma yoki session revocationni eski backup bilan yo‘qotmang. Ignored upload/original/responsive media kerak bo‘lsa backupdan alohida checkoutga nusxalanadi; asl fayllar ustiga yozilmaydi.
5. `60a6373` transporti faqat lokal diagnostik qaytish; production deb ishlatmang. Yangi versiyaga qaytishda yana faqat shu instance’ni to‘xtatib, yangi runner va ayni DB/state/envdan foydalaning.

Private state backupini ortga tiklash bekor qilingan sessiyalarni qaytarishi mumkin; bunday disaster recovery alohida revocation/key siyosati bilan bajariladi. Ushbu turn ichida rollback checkout yoki haqiqiy hosting deploy bajarilmadi.
