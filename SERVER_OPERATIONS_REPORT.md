> 2026-10-13 yangilanish: [mobil checkpoint va keyingi bosqich](MOBILE_NEXT_ACCEPTANCE.md). Haqiqiy telefondagi **ko‘rinish qabul qilindi**; xarid/PWA install qabuli emas. Sun’iy19-oktabr demo muddati olib tashlandi. Panel/HTTPS demo/worker update-offline PASS; Windows OS va telefon PWA install OCHIQ. Runtime `5a87e4b`, https://haomarket.uz/; Click0/0. Quyidagi oldingi sanali natijalar tarixiy.

# Serverni ishlatish va kuzatish — 2026-10-10

Boshlang‘ich commit `f062efd`. Asosiy LAN63473 → origin56514, oldingi Waitress61418, domen/tunnel, dizayn va original ma’lumotlar almashtirilmadi. Yangi admin yoki rol yo‘q. Click0/0. Ushbu hisobot avvalgi HTTP transport/sessiya natijalarini bekor qilmaydi.

## Bajarildi va amalda tekshirildi

- **Windows boshqaruvi:** `tools/windows_task.ps1` mavjud Windows foydalanuvchisi uchun cheklangan huquqli, AtLogOn triggerli Task Scheduler topshirig‘ini tayyorlaydi. `IgnoreNew`, vaqt cheklovisiz ishlash, cheklangan restart sozlamalari. Faqat `HAO-Test-*` nomlar; mavjud task ustiga yozmaydi. Asosiy server tasklari o‘zgartirilmaydi.
- **Crash recovery:** `tools/supervise_service.py` faqat o‘z child serverini kuzatadi. Nonzero chiqishdan keyin 2/4/8/16s oralatib qayta urinadi; ketma-ket5 muvaffaqiyatsiz startdan so‘ng to‘xtaydi. Supervisor uchun Task Scheduler restart sozlamasi ham tayyorlangan, ammo native restartning o‘zi sinovda yetarli bo‘lmadi; isbotlangan tiklanish aynan child supervisor orqali.
- **Ikki nusxadan himoya:** Task Scheduler `IgnoreNew`, supervisor va runner uchun OS ushlab turadigan byte-lock, port bind cheklovi. Ikkinchi start birinchi instance stop markerini o‘chirmaydi. Jarayon qulaganda lock OS tomonidan bo‘shaydi.
- **Tartibli Stop:** oldin task disabled, so‘ng supervisor/server stop markerlari; yangi crash-restart bekor qilinadi. Oddiy Stop majburiy kill emas. Start qayta enable qiladi.
- **Holat:** `/healthz` biznes DB va private session DBni faqat o‘qib tekshiradi; `200 {"status":"ok"}` yoki `503 {"status":"unavailable"}`, `Cache-Control: no-store`. Ichki yo‘l, jadval, versiya, exception, credential chiqarilmaydi. HTTPS profilida Host/scheme tekshiruvi healthga ham qo‘llanadi. Bu o‘qish readinessi; diskka yozish yoki barcha biznes amallar kafolati emas.
- **Kuzatuv:** runner har30s health natijasini lokal logga yozadi. Response status/davomiylik, exception turi va SQLite kodi, start/drain/stop; supervisor child PID/exit/retry. URL/query, parol/token yoki mijoz ma’lumoti yo‘q. `service.log`2MiB ×5; `supervisor.log`256KiB ×4. Tashqi alert manzili ulanmagan.

### Windows dalili

`.audit/windows-ops-1791609955/result.json`: task orqali start, qayta Startda ayni PID, direct duplicate rad etilishi, test child PIDini majburan tugatish → **2.5s** da boshqa PID va health200, tartibli Stop, qo‘lda qayta Start — **PASS**. Vaqtinchalik task va server sinov oxirida olib tashlandi/to‘xtatildi. Reboot va haqiqiy Windows logon triggeri bajarilmadi; ularga PASS yo‘q.

