# Local Git / PWA / mobile review

## Git audit

87 original untracked files were reviewed. No prior commits existed. .env, SQLite and sidecars, logs, backups, .audit fixture copies and raw historical capture files remain ignored. No image EXIF metadata was found in the reviewed product/icon raster assets.

Before the first commit, saved HTML CSRF values and Cloudflare beacon tokens were removed. Phone fields became runtime markers; archived profile order/address sections were replaced by empty sections filled from the authenticated session. The obsolete checkout snapshot was replaced by a minimal server-rendered placeholder. Source backups remain outside Git. Synthetic test accounts in test code use test/example domains and are not production user records.

Local commits are split into application/assets/templates, test utilities, and documentation. No remote or push. No configured Git author was found; command-local HAO Market Local <local@haomarket.invalid> was used without changing global settings.

Use `python tools/check_commit_safety.py` after staging. The scanner prints only file/reason, never secret values. It is a targeted safeguard, not a guarantee that arbitrary future PII can be recognized.

## PWA

Manifest scope/start URL and 192/512 PNG endpoints passed HTTP tests. Cache version is hao-public-v2. Offline tests use a real in-memory cache model, not a fabricated unconditional cache result. Cached CSS, JS, icon and neutral image were returned when fetch failed. Private GET/POST and page HTML were never cached. Private navigations fall back only to a generic offline document. no-store/private (case insensitive), redirect, query and foreign-origin responses are excluded. Activation removes only old hao-public-* caches.

Product photos and live catalog HTML are intentionally not precached. Offline support means public UI resources and a generic connection message, not stale prices, stock, cart or orders.

## Mobile

Browser discovery returned no connected browsers. No real mobile screenshot, viewport measurement or pointer hit test was performed.

Static CSS review found the shared width:100% input rule could expand the cart quantity input beyond its inline controls. Quantity input is now fixed at 4rem with two 44px touch buttons; card action rows wrap on narrow screens. Long product names wrap; navigation wraps; mobile grid tracks can shrink. These are code-level fixes, not claims of verified rendered layouts.

## Test results

- P0: 8/8 PASS.
- P1: 10/10 PASS, including concurrent checkout and rollback.
- Full customer path/shared pages/PWA HTTP: 3/3 PASS.
- Service-worker in-memory offline/privacy/update tests: PASS.
- Original database data compared to pre-review backup: unchanged (14 tables).

## Browser checklist still required

Use a separate test DB. Inspect 320, 360, 390, 768 and 1280px widths:
1. Home and catalog: no horizontal page scrollbar, cards remain within viewport, search/category/navigation are reachable.
2. Product: a long name wraps; variant dropdown, quantity and both purchase buttons can be tapped.
3. Cart: tap +/-; verify count and total; controls and removal action do not overlap.
4. Checkout: select saved/new address, leave new address blank and confirm 422 message, then create a test order. Check keyboard does not obscure focused fields and buttons remain reachable.
5. PWA: install, load online once, disconnect, check generic offline page without user/order data. Inspect Cache Storage: public allowlist only. Reconnect and confirm data refreshes.
6. Upgrade: reload SW v2 and confirm old hao-public-v1 is removed while unrelated caches remain.

No public deployment, real payment, or write to the original database was performed.

## Current browser handoff (2026-09-23)

Read baseline commits: 984964b, 0eda3de, 93ec1a9. Browser discovery returned no connected apps/browsers; explicit Edge creation returned "Browser is not available: edge". **No checklist item below passed in a real browser in this stage.**

Isolated server is running at **http://127.0.0.1:59804** (test process PID 28580). It uses `.audit/manual-20260923-171906-4aac/haomarket.db`, never the original database. Synthetic login is in the local ignored file `.audit/manual-20260923-171906-4aac/LOGIN.txt`; credentials are intentionally not copied into this report or Git. If the server stops, run `python -B tools/start_manual_review.py` and use the new URL printed by the launcher.

### Exact manual steps - all pending browser verification

Use Edge/Chrome DevTools (F12), device toolbar (Ctrl+Shift+M), Responsive mode. Repeat at **320, 360, 390, 768, 1280 CSS px**, preferably 900px height and 100% browser zoom. Only use the URL above.

