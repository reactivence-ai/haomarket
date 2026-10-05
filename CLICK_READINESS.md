# Click: lokal protokol tayyorligi

## 2026-10-06 — katalog bosqichida saqlangan holat

Click ishlari davom ettirilmadi. `HAO_CLICK_ENABLED=0`, `HAO_CLICK_HOSTED_ENABLED=0` ommaviy va 61460 nusxa serverida tekshirildi. Service ID 108678; Prepare `https://haomarket.uz/payments/click/prepare`, Complete `https://haomarket.uz/payments/click/complete`. Quyidagi origin/403 tekshiruvi oldingi dalil; bu bosqichda yangi tashqi callback yoki real to‘lov yuborilmadi. Eski lokal regressiya provider qabuli emas.

Ochiq: Cloudflare Security → Events, 2026-10-06 **00:54:12–13 Asia/Tashkent**, Prepare Ray `a45efa150dbcef51-LHR`, Complete Ray `a45efa19a91bde91-ARN`. Oldingi 403 — Cloudflare 1010 / User-Agent tekshiruvi; ruxsat etilgan UA bilan originning o‘chiq 404 javobi yetib kelgani to‘lov ishlashini anglatmaydi. Oshkor bo‘lgan maxfiy kalitlar to‘lovdan oldin yangilanishi kerak. Rotatsiya, rekvizitlarning test/ishchi maqomi va haqiqiy provider sinovi tasdiqlanmagan. Fiskal chek ham alohida sozlanmagan.

## 2026-10-06 — 403 sababi ajratildi

**403 ilovadan emas: Cloudflare `error code: 1010`, User-Agent/browser signature tekshiruvi.** Bir xil endpoint va yaroqsiz POST body bilan `Python-urllib/3.12` → 403, `HAO-Connectivity-Check/1.0` → origin 404. Bo‘sh/to‘ldirilgan body va query variantlari ham tekshirildi: ajratuvchi omil User-Agent bo‘ldi. Himoya/DNS/ilova kodi o‘zgartirilmadi.

