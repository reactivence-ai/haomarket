# Mavjud HAO tunnelini tiklash — 2026-10-10

**Tiklandi, ishlayotgan holatda qoldirildi.** Mavjud locally managed `haomarket` tunneli va credential ishlatildi. Yangi tunnel, token, DNS yozuvi yoki admin yaratilmagan. Ilova kodi/dizayn o‘zgarmadi; faqat quyida ko‘rsatilgan lokal ingress tuzatildi.

## Ishlayotgan zanjir

`https://haomarket.uz/` va `https://www.haomarket.uz/` → mavjud Cloudflare tunnel → `127.0.0.1:59305` → Waitress3.0.2, PID8756.

- Tunnel ID: `bed2a262-3ec0-4545-b86f-269be43cb40e`; yangi cloudflared PID14832. Credential JSON tuzilishi va TunnelID mosligi qiymatlarni chiqarmasdan tekshirildi.
- Dastur: `C:/Program Files (x86)/cloudflared/cloudflared.exe`; konfiguratsiya: `C:/Users/AORUS/.cloudflared/config.yml`. Mavjud credential shu katalogdagi tunnel-ID.json fayli; mazmuni log/chat/Gitga yozilmadi.
- Server ishga tushirilgan commit: `1e03534dff5f0c3361f2fb5cf4e95c2660249efe`, unda `4f346d2` tekshirilgan operatsion kod bor. `launch.json` server.py/wsgi_app.py/runner SHA256, PID/profil va aniq baza yo‘lini qayd etadi. Keyingi hujjat commitlari ilova kodini almashtirmaydi.
- **Baza:** `C:/Users/AORUS/OneDrive/Desktop/Haomarket/.audit/final-work/.audit/https-review/haomarket.db`. Bu `.audit/action-browser-20261010-090539/haomarket.db` tekshirilgan sinov bazasidan SQLite backup orqali yaratilgan yangi nusxa. Asl mijozlar bazasi ishlatilmagan, manba bazaga yozilmagan.
- Private env: `.audit/https-review/test.env`; state: shu papkadagi `runtime.sqlite`; run/log: `run/`. HTTPS-staging, Secure1, BASE_URL=https://haomarket.uz, trusted proxy127.0.0.1, seed0, maildisabled, Click0/0. Yangi ilova signing key faqat ignored private envda saqlanadi; tunnel credentiali o‘zgarmagan.

## Tekshiruvlar va dalillar

Tunnel ulanishidan oldin lokal trusted-proxy sarlavhalari bilan `/healthz`, `/`, `/katalog`, CSS va sahifadan olingan3 rasm yo‘li200 qaytardi. Oddiy HTTP probe HTTPS-staging uchun to‘g‘ri so‘rov emas; HTTPS/proxy guard o‘chirilmagan.

Tashqi yakuniy tekshiruv boshlangan vaqt: **2026-10-10 11:45:37 UTC / 16:45:37 Asia/Tashkent**. Standart CA/hostname tekshiruvi bilan HTTPS; TLS verifikatsiya chetlab o‘tilmagan.

| Manzil / band | Natija |
|---|---|
| https://haomarket.uz/healthz | PASS200, lokal javob hashiga mos |
| https://haomarket.uz/ | PASS200,1033 yo‘q |
| https://haomarket.uz/katalog | PASS200 |
| https://www.haomarket.uz/ | PASS200,1033 yo‘q |
| https://www.haomarket.uz/katalog va /healthz | PASS200 |
| /assets/original/app.css | PASS200, lokal/tashqi SHA256 bir xil |
| Sahifadagi3 mavjud rasm (2WebP,1PNG) | PASS200, har biri lokal/tashqi SHA256 bir xil; rasm tasdiq holati o‘zgarmadi |
| Cookie flaglari | Secure, HttpOnly, SameSite=Lax mavjud; qiymatlar saqlanmadi |
| Tunnel ulanishlari | Yakuniy11:47:27 UTC snapshotda4 faol connection; kod hashlar o‘zgarmagan (`final-state.json`). Restartdan darhol keyingi8 connection yozuvi o‘tkinchi snapshot sifatida saqlangan,8 replica degani emas. |
| Asl ma’lumotlar | Preservation tekshiruvi: asl/manba baza va89 eski rasm o‘zgarmagan, hisoblar saqlangan, integrityOK |

