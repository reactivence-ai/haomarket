# HTTP server qabuli — 2026-10-10

**Keyingi qabul:** [Windows lifecycle, health va10 daqiqalik lokal yuklama hisobotiga qarang](SERVER_OPERATIONS_REPORT.md). Quyidagi30s natija oldingi taqqoslash dalili sifatida saqlangan.

Boshlang‘ich commit: `60a6373`. **Bajarildi:** mavjud Handler amallari uchun WSGI adapter va Waitress 3.0.2 transporti. Bu faqat buyruq nomini almashtirish emas: HTTP parsing, ulanishlar, parallel worker va request buffering Waitressda; biznes marshrutlari, forma/CSRF/rol tekshiruvlari mavjud kodda. `BaseHTTPRequestHandler` socket parsing/handle/setup chaqirilmaydi. GET/HEAD/POST, multipart upload, javob sarlavhalari va fayl oqimi adapter orqali o‘tadi.

## Amalda tekshirildi

| Band | Natija va dalil |
|---|---|
| Sessiya va cheklov | PASS: 9 guruh, haqiqiy jarayon restarti, login/savat/profil/checkout, logout va expiry, parol/blok/rol revocation, restartdan saqlangan limit, real 61 soniyalik muddat, 14 parallel urinishdan 10 ruxsat/4 cheklov. `.audit/durable-1791608332/result.json`. Bu HTTP sinovi; browser dalili alohida. |
| Waitressdagi funksiyalar | PASS: `tools/test_waitress_app.py`, 6 test; statik/PWA/security headers, CSRF, endpoint vakolatlari, haqiqiy image upload va rad etish, katalog/rasm renderi, handoff/status/replay/to‘lov ajratilishi, parallel checkoutda bitta buyurtma va bitta rezerv, SQLite yozuv qulfi. Yakuniy nusxa `.audit/actions-fbc07708d72c`. |
| Brauzer | PASS: Edge haqiqiy login va savat formasi → managed restart → ayni sessiyada profil/checkout va saqlangan savat. `.audit/durable-1791608332/browser-1791608748571/result.json`; 1280/390px ekranlar shu papkada. Brauzerda ushbu bosqichda yangi buyurtma yuborilmadi; buyurtma regressiyasi yuqoridagi HTTP testida. Jismoniy telefon emas. |
| To‘xtash | PASS: DB yozuv qulfi paytida profil POST; stop so‘rovi; qulf bo‘shagach 303 va tartibli chiqish; restartda sessiya saqlandi. `.audit/http-capacity-1791608658/result.json`. |
| Proxy | PASS (lokal socket): ruxsatsiz IPning soxta HTTPS headeri, noto‘g‘ri Host/scheme rad etildi; belgilangan IPdan HTTPS headeri Secure cookie berdi; uzatilgan client IP rate-limit hisobida ishlatildi. Haqiqiy TLS emas. |

### Lokal yuklama

8 parallel client, mavjud bitta xaridorning 8 mustaqil sessiyasi, 4 Waitress worker. Profil/savat/katalog/statik/PWA GET aralashmasi; yozuv to‘qnashuvi va takroriy checkout alohida testlarda. Uzoq hosting sinovi emas.

| Ko‘rsatkich | Dastlabki | FIFO navbatidan keyin |
|---|---:|---:|
| Davomiylik | 30.64 s | 30.91 s |
| So‘rovlar | 416 | 418 |
| So‘rov/s | 13.58 | 13.52 |
| p50 | 359 ms | 468 ms |
| p95 | 1281 ms | 1437 ms |
| p99 | 7359 ms | 1938 ms |
| Eng sekin | 14907 ms | 2375 ms |
| HTTP/transport xatolari | 0/0 | 0/0 |

Dalillar: `.audit/http-capacity-1791608564/result.json` va `.audit/http-capacity-1791608658/result.json`. SQLite qayta qulf olishida ayrim workerlar navbatdagilarni ortda qoldirardi. `runtime_state.py` ichidagi FIFO navbati shu jarayondagi chekka kutishlarni kamaytirdi; p50/p95 yaxshilandi deb aytilmaydi. Dinamik sessiya yozuvlari hanuz ketma-ket; natija haqiqiy hosting sig‘imi yoki ko‘p server kafolati emas. Cross-process atomiklik SQLite tranzaksiyasida saqlanadi.

Integratsiya davomida proxy bo‘lmaganda Waitress parametrini uzatish va adapterdagi `request_version` kamchiligi topilib tuzatildi. Dastlabki muvaffaqiyatsiz ishga tushishlar PASS emas. WAL o‘qishni bloklamasligi aniqlangach, to‘xtash sinovi haqiqiy yozuvli so‘rovga moslandi.

## Saqlangan chegaralar

Asosiy LAN `http://192.168.19.100:63473/` → origin56514 o‘zgartirilmadi; mavjud sessiyalar uzilmadi. Yangi tekshiruv serveri: `http://127.0.0.1:61418/`, alohida `.audit/durable-1791608332` baza/state. Yangi admin/rol yaratilmagan. Asl baza, avvalgi review bazasi va 89 eski rasm preservation tekshiruvida o‘zgarmagan; mavjud hisoblar tiklangan. Dizayn va buyurtma biznes qoidalari o‘zgartirilmagan. Click ikkala bayrog‘i 0.

## Ochiq qoldi / TEKSHIRILMAGAN

- Haqiqiy HTTPS sertifikati, reverse proxy konfiguratsiyasining o‘sha serverdagi tekshiruvi (`nginx -t`), tashqi client IP, domen/tunnel va ommaviy trafik. Namuna konfiguratsiya ishga tushirilmadi.
- OS service/autostart, private disk ACL, monitoring/alert, production backup va power-loss qabuli, uzun yuklama/DoS hamda hosting sig‘imi.
- Jismoniy telefon/PWA o‘rnatish, biznes shartlari, #23/#225 haqiqiy materiallari. Click provider sinovi tanaffusda.

## O‘zgargan fayllar va manbalar

`wsgi_app.py`, `runtime_state.py`, `tools/run_service.py`, `tools/restart_durable_review.py`, ikki yangi HTTP test, `requirements.txt`, `.env.example`, `config/` namunalari va holat/ishga tushirish hujjatlari. [Runbook](HTTP_SERVER_RUNBOOK.md).

Rasmiy asos: [Waitress parametrlar](https://docs.pylonsproject.org/projects/waitress/en/latest/arguments.html), [reverse proxy](https://docs.pylonsproject.org/projects/waitress/en/stable/reverse-proxy.html), [Nginx proxy headers](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header), [Nginx HTTPS](https://nginx.org/en/docs/http/configuring_https_servers.html). Waitress TLSni o‘zi tugatmaydi; tashqi HTTPS proxy ortida ishlaydi.