Dalil: 403 response `Server: cloudflare`, `Content-Type: text/plain; charset=UTF-8`, 17 bayt `error code: 1010` matni. Cloudflare [1010 hujjati](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1010/) va [Browser Integrity Check](https://developers.cloudflare.com/waf/tools/browser-integrity-check/) bu browser signature tekshiruviga mosligini tushuntiradi. Aniq kabinetdagi qoida/source yozuvi hali ko‘rilmagan.

| Bloklangan POST | Ray ID | Cloudflare Date (UTC) |
|---|---|---|
| Prepare | `a45efa150dbcef51-LHR` | 2026-10-05 19:54:12 |
| Complete | `a45efa19a91bde91-ARN` | 2026-10-05 19:54:13 |

Toshkent vaqti: **2026-10-06 00:54:12–13**. Mijoz/origin soati Cloudflare Date dan taxminan 3–4 soniya orqada; dashboardda kamida ±1 daqiqalik oynani ishlating.

**Origin yetib borishi tasdiqlandi:** noyob `diagnostic=hao-probe-...` markerli to‘rtta tashqi POSTning har biri `.audit/action-browser-20261002-140542/server.log` da bir martadan topildi, status 404. Lokal nazorat POSTlari ham logga tushdi. Standart UA bilan bloklangan nazorat so‘rovlari logga tushmadi. Tashqi ruxsat etilgan javobda ilovaning `Xatolik / 404 / Not Found` mazmuni bor; body Cloudflare qo‘shimchasi sabab lokal body bilan baytma-bayt teng emas. Marker + status + vaqt korelyatsiyasi origin dalilidir.

Oxirgi muvaffaqiyatli transport POSTlari: Prepare Ray `a45efa172c503483-ARN`, Complete Ray `a45efa1b98d28745-ARN`, ikkalasi HTTP 404. Payload faqat `action=invalid`; secret, order, amount yoki provider to‘lov so‘rovi yuborilmadi. **404 faqat Click o‘chiq endpointgacha HTTPS yo‘li ishlayotganini bildiradi, to‘lov integratsiyasi emas.**

Mahalliy dalillar `.audit/callback-probe-20261006/`: `result.json` (marker/log vaqt/header/body xeshi), `exact-request.json`, `matrix.json`, `user-agent.json`. Secret/cookie/raw javob bodylari saqlanmadi. Asl baza, sinov baza va ikkala 0 flag o‘zgarmadi.

**Keyingi qadam:** Cloudflare sayt → Security → Events/Security Events da yuqoridagi Ray ID, vaqt, hostname `haomarket.uz`, POST va aniq callback path bo‘yicha Block hodisasini topish; service/source Browser Integrity Check yoki User-Agent qoidasi ekanini tasdiqlash. Dashboard nomlari/filtrlari ko‘rinishga qarab farqlanishi mumkin. Zarur istisno faqat shu hostname + POST + aynan ikki callback path uchun tegishli BIC tekshiruviga qo‘llansin; WAF/Access himoyalarini butun sayt bo‘yicha o‘chirmang. Qoida hozir yaratilmagan. Clickning haqiqiy User-Agent/IP trafikiga ruxsat berilishi provider qabulida alohida tekshiriladi; mahalliy UA almashtirish provider testining o‘rnini bosmaydi.

## 2026-10-06 — domen va ishlayotgan jarayon tekshiruvi

Foydalanuvchi kabinetda Prepare/Complete URLlari saqlanganini bildirdi; kabinet mustaqil ochib tekshirilmadi. `.env` va yangilangan 59305 serveridagi Service ID foydalanuvchi ko‘rsatgan IDga teng. Secret qiymati chiqarilmadi; ID/Secret haqiqiyligi hamda test yoki ishchi ekanligi provider bilan tasdiqlanmagan.

`.env` va faqat mavjud `.audit` serveri moslashtirildi: `HAO_BASE_URL=https://haomarket.uz`, `HAO_COOKIE_SECURE=1`, `HAO_CLICK_ENABLED=0`, `HAO_CLICK_HOSTED_ENABLED=0`. `tools/restart_manual_review.py` ga HTTPS origin va Click sozlamalarini aniq qayta yuklash opsiyalari qo‘shildi. Jarayon o‘z bazasi tekshirilgach zaxiralanib yangilandi; boshqa server/tunnel to‘xtatilmadi.

Joriy PID **27172**, lokal port **59305**. Jarayon bazasi `C:/Users/AORUS/OneDrive/Desktop/Haomarket/.audit/action-browser-20261002-140542/haomarket.db`. Asl `haomarket.db` va shu sinov DBsi oldin/keyin qator fingerprintlarida teng. Dalil `.audit/https-readiness-20261006/result.json`. Cookie HTTP origin javobida ham Secure, HttpOnly, SameSite=Lax.

Domen DNSi Cloudflare nameserverlariga, A javobi Cloudflare IPga yo‘nalgan. Ishlayotgan cloudflared PID 32932; lokal `/ready` 200. Lokal `C:/Users/AORUS/.cloudflared/config.yml` ingressi **haomarket.uz va www.haomarket.uz → http://127.0.0.1:59305**. Bu konfiguratsiya va jarayon bazasi tasdiqlandi; tashqi javob aynan shu origin ilovasidan kelgani hali tasdiqlanmagan.

| Diagnostika | Natija |
|---|---|
| Lokal POST `/payments/click/prepare` | 404 — Click o‘chiq |
| Lokal POST `/payments/click/complete` | 404 — Click o‘chiq |
| Tashqi HTTPS GET `https://haomarket.uz/` | 403; Server: cloudflare |
| Tashqi HTTPS POST `https://haomarket.uz/payments/click/prepare` | 403; Server: cloudflare |
| Tashqi HTTPS POST `https://haomarket.uz/payments/click/complete` | 403; Server: cloudflare |

Tashqi POSTlar **bo‘sh diagnostik body** bilan, credentials/order/amountsiz yuborildi. TLS so‘rovi HTTP javobigacha yetdi, ammo 403 sabab aniq origin zanjiri tasdiqlanmadi. Javobda xatoni aniqlaydigan title, error code yoki cf-mitigated belgisi yo‘q; WAF/Access/qoida yoki boshqa sabab ekanini taxmin qilmaymiz. Lokal 404 ham, tashqi 403 ham muvaffaqiyatli integratsiya emas. DNS va Cloudflare qoidalari o‘zgartirilmadi.

**18/18 lokal test PASS:** `tools/test_click_review.py` (12), `tools/test_click_hosted.py` (3), `tools/test_tunnel_preparation.py` (3). Imzo, summa, order/prepare bog‘lanishi, takror/parallel callback, bekor/expiry, hosted checkout, return tasdiqlamasligi, cookie/CSRF tekshirildi. Faqat mavjud hisobli ajratilgan nusxalarda. Dalillar `.audit/actions-639abdbf0d77`, `.audit/actions-2615f31e0080`, `.audit/actions-e3ded5a55675`, `.audit/actions-2ecc34142efc`. Real pul yoki provider to‘lov so‘rovi yuborilmadi.

**Kalitlarni yangilash talab qilinadi:** avvalgi skrinshotda ko‘ringan secret/parollarni tegishli kabinetda almashtirish, eski kalitlarni bekor qilish kerak. Yangi kalitlarni chat/skrinshot/Gitga bermang; faqat lokal `.env` yoki secret storagega kiriting. Rotatsiya hozir bajarilgan yoki yangi secret haqiqiy deb tasdiqlanmagan. Ikkala Click flag 0 bo‘lib qolsin.

**Keyingi aniq qadam:** Cloudflare Security Events, Access va hostname/tunnel route qoidalaridan 403 sababini topish; aynan ikki callbackni login/challenge/redirectsiz originga yetkazish. Qoidalarni keng o‘chirib yubormaslik. So‘ng Click o‘chiq holda domen POSTi ilovaning kutilgan 404 javobigacha yetishini qayta tekshirish va origin logi bilan bog‘lash. Kalitlar almashtirilib, test merchant turi aniqlangandan keyingina alohida provider qabul rejasi. Public browser login, provider callback va pul operatsiyasi hozir tekshirilmagan.

## Hosted checkout yakuni — 2026-10-05

**Kod amalga oshirildi, lokal testdan o‘tdi; Click o‘chiq. Provider qabuli bajarilmagan.** Quyidagi avvalgi auditdagi “hosted checkout yo‘q” qaydi tarixiy holatdir.

### Amaldagi adapter

[Rasmiy Payment Button](https://docs.click.uz/en/click-button) hujjati rasmiy saytning joriy JS resursidan qayta tekshirildi (`.audit/click-review-20261005/hosted-official.js`). URL: `https://my.click.uz/services/pay`. Yuboriladigan parametrlar: `service_id`, `merchant_id`, `amount` (N.NN), `transaction_param` (ichki order ID), `return_url`. Maxfiy kalit URLga qo‘shilmaydi; ixtiyoriy card_type yuborilmaydi.

- Checkout Clickni tanlash imkonini faqat barcha sozlamalar va ikkala yoqish bayrog‘i bo‘lganda ko‘rsatadi; soxta POST ham serverda rad etiladi.
- Buyurtma, snapshot, rezerv, pending payment va rezerv muddati bitta tranzaksiyada yoziladi. Hosted URL serverdagi saqlangan order total va IDdan tuziladi. Mijoz amount/merchant/return URLini belgilay olmaydi.
- Xaridor rasmiy Click URLiga 303 bilan o‘tadi. `/buyurtma/<number>` return sahifasi autentifikatsiya va mavjud egalik tekshiruvlari bilan faqat holatni ko‘rsatadi; to‘lovni tasdiqlamaydi.
- Shu sahifadagi “Click to‘loviga o‘tish” CSRF himoyali POST `/tolov/<number>/click` orqali o‘sha buyurtma uchun URL beradi. Faqat egasi, pending va rezerv muddati tugamagan buyurtma; paid/bekor/expiry rad etiladi. Yangi payment yoki order yaratilmaydi.
- Eski test tasdiqlash endpointi Click paymentlarni rad etadi, hatto `HAO_PAYMENT_MODE=test` bo‘lsa ham. Click paid faqat tekshirilgan Complete orqali yoziladi.

### Bo‘sh sozlamalar va yopiq holat

`.env.example` da bo‘sh qiymat bilan: `HAO_CLICK_HOSTED_ENABLED`, `HAO_CLICK_SERVICE_ID`, `HAO_CLICK_SECRET`, `HAO_CLICK_MERCHANT_ID`, `HAO_CLICK_RESERVE_SECONDS`. `HAO_CLICK_ENABLED=0` xavfsiz o‘chiq standart sifatida qoldi. Mahalliy `.env` o‘zgartirilmadi, real rekvizitlar kiritilmadi.

Hosted checkout uchun ikkala flag `1`, xizmat ID/secret, merchant ID, ochiq HTTPS root `HAO_BASE_URL` va biznes tasdiqlagan musbat rezerv sekundlari zarur. TTL uchun sukut qiymat yo‘q; sinovdagi 900 sekund faqat sintetik test qiymati. Noto‘g‘ri/bo‘sh sozlama, HTTP yoki localhost/private IP checkoutni yopiq qoldiradi. Callback adapteri alohida `HAO_CLICK_ENABLED` + service/secret bilan boshqariladi; hosted flagni o‘chirish avvalgi pending callbacklarni qabul qilishni avtomatik to‘xtatmaydi.

### Callback va HTTPS server talablari

Tasdiqlangan domen `HAO_BASE_URL=https://<sizning-domeningiz>` bo‘lganda kabinetga quyidagilar kiritiladi (bu placeholderlar tayyor ishlaydigan manzil emas):

- Prepare: `https://<sizning-domeningiz>/payments/click/prepare`
- Complete: `https://<sizning-domeningiz>/payments/click/complete`
- Return: `https://<sizning-domeningiz>/buyurtma/<order-number>` — server har buyurtma uchun yaratadi.

DNS tashqi serverga yo‘nalishi, 443 port ochiqligi, ishonchli amaldagi TLS sertifikati va to‘liq chain zarur. Reverse proxy shu ikki POST yo‘lni redirect/login/CAPTCHA bilan to‘smasin; `application/x-www-form-urlencoded` body o‘zgartirilmasin, JSON javob saqlansin. Callbacklar login/CSRF token emas, imzo bilan autentifikatsiyalanadi. Query/body/secretlarni access yoki debug logga chiqarmang. Xaridor HTTPS sessiyasi uchun `HAO_COOKIE_SECURE=1` kerak.

Hozirgi lokal stdlib serverni production tayyor server deb hisoblamang: proxy, sessiya saqlash, worker modeli, uptime, monitoring, expiry sweep va yuk qabuli DEPLOYMENT_READINESS.md dagi ochiq bandlardir. `.env`ga HTTPS origin yozish DNS/TLS/provider reachabilityni tasdiqlamaydi. Public callbacklar tashqi tarmoq va Click tomonidan hali tekshirilmagan.

### Joriy test dalillari va ochiq bandlar

`python -B tools/test_click_hosted.py`: **3/3 PASS**, `.audit/actions-e1099057166f`. Sozlamalarning har biri yo‘qligi/noto‘g‘ri origin; DB total + yetkazish va soxta parametrlar; egasi/retry/expiry; return va test endpoint paid qilmasligi; hosted orderning haqiqiy lokal Prepare/Complete oqimi.

`python -B tools/test_click_review.py`: **12/12 PASS**, `.audit/actions-0e4a9bbb75c1`, `.audit/actions-6874c77733bf`. Imzo/xato/takror/parallel/bekor/sweep hamda cash checkout regressiyasi. URL redirectlari testda kuzatildi, Click URLi ochilmadi. Barcha yozuvlar nusxada; haqiqiy mahsulot/hisoblar yoki asl baza o‘zgartirilmadi.

**Bajarilmagan:** provider Playground/Postman yoki real test merchant qabuli, tashqi HTTPS, haqiqiy brauzerda Click to‘lov oynasi va real pul operatsiyasi. Reversal/reconciliation hamon alohida ochiq. Keyingi qadam: test merchant rekvizitlari, HTTPS domen va rezerv/kechikkan to‘lov siyosatini tasdiqlash; izolyatsiyalangan test deploymentda provider qabulini bajarish. Hozir yoqish talab qilinmaydi.

## Joriy tekshiruv — 2026-10-05

**Click o‘chiq. Haqiqiy to‘lov yoki provider sandbox so‘rovi yuborilmadi.** Ushbu bo‘lim pastdagi tarixiy qaydlardan ustun.

### Kodda tayyor va yetishmayotgan qismlar

`click_payments.py` POST `/payments/click/prepare` va `/payments/click/complete` uchun form-urlencoded so‘rov, JSON javob, imzo/service/order/summa/prepare ID tekshiruvini bajaradi. Standart holatda callback 404. Callback summasi ham `payments.amount`, ham `orders.total` bilan teng bo‘lishi kerak. Ichki hisob butun tiyin; imzo kelgan summa matnidan olinadi. Checkout mahsulot + yetkazishni serverda hisoblaydi.

Prepare paid qilmaydi. Faqat tekshirilgan muvaffaqiyatli Complete to‘lovni tasdiqlaydi. Return querysi tasdiqlamaydi. `BEGIN IMMEDIATE`, provider tranzaksiyasi va barcha oldingi paid/refunded paymentlar tekshiruvi takroriy tushumni cheklaydi. Payment events provider amali sifatida qayd etiladi; yetkazish holati alohida. Bekor/expiry rezervni bo‘shatadi, paid ortga o‘zgarmaydi.

Hosted checkout/Click payment yaratish adapteri, tashqi reversal va reconciliation hali yo‘q. Test pending Click holatini faqat nusxada tayyorlaydi. Sozlamalarni kiritishning o‘zi integratsiyani tugatmaydi.

### Rasmiy manbalar tekshirildi

2026-10-05: [Shop so‘rovlari](https://docs.click.uz/en/shop-api/requests), [xato kodlari](https://docs.click.uz/en/shop-api/errors), [to‘lov tugmasi](https://docs.click.uz/en/click-button), [Playground](https://docs.click.uz/en/testing/playground), [Postman](https://docs.click.uz/en/testing/postman). Oddiy HTML umumiy sahifa qaytargani uchun rasmiy main/runtime route xaritasi orqali shu sahifalarning JS resurslaridagi matn o‘qildi. Lokal dalil `.audit/click-review-20261005/` da, Gitga kiritilmaydi.

Prepare formulasi: `MD5(click_trans_id + service_id + SECRET_KEY + merchant_trans_id + amount + action + sign_time)`. Complete uchun `merchant_trans_id` dan keyin `merchant_prepare_id` qo‘shiladi; ajratgich yo‘q. Kod mos, test imzoni mustaqil tuzadi.

Rasmiy hujjat muvaffaqiyatli Prepare/pul yechishdan keyingi Complete xatolari qo‘lda tekshiruvga tushishi mumkinligini aytadi. Rezerv muddati va kechikkan callback siyosati kelishilishi kerak. Rasmiy saytda Playground va 15 ssenariyli Postman generatori borligi tasdiqlandi; bu haqiqiy merchant sandbox qabuli emas.

### Tuzatilgan xato

ASCII bo‘lmagan `sign_string` `hmac.compare_digest` ichida `TypeError` chiqarib HTTP javobini uzardi. `.audit/actions-14af1ce172f3` da qayta hosil qilindi. Endi avval 32 hexadecimal belgi formati tekshiriladi; xato imzo JSON `-1` bilan rad etiladi, yozuv yaratilmaydi. Funksiya va HTTP regressiyasi o‘tdi.

### Avtomatik testlar: 12/12 PASS

`python -B tools/test_click_review.py`; faqat mavjud hisobli ajratilgan baza nusxalari.

| Tekshiruv | Natija |
|---|---|
| Server summasi + yetkazish; mijoz yuborgan soxta summa/tarif | PASS |
| Prepare/Complete; imzo/service/summa/order/prepare ID; yo‘q maydon va endpoint action | PASS |
| Takroriy Prepare/Complete, parallel Complete va qo‘shimcha pending payment | PASS; bitta paid event |
| Provider `-5017`, bekor takrori, bekordan keyin success | PASS; to‘lanmaydi |
| Expiry, callbacksiz sweep, o‘chiq scheduler | PASS |
| Return `paid/success/status` querylari | PASS; pending qoladi |
| Faqat to‘g‘ri success Complete; yetkazish alohida | PASS; paid paytida order new, omborga yuborganda paid saqlanadi |
| Unicode/noto‘g‘ri formatdagi imzo | PASS; HTTP JSON `-1` |

Dalil: `.audit/actions-0e938bd90759` (10 guruh), `.audit/actions-f8e03782c874` (2 yetkazish guruhi). Har nusxadagi mavjud users qatorlari baseline bilan barcha ustunlarda teng. Asl bazaning 14 jadvali oldingi fingerprint bilan teng. `config-presence.json` va `preservation.json` faqat xavfsiz holat natijalarini saqlaydi. Yangi brauzer/provider to‘lovi bajarilmagan.

### Sozlamalar — faqat mavjudlik

Repo `.env`, agent env va mavjud 59305 sinov serveri jarayoni tekshirildi; maxfiy qiymatlar chiqarilmadi.

| Sozlama | Holat |
|---|---|
| `HAO_CLICK_SERVICE_ID` | Yo‘q |
| `HAO_CLICK_SECRET` | Yo‘q |
| Hosted checkout merchant ID | Tekshirilgan lokal sozlamalarda yo‘q; adapter hali iste’mol qilmaydi |
| Merchant API user ID | Tekshirilgan lokal sozlamalarda yo‘q; adapter hali iste’mol qilmaydi |
| `HAO_CLICK_ENABLED` | Repo/agentda yo‘q; sinov jarayonida mavjud, o‘chiq |
| `HAO_BASE_URL` | Repo/agentda yo‘q; sinov jarayonida mavjud, HTTP localhost |
| Ochiq HTTPS callback domeni va provider test xizmati tasdig‘i | Tekshirilgan konfiguratsiyada yo‘q |

Click kabinetiga kirilmagan: masofadagi sozlamalar holati noma’lum. Lokal sozlama yo‘qligi kabinetdagi hisob yo‘qligini anglatmaydi.

### Keyingi aniq qadamlar va bajarilmagan sinovlar

1. Click kabinetidan testga ruxsatli **service_id, shu xizmat secret_key, hosted checkout merchant_id**, muhit/xizmat va test tartibi tasdig‘ini olish. Sirlarni faqat lokal env/secret storagega kiritish. Invoice/reversal tanlansa Merchant API user ID va ruxsatlar ham kerak.
2. Tasdiqlangan domen, DNS/TLS/reverse proxy, HTTPS `/payments/click/prepare`, `/payments/click/complete` va return URLni tayyorlab kabinetga kiritish. Hozir aniq domen yo‘q: DNS/TLS va tashqi yetib borish sinovi bajarilmagan. Localhost tashqi callback dalili emas.
3. Serverdagi order total/ID asosida hosted checkout adapterini tugatish; rezerv TTL, kechikkan pul/reversal/reconciliation siyosatini kelishish. Return sahifasi faqat holatni o‘qisin.
4. Rasmiy Playground/Postman bilan ajratilgan test muhitini, so‘ng Click yuboradigan haqiqiy test callbacklarini qabul qilish. Ikkalasi ham hozir bajarilmagan. Lokal PASS provider qabul testi emas. Haqiqiy to‘lovni yoqish ushbu topshiriqda bajarilmaydi.

## Tarixiy qaydlar — 2026-09-30

2026-09-30: **o'chiq, real to'lovga tayyor deb belgilanmaydi**.

Yetkazish integratsiyasidan keyin: checkout `payments.amount = orders.total = items_total + delivery_fee` yozadi. `tools/test_delivery.py` ning 13/13 to'plamida faqat mahsulot summasi bilan imzolangan callback -2, yetkazishli yakuniy summa bilan prepare/complete PASS, merchant sozlamalarisiz callback 404. Bu lokal nusxadagi sintetik protokol sinovi; haqiqiy provider qabul holati o'zgarmagan.

## Ulanish uchun topshirilishi kerak bo'lgan sozlamalar

| Nima kerak | Hozirgi koddagi joyi / holati |
|---|---|
| Click bergan Shop `service_id` | `HAO_CLICK_SERVICE_ID`; haqiqiy qiymat yetishmaydi |
| Shu xizmatning Shop maxfiy kaliti (`secret_key`) | `HAO_CLICK_SECRET`; xavfsiz env/secret saqlash orqali, chat/Gitga emas; yetishmaydi |
| Sinov yoki haqiqiy muhit va xizmat tasdig'i | Click/merchantdan yozma ulanish ma'lumoti; sandbox mavjudligi va rekvizitlari tasdiqlanmagan |
| Callback yo'llari uchun tasdiqlangan HTTPS domen | `https://<tasdiqlangan-domen>/payments/click/prepare` va `/payments/click/complete`; domen noma'lum, bu tayyor URL emas |
| Xaridor qaytadigan HTTPS URL | Merchant bilan kelishiladi; query to'lov tasdig'i bo'lmaydi; outbound checkout adapteri hali yo'q |
| Hosted checkout rekvizitlari | Merchant identifikatori va tanlangan to'lov boshlash usulining joriy rasmiy parametrlari; ulanish ma'lumoti kerak |
| Invoice/reversal API ishlatilsa | Merchant API uchun tegishli `merchant_user_id`, autentifikatsiya ma'lumoti va ruxsatlari provider tomonidan berilishi kerak; hozir o'qiladigan env nomlari emas |
| Valyuta, summa va buyurtma identifikatori kelishuvi | Lokal model UZS/tiyin aniqligida; tashqi xizmat parametrlari va merchant_trans_id mosligi sandboxda qabul qilinadi |
| Rezerv muddati, timeout, kechikkan to'lov va reconciliation | Biznes/provider qarori kerak; qiymat taxmin qilinmaydi |
| Yoqish bayrog'i | `HAO_CLICK_ENABLED`; hozir o'chiq. Yoqish faqat callbackni ochadi, checkoutni tayyor qilmaydi |

**Lokal PASS:** imzo, summa, action/service, order/prepare bog'lanishi, takror/parallel so'rov, bekor/expiry holatlari. 2dad858 dalili saqlangan; ushbu hujjat/UI davomida payment kodi o'zgarmadi, testlar qayta bajarilmadi.

**Haqiqiy provider qabuli: bajarilmagan.** Test merchant rekvizitlari va kelishilgan endpointlar berilgach tashqi checkout/invoice/reversal/reconciliation qismini ishlab chiqish va sandboxda tekshirish zarur. Faqat env kiritish bilan integratsiya tugallangan bo'lmaydi. Real pul o'tkazish bajarilmagan.

39efcf3 dan keyingi qayta tekshiruv: `tools/test_panel_audit.py` ichida 4 mavjud Click guruhi va 2 yangi Click audit guruhi PASS (umumiy suite 24/24). Noto'g'ri imzo/summa/service/action, prepare/complete bog'lanishi, takror va parallel so'rovlar tekshirildi. Eski paid yozuvidan keyin pending yozuv bo'lsa ikkinchi prepare qabul qilinishi tuzatildi; barcha payment yozuvlari tekshiriladi, parallel complete faqat bitta paid event beradi. Bu lokal nusxadagi sintetik callback testlari, merchant sandbox dalili emas. Rasmiy Click SDK manbasi qayta ko'rildi.

Yetishmayotgan aniq ma'lumotlar: `HAO_CLICK_SERVICE_ID` va `HAO_CLICK_SECRET` joriy .env hamda sinov jarayonida yo'q; Click yoqilmagan. Merchant/sandbox xizmati tasdig'i, ochiq HTTPS prepare/complete va return URLlari, hosted checkout uchun merchant rekvizitlari, rezerv TTL va kechikkan to'lov/reconciliation qoidalari kerak. Merchant API orqali invoice/reversal tanlansa tegishli merchant/user identifikatorlari va API ruxsatlari ham olinishi kerak; bu kelajak adapterining talabi, hozirgi kodda mavjud env sozlamasi deb ko'rsatilmaydi. Sirlarning qiymatlari o'qish natijasiga, chatga yoki Gitga chiqarilmadi. Real pul so'rovi yuborilmadi.

Rasmiy manbalar: [Click Shop tekshiruvi](https://github.com/click-llc/click-integration-php/blob/master/click/models/BasicPaymentsErrors.php), [prepare/complete javoblari](https://github.com/click-llc/click-integration-php/blob/master/click/models/BasicPaymentMethods.php). docs.click.uz ushbu tekshiruvda ochilmadi. Rasmiy namunada imzo MD5, prepare/complete maydonlari va -1/-2/-3/-4/-5/-6/-8/-9 xatolari tekshirildi. Hisoblash lokal kodda float emas, butun tiyin asosida.

`click_payments.py`: `/payments/click/prepare`, `/payments/click/complete`; server imzo, service, order/payment bog'lanishi, summa va prepare ID ni tekshiradi. Tranzaksiya takrori yangi tushum yaratmaydi. Xato callback va rezerv muddati tugashi xavfsiz bekor qilishga olib keladi; paid holatidagi to'lov ortga o'tmaydi. Brauzerning return querysi to'lovni tasdiqlamaydi. Provider amallari payment_events da actor_id=NULL, reference=click:... bilan qayd etiladi; ular inson bajargan amal sifatida yozilmaydi.

Standart holatda callback 404, checkout faqat naqd. `HAO_CLICK_ENABLED=1`, `HAO_CLICK_SERVICE_ID`, `HAO_CLICK_SECRET` callback adapterini yoqadi, lekin checkoutni yoqmaydi. Sirlar Git/jurnalga yozilmaydi. Ushbu ishda bu sozlamalar haqiqiy serverga kiritilmadi, tashqi to'lov so'rovi yuborilmadi.

Bloklangan tashqi qabul ishlari:

1. Merchant/sandbox xizmatini ulash, HTTPS callback va amaldagi Shop hujjatini merchant bilan tasdiqlash.
2. Hosted checkout/invoice boshlash, valyuta va merchant parametrlarini rasmiy joriy hujjat bilan bog'lash. Hozir bu qism taxminan yozilmagan; UI Clickni taklif qilmaydi.
3. Sandboxda prepare/complete, takror/kechikkan callback, bekor qilish, reversal va reconciliation. Pul qaytarish uchun tashqi API hali ulangan emas; naqd refund kodi Click pulini qaytarmaydi.
4. Kelajak checkout adapteri buyurtmaga reserve_expires_at muddatini tayinlashi kerak. MarketServer Click yoqilgan bo'lsa har 30 soniyada BEGIN IMMEDIATE ichida expiry sweep bajaradi; callback ham muddatni tekshiradi. O'chiq rejimda sweep yozmaydi; callback kelmasdan expiry va takror sweep lokal testdan o'tgan. Merchant qabulida TTL qiymati va kechikkan to'lov reconciliation qoidasi tasdiqlanadi.

Dalil: `python -B tools/test_click.py` — 4/4 lokal guruh; hech qanday tarmoqli to'lov sinovi emas.