Dalillar: `.audit/https-review/local-check.json`, `external-check.json` (dastlabki www400 ham saqlangan), `external-final.json`, `launch.json`, `tunnel-process.json`. Server yangi PID va private env bilan aynan shu ishchi papkadan boshlandi; cloudflared mavjud origin59305ga qaraydi; yangi health hamda CSS/rasm hashlari tashqarida mos. Bu kuzatuvlar eski LANga emas, yangi nusxaga xizmat qilinayotganini ko‘rsatadi. HTML hashlar sessiya tokenlari sabab aynan bir xil bo‘lishi talab qilinmagan.

## Topilgan va tuzatilgan konfiguratsiya farqi

Asosiy domen darhol200 bo‘ldi, `www` esa BASE_URL hostiga mos kelmagani uchun400 qaytardi. Serverdagi Host himoyasi yumshatilmadi. Konfiguratsiya avval `.audit/https-review/cloudflared-config.before.yml` ga zaxiralandi, keyin faqat www ingressiga qo‘shildi:

```yaml
  - hostname: www.haomarket.uz
    service: http://127.0.0.1:59305
    originRequest:
      httpHostHeader: haomarket.uz
```

Ingress validate o‘tdi. Faqat shu ishda boshlangan HAO cloudflared qayta ishga tushirildi. `www` endi shu ilovani ko‘rsatadi; bu apexga301 redirect emas. [Rasmiy httpHostHeader parametri](https://developers.cloudflare.com/tunnel/configuration/). DNS, tunnel ID, credential va boshqa loyiha tunneli o‘zgarmadi.

## To‘xtatish va qayta ishga tushirish

PowerShell ishchi papkasi: `C:\Users\AORUS\OneDrive\Desktop\Haomarket\.audit\final-work`. Hozir quyidagi to‘xtatish buyruqlari **bajarilmagan**.

```powershell
# Faqat shu HAO tunnel jarayoni ekanini tekshirib to‘xtatish:
$haoTunnel = Get-CimInstance Win32_Process -Filter 'ProcessId = 14832'
if ($haoTunnel.Name -eq 'cloudflared.exe' -and $haoTunnel.CommandLine -like '*bed2a262-3ec0-4545-b86f-269be43cb40e*') {
    Stop-Process -Id $haoTunnel.ProcessId
}
# Waitressni tartibli to‘xtatish:
New-Item -ItemType File -Force .audit/https-review/run/stop.request
```

`run/run.json` yo‘qolishini kuting. `Stop-Process -Name python/cloudflared` ishlatmang: boshqa loyihalar va LANni to‘xtatadi. Bu instance supervisor/task bilan emas, mavjud managed runner bilan ishga tushirilgan; avtomatik boot claim qilinmaydi.

Faqat to‘xtagach qayta start uchun ikki alohida terminal:

```powershell
.\.venv\Scripts\python.exe -B tools/run_service.py --env .audit/https-review/test.env --profile https-staging
& 'C:\Program Files (x86)\cloudflared\cloudflared.exe' tunnel --config 'C:\Users\AORUS\.cloudflared\config.yml' run bed2a262-3ec0-4545-b86f-269be43cb40e
```

PIDlar restartdan keyin yangilanadi; eski PIDga ko‘r-ko‘rona stop yubormang. Private env/state saqlansin. WWW o‘zgarishini qaytarish kerak bo‘lsa, faqat shu tunnel to‘xtagach yuqoridagi backupni asl config joyiga qaytaring; keyin ingress validate va faqat HAO tunnel start. Hozir rollback bajarilmadi.

## Ochiq / tekshirilmagan

- `http://haomarket.uz/`400, Location yo‘q: HTTP→HTTPS redirect hali yo‘q. HTTPS manzillari ishlaydi; edge redirect qoidasi o‘zgartirilmadi.
- Bosh sahifa HTMLidagi `src/action=http://` soni0; bu brauzerdagi barcha CSS/JS/dinamik resurslar mixed-content qabuli emas.
- Ushbu tiklashda login→savat→checkout/buyurtma, brauzer galereya/PWA va haqiqiy telefon sinalmadi; faqat GET va cookie flaglari tekshirildi. Soxta buyurtma yuborilmadi. To‘liq sessiya va proxy client-IP qabuli keyingi alohida bosqich.
- Windows reboot/logon, foydalanuvchisiz boot, monitoring xabarlari ochiq. Click provider sinovi tanaffusda, ikkala flag0. #23/#225 materiallari va biznes shartlari saqlangan ochiq bandlar.
- LAN63473/PID3004 va origin56514/PID26116 o‘zgarmadi; dizayn, mahsulotlar, hisoblar va rasmlar o‘zgarmadi. Lokal10 daqiqalik yuklama qaytarilmadi.
