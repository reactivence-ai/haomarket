# Tashqi HTTPS xarid qabuli — 2026-10-10

## Amaldagi ulanish

`https://haomarket.uz` → mavjud haomarket Cloudflare tunneli → loopback `59305` → Waitress PID **5464**. Tunnel PID14832, yakuniy tekshiruvda4 connection; tashqi `/healthz`200. Server va tunnel ishlayotgan holatda qoldirildi.

Kod bazasi `bbbbc7e` (oldingi `1e03534`/`4f346d2` tekshirilgan runtime), ushbu qabuldagi WSGI redirect va profil chiqish tugmasi tuzatishlari bilan. Ishchi papka `.audit/final-work`. Baza **shu ishchi papkadagi `.audit/https-review/haomarket.db`**: oldingi tekshirilgan `action-browser-20261010-090539` sinov bazasining alohida backup nusxasi. Asl mijozlar bazasi emas. Private envdagi DB yo‘li bilan mosligi qayta tekshirildi; Click0/0, Secure1, proxy127.0.0.1. `purchase-final-state.json` joriy PID, kod SHA256 va konfiguratsiya booleans dalilini saqlaydi. Oldingi `launch.json` PID8756 — tarixiy ishga tushirish dalili, joriy PID emas.

## Tuzatilgan xatolar

