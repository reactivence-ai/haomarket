# Tasdiqlanishi kerak bo'lgan biznes ma'lumotlari

2dad858 dan keyingi tekshiruv: `/admin/settings` ning yetkazish maydoni hudud, narx va muddatni erkin matnda qabul qiladi; sintetik qiymatning checkoutda chiqishi brauzerda tekshirildi. Oferta va qaytarish matnlari ham saqlanib tegishli sahifalarda chiqdi. Bu alohida hudud/tarif jadvali yoki checkout summasini hisoblaydigan modul emas. Maydon yonida bu chegara tushuntirilgan. PRODUCT_ADMIN_GUIDE.md da foydalanish tartibi bor.

Qiymatlar taxmin qilinmadi. Mavjud superadmin `/admin/settings` orqali katalog e'loni, yetkazish e'loni, oferta, maxfiylik va qaytarish matnlarini versiya nazorati va audit bilan saqlaydi. Bo'sh siyosat e'lon qilinmaydi. Bu avtomatik yetkazish narxini hisoblaydigan modul emas.

Biznes egasidan kerak:
- Yetkazish hududlari, xizmat ko'rsatilmaydigan manzillar, tarif/chegaralar, bepul yetkazish sharti, muddatlar va ish kunlari.
- Sotuvchi yuridik rekvizitlari, tasdiqlangan oferta, to'lov/bekor qilish/qaytarish muddatlari va xarajatlari.
- Shaxsiy ma'lumotlar maqsadi, saqlash muddati, murojaat tartibi va tasdiqlangan maxfiylik matni.
- Mahsulotga mos haqiqiy suratlar va ulardan foydalanish huquqi dalili; admin upload/tasdiq jarayoni tayyor.
- Click merchant/sandbox rekvizitlari va protokol qabuli, rezerv TTL va kechikkan to'lov/pul qaytarish tartibi (CLICK_READINESS.md).

Audit nusxasidagi sintetik matnlar biznes qoidasi emas. Asl bazaga va asosiy sinov nusxasiga ular ko'chirilmagan. Qiymatlar kelgach matnlar admin orqali kiritiladi; hisoblanadigan tarif qoidasi alohida nusxada test bilan ishlab chiqiladi.
