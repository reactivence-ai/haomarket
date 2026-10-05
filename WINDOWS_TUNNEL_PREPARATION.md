# Windows + Cloudflare Tunnel: tayyorgarlik, 2026-10-05

**2026-10-06 yangilanish:** domen endi ma’lum: haomarket.uz. Cloudflared PID 32932 ishlayapti, ready 200; lokal ingress 59305 ga yo‘naltirilgan. HAO PID 27172, HTTPS origin/Secure cookie yoqildi, Click o‘chiq. Tashqi callback POSTlar 403 qaytardi; origin/provider qabul hali tasdiqlanmadi. Joriy dalillar CLICK_READINESS.md boshida. Quyidagi 2026-10-05 holati tarixiy; DNS/email ta’siri bo‘yicha to‘liq zona auditi hali tugallanmagan, DNS o‘zgartirilmadi.

## Aniqlangan holat

- Joriy foydalanilayotgan server: **http://127.0.0.1:59305**, PID **28132**; katalog HTTP 200.
- Jarayon muhiti tekshirildi: `C:/Users/AORUS/OneDrive/Desktop/Haomarket/.audit/action-browser-20261002-140542/haomarket.db`. Asl `haomarket.db` emas.
- Ikkinchi UI sinov serveri: 61239/PID 25836, `.audit/action-browser-20261002-160010/haomarket.db`. Bundan tashqari 9 eski HAO sinov listeneri bor. Hech biri yoki boshqa loyiha serveri to‘xtatilmadi.
- `cloudflared` o‘rnatilgan: `C:/Program Files (x86)/cloudflared/cloudflared.exe`, versiya 2026.8.3. Tekshiruv paytida cloudflared jarayoni yo‘q. Cloudflare account/tunnel credential mavjudligi tekshirilmagan.
- `.env` va joriy sinov jarayonida Click o‘chiq; hosted ham o‘chiq. Secretlar chiqarilmadi. Server restart qilinmadi, `.env`/DNS o‘zgartirilmadi.

## Ilovadagi HTTPS/proxy/CSRF

