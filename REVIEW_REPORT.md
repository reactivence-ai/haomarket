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
