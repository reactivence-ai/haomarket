> 2026-10-13 yangilanish: [mobil checkpoint va keyingi bosqich](MOBILE_NEXT_ACCEPTANCE.md). Haqiqiy telefondagi **ko‘rinish qabul qilindi**; xarid/PWA install qabuli emas. Sun’iy19-oktabr demo muddati olib tashlandi. Panel/HTTPS demo/worker update-offline PASS; Windows OS va telefon PWA install OCHIQ. Runtime `5a87e4b`, https://haomarket.uz/; Click0/0. Quyidagi oldingi sanali natijalar tarixiy.

# PWA o'rnatish: qo'lda qabul

Holat: **OS darajasida o'rnatish hali tekshirilmagan**. Oldingi haqiqiy Edge testida offline va v5 → v6 service worker yangilanishi o'tgan. Bu o'rnatish sinovi o'rnini bosmaydi.

O'rnatish belgisi va ilovani boshqarish bo'yicha manba: [Microsoft Edge PWA qo'llanmasi](https://learn.microsoft.com/en-us/microsoft-edge/progressive-web-apps/ux). O'rnatilgan ilovalarni `edge://apps` orqali ham ko'rish mumkin.

1. Windowsda joriy Edge yoki Chrome oddiy oynasini oching (Incognito/InPrivate emas). Sinov uchun http://127.0.0.1:63472/katalog; masofadagi muhit uchun tasdiqlangan HTTPS manzil kerak. Shu qurilmadagi localhost/127.0.0.1 istisnosidan tashqari oddiy HTTP bilan qabul qilmang.
2. Sahifa yuklangach manzil satridagi o'rnatish belgisi yoki brauzer menyusidagi ilova o'rnatish amalini toping. Menyu nomi versiyaga bog'liq. Taklif bo'lmasa natijani “bloklangan” deb yozing; manifest/SW holati va brauzer versiyasini qayd eting.
3. HAO Marketni o'rnating. Ilova alohida oynada ochilsin, belgi va nom to'g'ri bo'lsin. Yoping va OS ilovalar ro'yxatidan qayta oching. Katalog, mahsulot va savat navigatsiyasini tekshiring.
4. Faqat sinov hisobida profil/buyurtma/admin sahifalariga kiring. Tarmoqni qurilma darajasida uzing (yoki sinov serverini kelishilgan tartibda to'xtating). Ilovada navigatsiya qiling: umumiy offline xabari chiqsin, shaxsiy sahifa yoki oldingi buyurtma keshlangan holda ochilmasin. DevToolsning faqat sahifa Offline emulyatsiyasi worker tarmog'ini uzmasligi mumkin.
5. DevTools Application → Cache Storage orqali HAO keshida profil/admin/buyurtma/checkout yoki shaxsiy API javoblari yo'qligini ko'ring. Natijaga shaxsiy ma'lumotli screenshot qo'shmang.
6. Yangilanish qabuli uchun alohida test originida eski worker bilan boshlang. Keshni qo'lda tozalamasdan yangi relizni ishga tushiring, barcha eski ilova/tab oynalarini yoping va qayta oching. Yangi worker faollashsin, eski HAO keshi yo'qolsin; shaxsiy kesh paydo bo'lmasin. Joriy ishda v5 → v6 dalili bor, keyingi relizlar alohida tekshiriladi.
7. Tarmoqni tiklab katalog qayta ishlashini tekshiring. Brauzer/OS versiyasi, origin, commit, eski/yangi worker nomi, o'rnatish/qayta ochish/offline/upgrade natijasi va sanani REVIEW_REPORT.md ga yozing. Har birini PASS/FAIL/bloklangan sifatida alohida belgilang.

Haqiqiy provider to'lovi yoki production yozuvi bu qabulga kerak emas.

## Telefon qabuli — hali bajarilmagan

Telefon uchun tasdiqlangan HTTPS sinov originidan foydalaning. Kompyuterning `127.0.0.1` manzili telefonda shu kompyuterni anglatmaydi. Oddiy LAN HTTP orqali install qabulini tasdiqlamang.

- Android Chrome: saytni oching, menyudan bosh ekranga qo'shish/o'rnatish amalini tanlang; ilovani yoping, bosh ekrandagi belgidan qayta oching. [Google yo'riqnomasi](https://support.google.com/chrome/answer/9658361?co=GENIE.Platform%3DAndroid&hl=en).
- iPhone Safari: Share → Add to Home Screen; mavjud bo'lsa Open as Web App ni yoqing, Add. Belgidan qayta oching. [Apple yo'riqnomasi](https://support.apple.com/guide/iphone/open-as-web-app-iphea86e5236/ios).
- Har qurilmada yuqoridagi offline, shaxsiy kesh yo'qligi, qayta online va worker upgrade bosqichlarini takrorlang. Telefon modeli/OS/brauzer versiyasi va haqiqiy natijani yozing. Desktopdagi 320/360/390 kenglik sinovi telefonning OS install testi emas.

## 2026-10-08

[PASS / TEKSHIRILMAGAN, offline/cache/upgrade dalillari](REMAINING_ACCEPTANCE_REPORT.md). Edge 154: manifest PASS, installabilityErrors=[], private cache0, v5 -> v6 PASS. OS install: TEKSHIRILMAGAN (CDP PWA.install unavailable).