Server faqat `127.0.0.1` ga bind qiladi; tunnelning origin service manzili `http://127.0.0.1:59305` bo‘lishi mumkin. Brauzer → Cloudflare HTTPS; cloudflared → shu kompyuterdagi server HTTP. Lokal portni router orqali internetga ochish shart emas. [Cloudflare routing](https://developers.cloudflare.com/tunnel/concepts/routing/).

Domen aniqlangandan keyingi **alohida sinov jarayoni** uchun:

```dotenv
HAO_BASE_URL=https://TASDIQLANGAN-DOMEN
HAO_COOKIE_SECURE=1
HAO_CLICK_ENABLED=0
HAO_CLICK_HOSTED_ENABLED=0
HAO_SEED_DEMO=0
```

`HAO_DB_PATH` mutlaq `.audit` nusxasiga, `HAO_ENV_FILE` esa shu sinov konfiguratsiyasiga yo‘nalsin. Hozirgi jarayon BASE_URL HTTP localhost, cookie Secure o‘chiq. Mavjud launcherlarda env qiymatlari avvaldan berilishi mumkin; `load_env` mavjud process envni almashtirmaydi. Faylni tahrirlashning o‘zi ishlayotgan serverga ta’sir qilmaydi. Keyingi ishga tushirishda process env va DB yo‘li yana tekshirilsin. Hozir lokal loginni buzmaslik uchun Secure flag almashtirilmadi.

Cookie host-only, HttpOnly, SameSite=Lax; Secure konfiguratsiyasi HTTP origin hopda ham chiqariladi. Domen orqali ishlaganda mahalliy login cookie domen bilan ulashilmaydi; yangi login kerak. CSRF sessiya tokeni bilan tekshiriladi. Uni proxy uchun o‘chirish yoki keng CORS qo‘shish kerak emas. Host/X-Forwarded-Host asosida to‘lov/pochta origin yaratish yo‘q; `HAO_BASE_URL` ishlatiladi.

**Ochiq cheklov:** rate limit `client_address`ga bog‘langan; tunnel ortida barcha mijozlar localhost bo‘lib ko‘rinadi va 10/min/path limitini bo‘lishadi. Xom X-Forwarded-For/CF-Connecting-IPni shunchaki ishonchli deb qabul qilish qo‘shilmadi. Ommaviy trafikdan oldin faqat ishonchli proxy zanjiri uchun IP/rate-limit siyosati alohida ishlab chiqilsin. Sessiyalar xotirada, server stdlib prototip; tunnel buni production serverga aylantirmaydi. DEPLOYMENT_READINESS.md ochiq bandlari saqlanadi.

## Click callbacklari

- `POST /payments/click/prepare`
- `POST /payments/click/complete`

Domen ulangach to‘liq yo‘llar `https://<domen>/payments/click/prepare` va `https://<domen>/payments/click/complete`. Ular cookie/CSRF loginidan oldin provider imzo tekshiruviga yo‘naltiriladi. Hozir ikkalasi localhostda **404**, chunki Click o‘chiq; bu kutilgan holat. Muvaffaqiyatli tashqi callback yoki provider qabuli deb hisoblanmaydi.

Keyingi tashqi tekshiruvda POST body va Content-Type saqlanishi, javob JSON bo‘lishi, redirect/CAPTCHA/Access login bilan to‘silmasligi tekshirilsin. Sinov saytiga Cloudflare Access qo‘yilsa, Click ishlatiladigan bosqichda faqat shu ikki callback yo‘liga tegishli qoida rejalansin; butun admin himoyasini ochmang. Shaxsiy sahifalar, sessiya va callbacklarga Cache Everything qoidasini qo‘ymang; ilova no-store javoblarini saqlang. Secret/body/tokenlarni loglamang.

## DNSdan oldin — hali bajarilmagan

Aniq domen/subdomen foydalanuvchidan so‘raldi. Domen berilmagani uchun mavjud DNS va xizmatlarga ta’sir bahosi tugamagan.

1. Maqsad hostname va apex uchun NS, A, AAAA, CNAME, MX, TXT/SPF, DMARC, CAA; DKIM selectorlari va SRV/verification yozuvlarini DNS panel eksporti bilan tekshirish. Faqat umumiy DNS query barcha yozuvlarni topmaydi.
2. Mavjud sayt redirect/sertifikati, email provayderi va boshqa subdomen xizmatlarini aniqlash. Mavjud apex/www yoki MX yozuvlarini taxminan almashtirmaslik.
3. Imkon bo‘lsa ishlatilmayotgan alohida `shop`/`staging` subdomenini tanlash. Nameserver almashishi zarur bo‘lsa avval butun zona xizmatlarini ko‘chirish ta’siri va rollbackni tayyorlash.
4. Cloudflare accountda mos tunnelni tanlash/yaratish, aynan hostname → localhost service bog‘lash. Public hostname yaratish DNS yozuvi yaratishi mumkin; ushbu audit tugamasdan dashboardda ham route saqlanmasin.

## Tayyorlangan va tekshirilgan

`examples/cloudflared.yml` — faqat placeholderli ingress namuna, boshqa hostname uchun 404. Credential qiymati yo‘q; UUID/hostname/fayl yo‘li lokal sozlashda almashtiriladi. `cloudflared tunnel --config examples/cloudflared.yml ingress validate`: **OK**; bu faqat sintaksis, tunnel yoki DNS yaratilmagan. [Rasmiy konfiguratsiya](https://developers.cloudflare.com/tunnel/features/locally-managed-tunnels/configuration-file/).

`python -B tools/test_tunnel_preparation.py`: **3/3 PASS**, `.audit/actions-5f02b2fecb1a`. Secure/HttpOnly/Lax cookie, noto‘g‘ri CSRF rad etilishi/mavjud login, public HTTPS origin va o‘chiq callbacklar ajratilgan nusxada tekshirildi. Tashqi browser/TLS/tunnel, DNS va Click provider sinovi **bajarilmagan**.

**Keyingi qadam:** aniq domen/subdomenni olish va yuqoridagi DNS/xizmat auditini bajarish. Shundan keyin review qilinadigan hostname/ingress va process env tayyorlanadi. Hozir tunnel ochilmaydi va DNS o‘zgarmaydi.
