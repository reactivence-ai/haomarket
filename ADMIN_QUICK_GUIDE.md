# Mavjud adminlar uchun qisqa yo'riqnoma

**2026-10-06 yangilanish:** yangi sinov varianti http://127.0.0.1:61460/kirish?next=/admin, `final-catalog-20261006` tarmog‘ida. Mahsulot muharriri endi **bitta sahifa**; pastdagi bo‘limlar ketma-ket sahifalar emas. Qoralama avtomatik saqlanadi; surat va variant o‘z tugmasi orqali saqlanadi. MXIK/SKU/shtrix-kod alohida, savdoga ruxsat dalili publicationda tekshiriladi. Ro‘yxatdagi belgilangan mahsulotlar oldindan ko‘rish va sabab bilan arxivlanadi.

**Omborga yuborish:** operator mavjud **mas’ul omborchini tanlaydi**. Omborchi faqat o‘ziga biriktirilgan buyurtmani ko‘radi. Eski biriktirilmagan buyurtmani superadmin mavjud ombor panelida sabab bilan biriktiradi; mas’ulni o‘zgartirish ham shu yerda auditlanadi. Eski «navbatdan o‘zimga olish» yo‘riqnomasi endi amal qilmaydi.

Kategoriya admini kiyim/elektronika/oziq-ovqat/kosmetika/o‘yinchoq/uy-ro‘zg‘or blankalaridan yetishmayotgan maydonlarni qo‘shishi mumkin. Blankalar haqiqiy mahsulot qiymati yoki huquqiy tasdiq yaratmaydi. Superadmin `/admin/settings` da sotuvchi rekvizitlari va kafolat matnini ham kiritadi. Fiskal xizmat sozlanmagan.

2026-10-02: yangi taqsimot oldingi yo'riqnomalardan ustun. Kirish: `/kirish?next=/admin`. Mavjud `product_admin` endi **kategoriya administratori**, `operator` mahsulot va buyurtmalarni boshqaradi. Hisob/rol yaratilmagan va parollar almashtirilmagan. Sinov hisobini originalga ko'chirmang.

| Vazifa | Rol va qadamlar |
|---|---|
| Kategoriya | Kategoriya administratori yoki superadmin `/admin/categories` da kategoriya/ichki kategoriya, mahsulot va variant xususiyatlarini yaratadi/tahrirlaydi, majburiylikni belgilaydi. Arxivlash mahsulotlarni o'chirmaydi. Sotuvdagi mahsulotlarga mos kelmaydigan sxema o'zgarishi rad etiladi. |
| Mahsulot | Operator `/admin/products` da: kategoriya, asosiy ma'lumotlar, suratlar, variantlar va narx, saytga joylash. Yangi karta qoralama. Brend/42/qora qiymatlarini operator kiritadi. Qadamlar PRODUCT_ADMIN_GUIDE.md da. Oddiy katalog izohi ixtiyoriy, audit avtomatik; bekor qilish, huquq va qoldiq tuzatishda izoh zarur. |
| Rasm | Mahsulot formasida JPEG/PNG/WebP yuklang; manba va foydalanish huquqi dalilini yozing. Mosligi/ruxsatini bilsangiz tasdiqlang, asosiy/tartibni saqlang. Almashtirishda yangi rasmni tasdiqlab asosiy qiling, eski tasdiqni oling; fayl/tarix qoladi. Demo yoki noma'lum huquqni tasdiqlamang. |
| Ombor kirimi | Omborchi `/admin?view=warehouse` da aniq SKU/variantni topadi, kirim miqdori va sababini kiritadi. Fizik qoldiq va rezerv alohida; mavjud = qoldiq − rezerv. Eskirgan forma rad etilsa sahifani yangilab holatni tekshiring. |
| Buyurtma | Operator `/admin?view=operator` da tarkib, SKU, miqdor, manzil va to'lovni tekshiradi; mas'ul omborchini tanlab yuboradi. Xaridorda Yangi -> Yig'ilyapti. Faqat biriktirilgan omborchi Qadoqlandi -> Jo'natildi -> Yetkazildi bosqichlarini bajaradi. Superadmin eski topshiriqni sabab bilan biriktiradi. Bekor qilish va qaytarish alohida. |
| To'lov qaydi | Operator buyurtma tafsilotida pul haqiqatan olingandan keyin naqd qabulni sabab bilan tasdiqlaydi. Delivered avtomatik paid emas. Tugmani bosish real pulni o'tkazmaydi; bu qayd. Click callback lokal testi ham haqiqiy to'lov emas. |
| Qaytarish | Omborchi jo'natilgan/yetkazilgan buyurtma qatorida miqdor, sabab va sotuvga qaytarish yoki karantin qarorini saqlaydi. Operator haqiqiy pul qaytarilgach refund qaydini alohida qiladi. Qaytarilgan tovar avtomatik pul qaytarilganini anglatmaydi. Yetkazish haqini qaytarish siyosati biznes tasdig'ini kutadi. |
| Yetkazish | Superadmin `/admin/delivery` da hudud/usul/tarif/muddatni sozlaydi. Bo'sh tarif — sozlanmagan, 0 — ataylab bepul. Checkoutda manzil/usul tanlanib summa yangilanadi; server mahsulotlar+yetkazishni hisoblaydi. Eski buyurtma tarifi o'zgarmaydi. |
| Hisobot | `/admin/reports` da davr, nom/SKU va sotilmagan filtrini tanlang. Sotilmagan = tanlangan davrda savdosi yo'q mahsulot. Qoldiq/rezerv joriy, sotuv va qaytish davr mezoni bo'yicha; cancelled/unpaid haqiqiy tushumga kirmaydi. Moliyaviy ustunlar operator/superadminda; bu mahsulot tushumi, yetkazish alohida buyurtmada. |
| Nazorat | Superadmin barcha buyurtma/mahsulot/omborni, topshiriqdagi biriktirilgan mas'ulni va `/admin/audit` orqali kim/qachon/nimani o'zgartirganini ko'radi. `/admin/users` da mavjud xodim rolini yoki holatini o'zgartiring: oldin/keyin auditlanadi, eski sessiya bekor bo'ladi. Oxirgi faol superadmin himoyalangan. “Hozir faol” kuzatuvi yo'q; topshiriq va amallar tarixi ko'rsatiladi. |