1. **Home/catalog:** open http://127.0.0.1:59804/ and http://127.0.0.1:59804/katalog . Scroll vertically and horizontally. Expected: no page-level horizontal scroll; header/cards/buttons do not overlap. For a measurable check, Console `document.documentElement.scrollWidth <= window.innerWidth` should be true.
2. **Search/filter/sort:** open http://127.0.0.1:59804/katalog?q=UITEST . Expected: UITEST Basic (100,000) and UITEST Plus (150,000). Choose "Avval arzonlari": Basic first; "Avval qimmatlari": Plus first. Click "Erkaklar": Basic only, search and sorting remain selected. Click "Barchasi": both return and current search/sort remain. New HTTP regression covers these parameters, not the real clicks.
3. **Login:** open http://127.0.0.1:59804/kirish . Enter only the synthetic login from LOGIN.txt and click the login button. Do not use a real customer account. Two saved addresses exist: "Sinov uy" and "Sinov ish".
4. **Variant/add:** open http://127.0.0.1:59804/mahsulot/uitest-basic-bd72f3-217 . Choose **L / Kok**, quantity **2**, click "Savatga qo'shish". Expected: success notification and cart count 2. Visit home, catalog, product, http://127.0.0.1:59804/savat , http://127.0.0.1:59804/rasmiylashtirish and http://127.0.0.1:59804/profil : count stays 2.
5. **Cart controls:** at `/savat`, tap `+`: quantity/count 3, total 300,000; tap `-`: 2 and 200,000. Tap "O'chirish": empty cart/count 0. Reopen the product and add L / Kok x2 again. Every button must be reachable and separate at each width.
6. **Required address:** at `/rasmiylashtirish`, choose "Yangi manzil", leave the address blank and click "Buyurtmani tasdiqlash". Expected: readable validation message, no order created, cart remains 2 and total remains 200,000.
7. **Saved address/order:** select "Sinov ish" and confirm. Expected: redirect to `/buyurtma/<generated-number>`; address contains **Sinov kochasi 200**, product variant **L / Kok**, quantity **2**, total **200,000**, payment cash-on-delivery. Cart count becomes 0. Only the copied DB receives the order.
8. **New address:** add L / Kok x1 again, choose "Yangi manzil", enter **Sinov kochasi 300**, retain the prefilled synthetic recipient/phone, confirm. Expected: order address 300, quantity 1, total 100,000. Check that the mobile keyboard does not obscure fields or the confirmation button.
9. **PWA install/offline:** while online, load the catalog once and use the browser install-app action if offered. In DevTools Application -> Service Workers, ensure the worker is active/controlling; reload once if needed. Network -> Offline, then reload `/profil`, `/savat`, `/rasmiylashtirish` and an order URL. Expected: only the generic offline message, no cached user/order/cart details. Cache Storage should list public static paths and `/offline.html` only. In Console, `fetch('/assets/marketplace.css').then(r => r.status)` should give 200 while offline and controlled. Restore Online and reload to see fresh server data.
10. **Upgrade:** if this browser profile already has the old HAO v1 worker/cache, go online, choose Update for the service worker, close old controlled tabs, then reopen the same test origin. Expected: v2 active and old `hao-public-*` caches removed, unrelated caches retained. If no prior v1 worker exists, this is **not yet a real upgrade test**. The legacy-cache cleanup logic passed the model test; do not label that as an actual browser upgrade.

### Fix and tests in this stage

Found through code/HTTP inspection: clicking a category discarded query/sort; submitting sorting discarded the category; the home catalog inherited the previous request's session filter. Fixed with request-local URL parameters, encoded category links preserving query/sort and a hidden category form field.

- `python -B tools/test_release.py`: **4/4 PASS**, including the new filter state regression (failed before the fix, passed after).
- `python -B tools/test_p0.py`: **8/8 PASS**.
- `python -B tools/test_p1.py`: **10/10 PASS**.
- `tools/test_sw.mjs`: **PASS** in Node cache model, not a browser.
- Isolated live server: home/catalog/product/manifest/2 PNG icons/service worker returned HTTP 200.
- Original DB compared to the launcher snapshot: **14 tables unchanged**.

Stage changes: `server.py`, `tools/test_release.py`, `tools/start_manual_review.py`, `REVIEW_REPORT.md`. Browser layout, actual pointer interaction, PWA installation and real offline/worker upgrade remain unverified. No remote, push, public deployment or real payment activation.


## 2026-09-23: yagona katalog qidiruvi va 675 px uchun joylashuv

