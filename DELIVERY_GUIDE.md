# Yetkazish boshqaruvi va checkout

## Admin

Mavjud superadmin `/admin/delivery` sahifasidan foydalanadi (`users.manage`). Boshqa rollar tarifni o'zgartira olmaydi. Har saqlashda sabab, mas'ul, vaqt va oldin/keyin auditga yoziladi. Parallel tahrirda eski revision rad etiladi.

1. **Hudud** yarating. Nomi saqlangan manzilning `region` maydoniga mos bo'lsin; bosh/oxir bo'shliq va harf registri e'tiborga olinmaydi. Tuman yoki koordinata bo'yicha avtomatik aniqlash yo'q. Yangi manzilda xaridor hududni ro'yxatdan tanlaydi va to'liq ko'cha/uy manzilini yozadi.
2. **Usul** yarating: hudud, nom, butun so'mdagi tarif, taxminiy muddat va faol/arxiv holati. Bir hududda bir nechta usul bo'lishi mumkin. Har usul bir hududga tegishli; boshqa hududga alohida tarif yozuvi yaratiladi.
3. Tarif bo'sh bo'lsa usul sotuvga tayyor emas va checkoutda taklif qilinmaydi. **0 faqat ataylab bepul tarif**. Manfiy/kasr tarif rad etiladi. Tarif berilganda muddat ham kerak. Haqiqiy narx yoki muddat taxmin qilinmaydi.
4. Hudud/usulni arxivlash yangi checkoutdan olib tashlaydi; tarixiy buyurtmalarni o'zgartirmaydi. Hudud nomini o'zgartirish saqlangan eski manzillarga moslikni o'zgartirishi mumkin; haqiqiy yozuvlarni oldin tekshiring.

## Xaridor va operator

1. Checkoutda saqlangan manzilni yoki yangi manzil va hududni tanlang. **Usullar va summani yangilash**ni bosing.
2. Server shu hududga mos faol va tarifi/muddati sozlangan usullarni ko'rsatadi. Usulni tanlab yana summani yangilang. Mahsulotlar summasi, yetkazish haqi va yakuniy summa alohida ko'rinadi.
3. Yakuniy summani tekshirib **Buyurtmani tasdiqlash**ni bosing. Hisob 30 daqiqa amal qiladi. Manzil, savat yoki tarif o'zgarsa server qayta tasdiqlashni talab qiladi. Qo'llanmaydigan hudud yoki sozlanmagan tarifda buyurtma yaratilmaydi.
4. Operator buyurtma tafsilotida saqlangan hudud/usul/muddat, mahsulotlar summasi, yetkazish haqi, yakuniy summa va manzilni ko'radi; mavjud buyurtmalar panelidan statusni o'zgartiradi.

Server mijoz yuborgan `total` yoki `delivery_fee` ga ishonmaydi. To'lov yozuvi va Click callbacki yakuniy summaga teng bo'lishi shart. Click merchant sozlamalarisiz o'chiq, checkout hozir ham faqat naqd.

Eski buyurtmalarning jami o'zgarishsiz. Ularda yetkazish oldin alohida saqlanmagan bo'lsa yangi maydonlar NULL qoladi va bu operatorga tushuntiriladi. Mahsulot/variant hisobotlari mahsulot tushumini ko'rsatadi; yetkazish haqi mahsulot dona/narxiga aralashtirilmaydi. Yetkazish haqini qaytarish bo'yicha yangi biznes qoida taxminan qo'shilmagan.

## Sinov va haqiqiy sozlash

Sun'iy tarifli alohida server: http://127.0.0.1:49654/kirish?next=/admin/delivery. Mavjud hisoblar `.audit/action-browser-20260930-171029/ADMIN_LOGIN.txt` va `LOGIN.txt` da; qiymatlarini Gitga qo'shmang.

Asosiy sinov serveri http://127.0.0.1:50631 yangi kod bilan ishlaydi, unda hali haqiqiy tarif yo'q. Shuning uchun sozlanmaguncha checkout yakunlanmaydi — bepul tarif avtomatik yaratilmaydi. Asl baza migratsiya qilinmadi. Haqiqiy ishga tushirish uchun tasdiqlangan hudud nomlari, usullar, tariflar va muddatlar kerak.