Dastlab `.audit/windows-ops-1791609821` da faqat native Task Scheduler restarti85s ichida serverni tiklamadi. Bu muvaffaqiyatsiz sinov yashirilmaydi; supervisor qo‘shilgach ta’sirlangan lifecycle qayta sinaldi.

`tools/test_service_health.py`: **4/4 PASS** — GET/HEAD, missing/corrupt DB503 va fayl yaratmaslik, maxfiy yo‘l chiqmasligi, HTTPS guard, diagnostikada queue/transport kategoriyasi qolib xom xabar/argumentlar chiqmasligi. Dastlab unit fixture ochiq SQLite handle qoldirgani uchun Windows cleanup xatosi chiqdi; fixture connection yopilishi tuzatildi, tegishli testlar qayta o‘tdi.

`.audit/supervisor-budget-1791610226/result.json`: **2/2 PASS** — yaroqsiz test konfiguratsiyasida5 urinishdan so‘ng nonzero chiqish; restart kutish davridagi Stopdan so‘ng yangi child ochilmasligi. Bu sinov mavjud bo‘lmagan private baza yo‘lidan foydalandi; baza yaratilmagan. Supervisorning o‘zi majburan o‘ldirilishi va OS reboot hali sinalmagan.

`tools/verify_cash_preservation.py .audit/action-browser-20261008-143736`: asl va manba review bazalari o‘zgarmagan, mavjud hisoblar saqlangan,89 eski rasm o‘zgarmagan, integrityOK.

## 10 daqiqalik lokal sinov

**PASS:** `.audit/service-soak-1791610057/result.json`, `memory.json`, `commerce-verification.json`. Test8 parallel mijoz,4 worker, mavjud bitta xaridorning8 mustaqil sessiyasi va8 lokal source IP bilan ishladi. Rate-limit o‘chirilmadi. Katalog → mahsulot → savat GETlar, taxminan har65s har client uchun qo‘shish → delivery quote → cash buyurtma → ayni POST replay. Bu browser UI sinovi emas.

| Ko‘rsatkich | Yakuniy natija |
|---|---:|
| Davomiylik | 601.11s |
| So‘rovlar | 5167 |
| HTTP/transport yoki kutilmagan natija | 0 |
| p95 / p99 | 1859ms / 2187ms |
| Waitress Working Set boshlanish / yakun | 37.61 / 57.34MiB |
| Working Set cho‘qqisi | 62.32MiB |
| Logga chiqqan SQLITE_BUSY/LOCKED xatolari | 0 |
| Kutilgan / bazadagi yangi buyurtma | 72 / 72 |
| Qoldiq / rezerv / buyurtma miqdori | 1000 / 72 / 72 |
| Summa va to‘lov nomuvofiqligi / takroriy to‘lov | 0 / 0 |

72 buyurtmaning to‘lovi `cash_on_delivery`; avtomatik paid belgilanmagan. Yuborilmagan tovar qoldig‘i kamaymagan, aynan72 dona rezerv qilingan. IntegrityOK, mavjud hisoblar o‘zgarmagan. Har buyurtma summasi mahsulotlar summasi + yetkazish haqi bilan mos; replay ortiqcha buyurtma/to‘lov yaratmagan.

Oldingi30.91s/8-client test:418 so‘rov, p95 1437ms, p99 1938ms. Yangi testda mahsulot renderi va haqiqiy checkout yozuvlari bor; oldingisida statik/PWA so‘rovlari ham bor edi. Bir xil kompyuter/client soniga qaramay aralashma aynan bir xil emas, shuning uchun farqni sof server regressiyasi yoki hosting sig‘imi deb talqin qilmang. Loglarda umumiy Waitress WARNINGlar bor: eski redaksiya ularning kategoriyasini saqlamagani uchun hammasini aniq navbat ogohlantirishi deb tasdiqlamaymiz. Keyingi diagnostika uchun xavfsiz queue/transport kategoriyasi qo‘shildi va redaksiya testi o‘tdi; bu log-only o‘zgarish uchun10 daqiqalik yuklama qayta takrorlanmadi. HTTP/transport xatolari0.10 daqiqalik xotira natijasi uzoq muddatli memory leak yo‘qligini isbotlamaydi.

