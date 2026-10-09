# Haqiqiy telefon qabuli uchun tayyorgarlik — 2026-10-08

Telefon URL: **http://192.168.19.100:63473/**

Kompyuterdan aniqlangan interfeys: Ethernet, IPv4 192.168.19.100/24, Private, Internet. Telefon kompyuter kabel bilan ulangan routerning odatiy Wi-Fi tarmog‘iga ulansin; Guest/izolyatsiyalangan tarmoq bo‘lmasin. Wi-Fi nomi aniqlanmagan: kompyuter kabeldan foydalanadi. Internetdan port ochish yoki DNS o‘zgartirish bajarilmadi.

Oldingi 63472 serveri ishlamayotgani aniqlandi. Saqlangan `.audit/action-browser-20261008-143736/haomarket.db` dan yangi nusxa yaratildi: `.audit/action-browser-20261008-160951/haomarket.db`. Mavjud hisoblar nusxalandi, yangisi yaratilmagan. Ichki server http://127.0.0.1:56514/; vaqtinchalik LAN ko‘prigi faqat 192.168.19.100:63473 da tinglaydi va 192.168.19.0/24 mijozlarini qabul qiladi. Ilova kodi, dizayn va demo suratlarning tasdiqlanish holati o‘zgarmadi.

Firewall: `HAOMarket-PhoneReview-63473`, TCP63473, Private, Ethernet, LocalAddress192.168.19.100, RemoteAddressLocalSubnet, EdgeTraversalBlock. Administrator huquqisiz urinish rad etildi; tayyorlangan tor qoida Windows administrator tasdig‘i bilan qo‘llanib, qayta o‘qib tekshirildi. Boshqa firewall qoidalari o‘zgartirilmadi.

**Tayyorgarlik PASS:** LAN URL kompyuterdan HTTP200; 24 ta sahifa resursi HTTP200; runtime baza aynan yangi nusxa; Click0/0. Yangi nusxaning sessiondan boshqa barcha jadvallari manbaga teng. Asl baza/rasmlar/hisoblar tahrirlanmagan. Oldingi funksional testlar takrorlanmadi. Dalil: yangi fixture ichidagi `phone-check.json`, `phone-run.json`.

**Telefon sinovi TEKSHIRILMAGAN:**

1. Telefon va kompyuterni bir router tarmog‘ida qoldiring; kompyuter uxlamasin. Telefonda yuqoridagi HTTP URLni oching.
2. Bosh sahifa, banner fotosi, kategoriya va mahsulot rasmlari chiqishini ko‘ring.
3. Kamida 15–20 soniya tegmasdan kutib, banner/kategoriya aylanishini ko‘ring; qo‘lda surib, aylanish qaytishini tekshiring. Telefonning reduced-motion sozlamasi harakatni cheklashi mumkin.
4. Natijani telefon modeli, OS/brauzer va skrinshot bilan qayd eting. Sahifa ochilmasa, Guest Wi-Fi/client isolation, VPN, kompyuterning uyqusi yoki IP almashganini tekshiring; firewallni o‘chirmang.

**PWA cheklovi:** bu LAN manzil HTTP, telefondagi localhost emas. Secure context talab qiladigan service worker/offline va to‘liq PWA install qabuli shu manzilda tasdiqlanmaydi. Keyingi qurilma PWA qabuli uchun telefon ishonadigan HTTPS sinov origin kerak. Bosh ekranga oddiy yorliq qo‘shilishi PWA install PASS degani emas.

**To‘xtatish:** Administrator PowerShell oynasida quyidagini bajaring. Skript faqat qayd etilgan jarayonlarni (server bazasini ham tekshirib) to‘xtatadi va o‘zi qo‘shgan firewall qoidasini olib tashlaydi; baza va suratlar saqlanadi. Hozir skript bajarilmadi — telefon sinovi uchun server ochiq.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\AORUS\OneDrive\Desktop\Haomarket\.audit\final-work\.audit\action-browser-20261008-160951\Stop-PhoneReview.ps1"
```

IP DHCP orqali o‘zgarsa yoki kompyuter qayta ishga tushsa bu URL qayta tekshirilishi kerak. LAN server production xizmat emas.
