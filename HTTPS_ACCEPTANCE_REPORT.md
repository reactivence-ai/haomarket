# Haqiqiy HTTPS qabuli — 2026-10-10

**16:45 yangilanishi:** foydalanuvchi ulashga ruxsat bergach mavjud tunnel va yangi alohida Waitress sinov nusxasi ishga tushirildi; apex/www200,1033 bartaraf etildi. [Joriy tiklash dalillari](TUNNEL_RESTORE_REPORT.md). Quyidagi uzilish yozuvlari oldingi holat sifatida saqlanadi.

**Qayta tekshiruv: 2026-10-10 07:38:10–07:38:13 UTC / 12:38:10–12:38:13 Asia/Tashkent.** Holat o‘zgarmagan: TLS1.3/hostname/sertifikat PASS; yuqoridagi HTTP va HTTPS manzillari530/1033, redirect Location yo‘q. HTTPS bosh sahifa Ray ID `a483f6d34cd00b68-AMS`. Hisobdagi mos tunnel faol ulanishlari0; lokal ingress59305 va bu port yopiq. Asosiy PIDlar3004/26116/7488 o‘zgarmagan; yagona cloudflared boshqa origin uchun. Domen orqali ilova versiyasi/bazasi tasdiqlanmadi, login/savat/checkout va mixed content tekshirilmadi. Dalil: `.audit/https-acceptance-20261010/recheck.json`. Faqat o‘qish; lokal yuklama yoki yozuvli test takrorlanmadi. Quyidagi konfiguratsiya farqi va birinchi amal o‘z kuchida.

Boshlang‘ich kod: `4f346d2`, ishchi Git holati tekshiruv boshida toza. Lokal yuklama qaytarilmadi. Konfiguratsiya, process, DNS, tunnel, asl baza va rasmlar o‘zgartirilmadi; tashqi login/POST/buyurtma bajarilmadi. Click tanaffusda.

## Amaldagi zanjir: ilovaga ulanish uzilgan

`haomarket.uz` DNS A: `104.21.89.126`, `172.67.189.68` — Cloudflare edge. Bevosita HTTP va HTTPS so‘rovlari **530 / error code1033** berdi. Cloudflare hisobidagi lokal konfiguratsiyaga mos tunnel topildi; uning **faol ulanishlari0**. [Cloudflare rasmiy1033 izohi](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1033/): edge trafikni yetkazish uchun sog‘lom tunnel connectorini topa olmayapti.

`C:\Users\AORUS\.cloudflared\config.yml` dagi lokal reja:

```text
haomarket.uz     -> http://127.0.0.1:59305
www.haomarket.uz -> http://127.0.0.1:59305
qolgan hostname -> 404
```

59305da listener yo‘q, TCP ulanishi rad etildi. HAO uchun ishlayotgan cloudflared process/xizmat topilmadi. Yagona ishlayotgan cloudflared PID2212 boshqa loyiha originiga tegishli; unga tegilmadi. Lokal YAMLdagi bog‘lanish ma’lum, lekin Cloudflare kabinetidagi hostname→tunnel yozuvi alohida ochib tekshirilmadi; proxied DNS javobi ichki tunnel nishonini ko‘rsatmaydi.

**Domenning amaldagi ilova PIDi, baza va kod versiyasi: TASDIQLANMADI.** Hozir ko‘ringan javob HAO ilovasidan emas, Cloudflare xatosidir. Uni LAN yoki61418 bazasiga ulangan deb yozish mumkin emas.

### Lokal jarayonlar bilan farq

- LAN63473/PID3004 → origin56514/PID26116 saqlangan; bu domen zanjiri ekaniga dalil yo‘q.
- Oldingi Waitress61418/PID7488, `durable-1791608332` ichidagi alohida sinov bazasi uchun launcher/config dalili bor. LAN profili, BASE_URL `http://127.0.0.1:61418`, Secure0, trusted proxy belgilanmagan, Click0/0.
- 61418 `/healthz` javobi404. Jarayon boshlanishi **2026-10-10 05:05:50 UTC** (10:05:50 Asia/Tashkent), `4f346d2` commit esa05:40:28 UTC. Yangi health kodi bu jarayonda ishlamayapti. Diskdagi HEADning yangiligi xotiradagi jarayon ham yangilanganini isbotlamaydi; uning aniq in-memory commit hashini chiqaradigan mexanizm yo‘q. Eski jarayon restart qilinmadi.

## Tashqi tekshiruvlar

Vaqt: **2026-10-10 07:33:28–07:33:57 UTC**, **12:33:28–12:33:57 Asia/Tashkent**. Dalillar: `.audit/https-acceptance-20261010/external.json`, `direct.json`, `tunnel-state.json`. Cookie, to‘liq sahifa, token yoki baza yozuvlari dalillarga saqlanmadi.