Yangi baza nusxasidagi #22 bir variantiga1000 dona sun’iy qoldiq va alohida0 tarifli sinov hududi qo‘yilgan; asli o‘zgarmagan. Asosiy assortimentga test mahsuloti yaratilmagan. Buyurtmalar faqat yangi nusxaga yoziladi. Xotira `run.json`dagi haqiqiy Waitress PIDidan5s oralig‘ida Windows Working Set sifatida olinadi; launcher xotirasi emas. `SQLITE_BUSY/LOCKED` logga chiqqan xatolar sanaladi; ichkarida muvaffaqiyatli kutib olingan har bir lockning vaqti o‘lchanmaydi.

Dastlabki qisqa urinishlar PASS emas: slugli URLni tuzatish, bitta IPning10/60s yozuv cheklovini buzmay8 mustaqil lokal IPga o‘tish, venv launcher o‘rniga haqiqiy server xotirasini o‘lchash uchun sinov qayta boshlandi. Biznes limitlari yumshatilmadi.

## Ishga tushirish / to‘xtatish

PowerShell ishchi papkasi: `C:\Users\AORUS\OneDrive\Desktop\Haomarket\.audit\final-work`. Quyidagi env faqat alohida tekshiruv nusxasidir. Sinov yakunida task o‘chirilgan; qayta foydalanish uchun avval Register:

```powershell
$task='HAO-Test-Operations-1791609955'
$cfg='.audit/windows-ops-1791609955/test.env'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/windows_task.ps1 -Action Register -TaskName $task -EnvFile $cfg
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/windows_task.ps1 -Action Start -TaskName $task -EnvFile $cfg
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/windows_task.ps1 -Action Status -TaskName $task -EnvFile $cfg
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/windows_task.ps1 -Action Stop -TaskName $task -EnvFile $cfg
# Faqat to‘xtagach, avtomatik ishga tushishni butunlay olib tashlash:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/windows_task.ps1 -Action Remove -TaskName $task -EnvFile $cfg
```

Task action argumentida faqat env fayli yo‘li va profil bor; secret qiymati yo‘q. Skript Windows execution policy doimiy sozlamasini o‘zgartirmaydi. Mahalliy env/state fayllariga OS ruxsatlari egasi tomonidan cheklanishi kerak. Hozirgi AtLogOn/Interactive usul foydalanuvchi Windowsga kirgandan keyingi sinov uchun; foydalanuvchisiz boot xizmati sifatida tasdiqlanmagan. Production uchun mavjud xizmat identifikatori, logon-as-batch huquqi/private disk ACL, quvvat/sleep siyosati va reboot qabuli alohida belgilanadi.

### Ortga qaytish

Faqat yangi test taskni Stop → Remove qiling. DB/state/env va media zaxirasini private joyda saqlang; asl fayllarga yozmang. `f062efd`ga alohida checkout: `git worktree add --detach .audit/rollback-operations f062efd`. Oldingi Waitress runnerni ayni mutlaq test env yo‘li bilan ishga tushirish mumkin; bu bosqichda biznes DB sxemasi o‘zgarmagan. Joriy ishchi fayllarni reset qilmang, state’ni eski backupga qaytarib bekor qilingan sessiyalarni jonlantirmang. Ignored media kerak bo‘lsa alohida checkoutga backupdan nusxalang. Rollback amalda bajarilmadi; [oldingi runbook](HTTP_SERVER_RUNBOOK.md) umumiy backup tartibini beradi.

## Haqiqiy HTTPS/proxy qabuli — hali bajarilmagan tartib