1. HTTP so‘rovlar HTTPS guardda400 bilan rad etilardi. Endi faqat Waitress tasdiqlagan proxydan HTTP GET/HEAD, mos Host bilan kelganda kanonik HTTPS manziliga308 yuboriladi. Yo‘l va query saqlanadi. Noto‘g‘ri Host, bevosita HTTP va xavfsiz bo‘lmagan metodlar guarddan o‘tmaydi. Ishonchsiz proxy sarlavhasi tozalanishi ham test qilindi. Mavjud [Waitress trusted proxy mexanizmi](https://docs.pylonsproject.org/projects/waitress/en/stable/reverse-proxy.html) ishlatildi, TLS/proxy himoyasi o‘chirilmadi.
2. Xaridor profilida “Chiqish” yo‘q edi: `prepare_page` eski headerni kesib tashlagan, tugma ham o‘sha headerda qolgan. Profilning xavfsizlik bo‘limiga mavjud POST `/chiqish` va CSRF bilan tugma qaytarildi. Menyu, banner, kartalar o‘zgarmadi.

## Dalilli natijalar

| Band | Holat va dalil |
|---|---|
| HTTP apex/www → HTTPS | PASS, 11:55:29 UTC tekshiruvi: har ikkala domen `/` hamda `/katalog?q=oq%20kiyim&page=1` → bitta308 → HTTPS200. WWW apexga kanonik yo‘naltiriladi. Yo‘l/query saqlangan, aylanish yo‘q. `redirect-user-agent.json`. |
| Brauzer HTTPS login → variant → savat → miqdor → manzil → buyurtma | PASS, haqiqiy headless Edge/CDP formalari/tugmalari. 1280px va390px; yakun11:57:17 UTC /16:57:17 Toshkent. SQL/API orqali buyurtma yaratilmadi. |
| Narx/miqdor/manzil/raqam | PASS, #22 variant43 (S/Oq),2 dona ×1000 so‘m + mavjud sun’iy yetkazish17000 =19000 so‘m. Forma kotirovkasi, buyurtma sahifasi va read-only DB tekshiruvi mos. Manzil hudud prefiksi + aniq sinov ko‘chasi sifatida saqlangan. |
| Desktop buyurtma | PASS: ID43, `HAO-633419FAB0`, `/buyurtma/HAO-633419FAB0`. |
| Mobil emulyatsiya buyurtma | PASS: ID44, `HAO-633432FE52`, `/buyurtma/HAO-633432FE52`. |
| Reload/session/profile | PASS: savat reloadida2 dona saqlandi; buyurtma reloadida yozuv soni o‘zgarmadi; profil buyurtma havolasi tegishli tafsilotni ochdi. |
| Cookie/logout | PASS: Secure+HttpOnly+SameSite=Lax brauzerda tekshirildi, qiymatlar chiqarilmadi. Haqiqiy Chiqish tugmasidan so‘ng `/profil` → `/kirish`, ikkala kenglikda. Bu restart yoki o‘g‘irlangan cookie replay sinovi emas. |
| To‘lov | PASS: barcha yangi test buyurtmalari `new`, to‘lov `cash_on_delivery`; to‘langan deb belgilanmagan, Click0/0. |
| Ko‘rinish/xatolar | PASS:1280/390 da gorizontal overflow yo‘q, mahsulot/savat/checkout/order skrinlari olindi va ko‘rib chiqildi. Tugmalar orqali oqim bajarildi. Browser JS exception va HTTP5xx ro‘yxati bo‘sh. |
| Avtomatik regressiya | PASS: `.venv/Scripts/python.exe -B tools/test_service_health.py` —6 test, shu jumladan redirect va trusted/untrusted proxy. 10 daqiqalik yuklama takrorlanmadi. |
| Asl ma’lumotlar | PASS: preservation tekshiruvida asl/manba baza va89 eski rasm o‘zgarmagan, mavjud hisoblar saqlangan, integrityOK. |
| Haqiqiy telefon | TEKSHIRILMADI.390px — brauzer emulyatsiyasi. |

Brauzer dalillari: `.audit/https-review/browser-1791633410383/result.json`, `browser-errors.json`, `product-{1280,390}.png`, `cart-{1280,390}.png`, `checkout-{1280,390}.png`, `order-{1280,390}.png`. Maxfiy cookie/token/credential hisobot yoki Gitga qo‘shilmadi. Skrinlarda faqat sun’iy yetkazish ma’lumoti ishlatilgan.

Qayta urinishlar yashirilmadi: dastlabki harness noto‘g‘ri branchga tushib, mavjud bo‘lmagan lokal ADMIN_LOGIN faylida yozuv yaratmasdan to‘xtadi. Keyin ID41 yaratilib, auditning manzil prefiksi haqidagi taxmini xato chiqdi; audit moslashtirildi. ID42 oqimida yuqoridagi haqiqiy logout kamchiligi topildi. Ushbu sinov yozuvlari faqat nusxada saqlandi. Yakuniy43/44 oqimlari to‘liq o‘tdi; oldingi urinishlar alohida PASS emas.

## Ochiq cheklovlar

- Oddiy Python User-Agent bilan HTTP probe Cloudflare403 oldi; brauzer User-Agent bilan ayni manzillar308/200. Birinchi dalil `redirect-check.json` (11:53:42 UTC, masalan Ray `a4856d20da6c4a47-ARN`). Aniq Cloudflare qoidasini kabinet hodisasisiz taxmin qilmaymiz. Brauzer oqimi ishladi; barcha bot/monitoring clientlari ishlaydi deyilmaydi. Himoyalar o‘zgartirilmadi.
- #22 mahsulotda amaldagi neytral surat belgisi ko‘rindi; bu vazifada boshqa surat biriktirilmadi. #23/#225 haqiqiy materiallari, biznes shartlari, Click provider qabul sinovi, Windows reboot/foydalanuvchisiz boot va monitoring xabarlari ochiq qoladi.
- Ushbu browser logi JS exception/5xxni qamraydi; barcha tarmoqlar, brauzerlar yoki barcha dinamik mixed-content resurslari uchun umumiy kafolat emas.

## Ishlayotgan xizmatlar va to‘xtatish

Hozir hech biri to‘xtatilmaydi. Zarur bo‘lganda ishchi papkadan Waitressni tartibli to‘xtatish:

```powershell
New-Item -ItemType File -Force .audit/https-review/run/stop.request
```

Tunnel uchun `TUNNEL_RESTORE_REPORT.md` dagi PID14832 va tunnel IDni tekshiruvchi stop buyrug‘i amal qiladi. Asosiy LAN63473, eski originlar, DNS va tunnel konfiguratsiyasi bu bosqichda o‘zgarmadi.

O‘zgargan fayllar: `wsgi_app.py`, `restored/profil2.html`, `tools/test_service_health.py`, `tools/test_browser.mjs`, yangi `tools/browser_https_purchase.mjs`, `tools/https_purchase_snapshot.py`, ushbu hisobot va holat/reja hujjatlari. Yozuvlardan oldingi DB backup va tegishli fayl nusxalari faqat ignored `.audit/https-review/` ichida.
