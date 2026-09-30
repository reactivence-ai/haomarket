# PWA o'rnatish: qo'lda qabul

Holat: **OS darajasida o'rnatish hali tekshirilmagan**. Oldingi haqiqiy Edge testida offline va v5 → v6 service worker yangilanishi o'tgan. Bu o'rnatish sinovi o'rnini bosmaydi.

O'rnatish belgisi va ilovani boshqarish bo'yicha manba: [Microsoft Edge PWA qo'llanmasi](https://learn.microsoft.com/en-us/microsoft-edge/progressive-web-apps/ux). O'rnatilgan ilovalarni `edge://apps` orqali ham ko'rish mumkin.

1. Windowsda joriy Edge yoki Chrome oddiy oynasini oching (Incognito/InPrivate emas). Sinov uchun http://127.0.0.1:50631/katalog; masofadagi muhit uchun tasdiqlangan HTTPS manzil kerak. Shu qurilmadagi localhost/127.0.0.1 istisnosidan tashqari oddiy HTTP bilan qabul qilmang.
2. Sahifa yuklangach manzil satridagi o'rnatish belgisi yoki brauzer menyusidagi ilova o'rnatish amalini toping. Menyu nomi versiyaga bog'liq. Taklif bo'lmasa natijani “bloklangan” deb yozing; manifest/SW holati va brauzer versiyasini qayd eting.
3. HAO Marketni o'rnating. Ilova alohida oynada ochilsin, belgi va nom to'g'ri bo'lsin. Yoping va OS ilovalar ro'yxatidan qayta oching. Katalog, mahsulot va savat navigatsiyasini tekshiring.
4. Faqat sinov hisobida profil/buyurtma/admin sahifalariga kiring. Tarmoqni qurilma darajasida uzing (yoki sinov serverini kelishilgan tartibda to'xtating). Ilovada navigatsiya qiling: umumiy offline xabari chiqsin, shaxsiy sahifa yoki oldingi buyurtma keshlangan holda ochilmasin. DevToolsning faqat sahifa Offline emulyatsiyasi worker tarmog'ini uzmasligi mumkin.
5. DevTools Application → Cache Storage orqali HAO keshida profil/admin/buyurtma/checkout yoki shaxsiy API javoblari yo'qligini ko'ring. Natijaga shaxsiy ma'lumotli screenshot qo'shmang.
6. Yangilanish qabuli uchun alohida test originida eski worker bilan boshlang. Keshni qo'lda tozalamasdan yangi relizni ishga tushiring, barcha eski ilova/tab oynalarini yoping va qayta oching. Yangi worker faollashsin, eski HAO keshi yo'qolsin; shaxsiy kesh paydo bo'lmasin. Joriy ishda v5 → v6 dalili bor, keyingi relizlar alohida tekshiriladi.
7. Tarmoqni tiklab katalog qayta ishlashini tekshiring. Brauzer/OS versiyasi, origin, commit, eski/yangi worker nomi, o'rnatish/qayta ochish/offline/upgrade natijasi va sanani REVIEW_REPORT.md ga yozing. Har birini PASS/FAIL/bloklangan sifatida alohida belgilang.

Haqiqiy provider to'lovi yoki production yozuvi bu qabulga kerak emas.