1. Alohida staging origin, sertifikat zanjiri/private key, aniq proxy IP, private DB/state/env, shu endpoint egasi va private ACL tayyor bo‘lsin. Hozirgi domen/tunnel/LANga qo‘llamang. `config/https-staging.env.example` va `config/nginx-https.conf.example` boshlang‘ich namuna.
2. `HAO_BASE_URL` haqiqiy HTTPS origin, `HAO_COOKIE_SECURE=1`, barqaror secret, aniq `HAO_TRUSTED_PROXY`; Click0/0 va seed0. `run_service.py --env <private-env> --profile https-staging --check` o‘tsin. `nginx -t` va sertifikat hostname/expiry/full-chain tekshirilsin; keyin faqat staging proxy ishga tushirilsin.
3. Tashqi tarmoqdan `curl.exe --fail --show-error https://<staging-host>/healthz`:200 va faqat statusJSON; TLS verifikatsiyani `-k` bilan chetlab o‘tmang. Noto‘g‘ri Host/scheme va ishonchsiz manbadan X-Forwarded-* originni HTTPS deb ishontirmasin. Origin porti tashqi tarmoqdan ochilmasin.
4. Proxydagi XFF client yuborgan zanjirni almashtirsin. Ikki tashqi test IPda limit alohida hisoblanishini lokal private log/hashed counter dalili bilan tekshiring; IP/tokenni ommaviy hisobotga yozmang. Hozirgi namunada bitta proxy; Cloudflare/tunnel zanjiri bo‘lsa uni aynan o‘sha topologiyaga mos tekshirmasdan tasdiqlamang.
5. Brauzer HTTPS loginida cookie Secure/HttpOnly/SameSite va to‘g‘ri origin, CSRF begona origin/tokenni rad etishi; rasm upload/GET, savat/checkout, bitta test buyurtma/replay, restartda sessiya tekshirilsin. Shaxsiy sahifalar proxy/SW keshida saqlanmasin. Redaksiyalangan vaqt/status/Ray ID bo‘lsa saqlang; cookie/HAR sirlarini tarqatmang.
6. Click o‘chiq holda maxfiy kalitsiz Prepare/Complete POST originning o‘chiq javobini tashqi HTTPSdan qaytarsin;404 to‘lov integratsiyasi PASS emas. Haqiqiy provider/to‘lov sinovi bu qabulga kirmaydi.
7. Staging stop/restart, proxy vaqt tugashi va backup tiklashni sinab, alohida PASS/FAIL dalil yarating. Ommaviy trafikni ko‘chirish ushbu ishga kirmaydi.

## Ochiq talablar

Sinov oxirida soak serveri to‘xtatildi, test Task Scheduler topshiriqlari olib tashlandi. Asosiy LAN http://192.168.19.100:63473/ (PID3004, origin56514/PID26116) hamda oldingi http://127.0.0.1:61418/ (PID7488) o‘zgarmagan. Yangi `/healthz` o‘sha eski jarayonlarga restart qilmasdan qo‘shildi deb hisoblanmasin; u yangi runnerda ishlaydi.

O‘zgargan fayllar: `tools/run_service.py`, `wsgi_app.py`, `service_health.py`, `tools/supervise_service.py`, `tools/windows_task.ps1`, uch operatsion test va `tools/test_service_health.py`; ushbu hisobot, FINAL_STATUS, IMPLEMENTATION_PLAN, HTTP_SERVER_ACCEPTANCE, HTTP_SERVER_RUNBOOK, DEPLOYMENT_READINESS. Biznes handler, shablon/CSS, rasmlar va Click kodi o‘zgarmadi.

Reboot/logon, foydalanuvchisiz Windows xizmati, sleep/power-loss, private disk ACL/backup, tashqi monitor/alert qabul qiluvchisi; real HTTPS/proxy/tunnel va hosting sig‘imi. Bu lokal soak DoS yoki uzoq muddatli production sertifikati emas. #23 uchun mos haqiqiy surat/kelib chiqish; #225 uchun suratlar, model/tavsif/variant va kirim ma’lumotlari ochiq. Jismoniy telefon/PWA va biznes shartlarining avvalgi ochiq bandlari saqlanadi. Click tanaffusda.

Rasmiy asos: [Task Scheduler sozlamalari](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtasksettingsset), [triggerlar](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtasktrigger), [principal](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtaskprincipal). Tayyorlangan trigger Windows restartida amalda sinalgani degani emas.