| Band / URL | Holat | Amaldagi dalil |
|---|---|---|
| TLS: https://haomarket.uz/ | PASS — faqat edge TLS | Python standart CA/hostname tekshiruvi, TLS1.3; tekshiruv chetlab o‘tilmadi. Let's Encrypt YE1, SAN haomarket.uz va *.haomarket.uz; muddati2026-10-05 18:11:37→2027-01-03 18:11:36 UTC. |
| Domen sahifasi: https://haomarket.uz/ | FAIL | 530, error1033; Ray `a483f094d9cac875-AMS`,07:33:56 UTC. |
| HTTP→HTTPS: http://haomarket.uz/ | FAIL — kuzatilgan natija | 530/error1033, Location yo‘q; HTTPS redirect kuzatilmadi. Bu edge sozlamasi qaysi qiymatda ekanini alohida tasdiqlamaydi. |
| https://haomarket.uz/katalog | FAIL | 530/error1033,07:33:56 UTC. |
| https://haomarket.uz/assets/photo-pending.svg | FAIL | 530/error1033,07:33:57 UTC; mahsulot rasmlari alohida ochilmadi. |
| https://haomarket.uz/assets/original/app.css | FAIL | 530/error1033,07:33:57 UTC. |
| https://haomarket.uz/sw.js | FAIL | 530/error1033,07:33:57 UTC. |
| Ilova redirectlari va mixed content | TEKSHIRILMADI | Ilova HTMLi kelmadi; uning yuklaydigan resurslarini brauzerda tekshirish mumkin bo‘lmadi. |
| HTTPS cookie, login→savat→checkout | TEKSHIRILMADI | Tekshirilgan kod + alohida baza bilan domen bog‘lanishi tasdiqlanmadi. Hech qanday credential yuborilmadi. |

Birlamchi urllib/OS-proxy yo‘li403 qaytardi (masalan Ray `a483eff2a917b7b8-ARN`). Bevosita socket bilan takrorlash530/1033 berdi; mustaqil tashqi web fetch ham530 qaytardi.403ni ilova ruxsat xatosi yoki aniq WAF qoidasi deb taxmin qilmadik. Rasmiy1033 ma’nosi,0 tunnel ulanishi va yopiq59305 birgalikda amaldagi ulanish uzilganini ko‘rsatadi. TLS PASS ilova/checkout PASS degani emas.

## Qo‘llanmagan konfiguratsiya farqi

Eng kam routing o‘zgarishi:59305ni yangi, alohida HTTPS-staging Waitress instance uchun saqlash mumkin; shu holda lokal ingress service qiymati o‘zgarmaydi. Hozir quyidagi instance yoki fayllar yaratilmagan, ishga tushirilmagan:

```dotenv
HAO_PORT=59305
HAO_BASE_URL=https://haomarket.uz
HAO_COOKIE_SECURE=1
HAO_TRUSTED_PROXY=127.0.0.1
HAO_HTTP_THREADS=4
HAO_DB_PATH=C:/Users/AORUS/OneDrive/Desktop/Haomarket/.audit/final-work/.audit/https-review/haomarket.db
HAO_STATE_PATH=C:/Users/AORUS/OneDrive/Desktop/Haomarket/.audit/final-work/.audit/https-review/runtime.sqlite
HAO_RUN_DIR=C:/Users/AORUS/OneDrive/Desktop/Haomarket/.audit/final-work/.audit/https-review/run
HAO_APP_SECRET=
HAO_SEED_DEMO=0
HAO_CLICK_ENABLED=0
HAO_CLICK_HOSTED_ENABLED=0
HAO_MAIL_MODE=disabled
```

Bu bo‘sh secret bilan runnable konfiguratsiya emas. Keyingi alohida ishda bazaning yangi nusxasi, private doimiy secret/state va aynan tekshirilgan kod kerak. `tools/run_service.py --profile https-staging` qo‘llanadi; mavjud61418ga shunchaki tunnel ulash yetarli emas. Secret chat/Gitga kiritilmaydi. OneDrive bu lokal qabul uchun yo‘l; production private disk masalasi ochiq.

Origin to‘g‘riligini lokal tekshirgach, faqat HAO uchun mavjud tunnel connectorini ulash rejalashtiriladi. DNS, boshqa tunnel va LAN o‘zgarmaydi. Cloudflare→cloudflared→Waitressning haqiqiy XFF/proto xatti-harakati tashqi qabulda tekshiriladi; localhostga ishonchni internetdan xom headerga ishonch deb kengaytirmang. `www` uchun apexga redirect alohida edge qoidasida tekshirilishi kerak: hozirgi app Host tekshiruvi faqat BASE_URL hostini qabul qiladi. HTTPSga redirectni ham origin uzilishi yo‘qolgach qayta sinash kerak. Bu farqlar hozir qo‘llanmadi.

## Foydalanuvchi uchun faqat birinchi amal

**Cloudflare kabinetida `haomarket.uz` ga bog‘langan Tunnel / Public Hostname yozuvini ochib, undagi tunnel va Service manzili `http://127.0.0.1:59305` ekanini tekshiring; hozir hech narsani almashtirmang.** Bu dashboarddagi route lokal YAML bilan bir xil ekanini tasdiqlash uchun kerak. Secret/token yoki credentialli screenshot yubormang.

Keyingi qabul to‘sig‘i: faol HAO connector yo‘q va uning eski origin portida server yo‘q. To‘g‘ri HTTPS-staging instance ham hali ulanmagan. Windows reboot/logon, foydalanuvchisiz boot va monitoring xabarlari alohida ochiq; #23/#225 materiallari va avvalgi ochiq biznes/PWA bandlari saqlanadi. Lokal yuklama qaytarilmadi, Windows qayta yuklanmadi, Click yoqilmadi.