Tafsilot va namuna: PRODUCT_ADMIN_GUIDE.md, examples/product-import.csv, DELIVERY_GUIDE.md. Faqat nusxada mashq qiling. Noma'lum biznes sharti yoki tarif o'rniga taxminiy qiymat kiritmang.
# 2026-10-08 qo‘shimcha: xususiyat, surat va hisobot

- Admin xususiyatda **Bir nechta javob tanlash** turini tanlashi, javoblarni vergul bilan yozishi va ixtiyoriy birlikni (kg/ml/cm) belgilashi mumkin. Quyi kategoriya maydonlarni meros oladi. Mahsulotning haqiqiy javoblarini operator kiritadi.
- Operator kompyuterda Ctrl/Cmd bilan bir nechta javob tanlaydi; telefonda brauzerning tanlov oynasidan foydalanadi. Qoralama qayta ochilganda tanlovlar saqlanadi. Kategoriya eski qiymatlarga mos bo‘lmasa, saqlash rad etiladi; eski kartochka buzilmaydi.
- Variantdagi takroriy SKU xatosi shu formaning o‘zida chiqadi. SKU ichki kod; shtrix-kod va MXIK alohida, noma’lum bo‘lsa bo‘sh qoldiriladi.
- Suratni almashtirish tasdiqni bekor qiladi. **Galereyadan olib tashlash** faqat qoralama/arxiv kartochkada bor; eski fayl va audit saqlanadi. Saytdagi mahsulotni avval qoralamaga/arxivga o‘tkazing. Namuna suratini tasdiqlangan haqiqiy SKU fotosi deb belgilamang.
- Hisobotdagi kategoriya va mahsulot filtri ikkala jamlanmaga ta’sir qiladi. Mas’ul omborchi filtri faqat buyurtma/to‘lov bo‘limiga tegishli. Mahsulot qoldig‘i umumiy va joriy; sana uni tarixiy qoldiqqa aylantirmaydi. Yuqoridagi buyurtma summasi yetkazish haqini o‘z ichiga oladi; pastdagi mahsulot summasi olmaydi. Qaytarilgan tovar va amalda qaytarilgan pul alohida.