- Sabab: umumiy header qidiruvi faqat `q` yuborardi; katalog formasi `q`, `category`, `sort` yuboradi. Bosh sahifa, `/index.html` va `/katalog` endi faqat katalog qidiruvini chiqaradi. Boshqa sahifalarda header qidiruvi saqlangan.
- `server.py`: takroriy header formasi olib tashlandi, katalog qidiruvi va saralashga accessible nomlar berildi. Kategoriya va saralash holati saqlanadi.
- `assets/marketplace.css`: katalog headeri ikki ustunli; 700 px va undan tor ekranda navigatsiya alohida qatorga tushadi. Qidiruv maydoni siqila oladi, tugma alohida ustunda; saralash tor ekranda alohida qatorda. Bu CSS o'zgarishi, vizual test natijasi emas.
- `sw.js`: statik resurs yangilanishi uchun kesh `hao-public-v3` ga ko'tarildi.
- `tools/test_release.py`: har sahifada aynan bitta qidiruv inputi, kategoriya bilan birga matnli qidiruv, narx bo'yicha ikkala saralash, nofaol/boshqa kategoriya/mos kelmagan mahsulotlar chiqarilmasligi va bo'sh natija tekshirildi.

Mahsulotlar farqi (bazalar faqat o'qildi): asl bazada active=1: 38; sinov bazasida active=1: 40. Qo'shimcha ID 217 `UITEST Basic`, ID 218 `UITEST Plus`, ikkalasi active=1. Ular `tools/start_manual_review.py` yaratgan sinov mahsulotlari. Asl mahsulotlarning ID/nom/statuslari bir xil, yo'qolgan ID yo'q. Demak farq filtrdan emas, alohida bazadagi ikki sinov yozuvidan. Asl bazaning barcha jadvallari fingerprintlari oldingi saqlangan nusxa bilan bir xil.

Bajarilgan testlar:
- `python -B tools/test_p0.py`: 8/8 OK.
- `python -B tools/test_p1.py`: 10/10 OK.
- `python -B tools/test_release.py`: 5/5 OK; yozuvlar faqat alohida sinov bazalarida.
- `tools/test_sw.mjs`: Node orqali in-memory cache modeli PASS, shaxsiy URL va POST keshdan chiqarilishi hamda eski kesh yangilanishi. Bu real brauzer offline sinovi emas.
- Sinov serveri o'sha alohida baza bilan qayta ishga tushirildi. `http://127.0.0.1:59804/`: HTTP 200, HTMLda bitta qidiruv inputi va 40 mahsulot.
- `git diff --check`: o'tdi.

Brauzer holati: avtomatlashtirish vositasi `apps=[]`, `browsers=[]` qaytardi. Ushbu bosqichda real brauzerda hech bir band tekshirildi deb belgilanmaydi. Gorizontal scroll, ustma-ust tushish va tugmalarning amalda bosilishi hali qo'lda tekshiriladi.

Qo'lda qisqa tekshiruv:
1. `http://127.0.0.1:59804/` ni Ctrl+F5 bilan yangilang. DevTools ekran kengligini 320, 360, 390, 675, 768, 1280 px qiling. Katalogda bitta qidiruv bo'lsin; 675 px da logo va navigatsiya alohida qatorda, qidiruv/tugma va saralash o'z chegaralarida bo'lsin. Gorizontal scroll yoki ustma-ust element bo'lmasin.
2. Qidiruvga `UITEST` yozib `Qidirish`ni bosing: 2 mahsulot. `Erkaklar` kategoriyasini bosing: faqat `UITEST Basic`. `Avval qimmatlari`ni tanlang: qidiruv matni va kategoriya saqlansin. `Barchasi`ni bosing: `UITEST Plus` oldinda, `UITEST Basic` keyin. `Avval arzonlari`: tartib teskari.
3. `UITEST Basic`ni oching: headerda bitta qidiruv bo'lsin. Katalogga qayting: yana bitta katalog qidiruvi. Navigatsiya va qidiruv tugmalarini barcha kengliklarda bosing.
4. DevTools Application orqali service worker yangilanishini kuting va eski tablarni yoping. Aktiv kesh `hao-public-v3` bo'lsin; eski `hao-public-v2` o'chsin. Offline rejimda shaxsiy kabinet, savat, checkout va buyurtma tafsilotlari chiqmasin. Bu tekshiruv hali bajarilmagan.
