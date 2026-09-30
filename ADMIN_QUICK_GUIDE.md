# Mavjud adminlar uchun qisqa yo'riqnoma

Kirish: `/kirish?next=/admin`. Hisobingizga berilgan bo'limlar ochiladi. Mahsulot/superadmin rollari originalda hali tayinlanmagan; sinov hisobini originalga ko'chirmang. To'liq holat FINAL_STATUS.md da.

| Vazifa | Rol va qadamlar |
|---|---|
| Mahsulot | Superadmin `/admin/categories` da kategoriya/xususiyatlarni tayyorlaydi. Mahsulot administratori `/admin/products` da nom, tavsif, manba/yetkazib beruvchi, kategoriya xususiyatlari, SKU/variant/narxni kiritadi. Tayyor bo'lmaguncha arxiv; tarixli mahsulotni o'chirish o'rniga arxivlang. CSV import avval preview, keyin sabab bilan confirm; import mahsuloti arxiv/nol qoldiqda keladi. |
| Rasm | Mahsulot formasida JPEG/PNG/WebP yuklang; manba va foydalanish huquqi dalilini yozing. Mosligi/ruxsatini bilsangiz tasdiqlang, asosiy/tartibni saqlang. Almashtirishda yangi rasmni tasdiqlab asosiy qiling, eski tasdiqni oling; fayl/tarix qoladi. Demo yoki noma'lum huquqni tasdiqlamang. |
| Ombor kirimi | Omborchi `/admin?view=warehouse` da aniq SKU/variantni topadi, kirim miqdori va sababini kiritadi. Fizik qoldiq va rezerv alohida; mavjud = qoldiq − rezerv. Eskirgan forma rad etilsa sahifani yangilab holatni tekshiring. |
| Buyurtma | Operator `/admin?view=operator` da buyurtmani tekshiradi: new → confirmed → warehouse → packing → shipped → delivered. Omborchi o'z ruxsatidagi bosqichlarni bajaradi. Bekor faqat panel taklif qilgan holatlarda; jo'natish rezerv/fizik qoldiqni, bekor rezervni o'zgartiradi. |
| To'lov qaydi | Operator buyurtma tafsilotida pul haqiqatan olingandan keyin naqd qabulni sabab bilan tasdiqlaydi. Delivered avtomatik paid emas. Tugmani bosish real pulni o'tkazmaydi; bu qayd. Click callback lokal testi ham haqiqiy to'lov emas. |
| Qaytarish | Omborchi jo'natilgan/yetkazilgan buyurtma qatorida miqdor, sabab va sotuvga qaytarish yoki karantin qarorini saqlaydi. Operator haqiqiy pul qaytarilgach refund qaydini alohida qiladi. Qaytarilgan tovar avtomatik pul qaytarilganini anglatmaydi. Yetkazish haqini qaytarish siyosati biznes tasdig'ini kutadi. |
| Yetkazish | Superadmin `/admin/delivery` da hudud/usul/tarif/muddatni sozlaydi. Bo'sh tarif — sozlanmagan, 0 — ataylab bepul. Checkoutda manzil/usul tanlanib summa yangilanadi; server mahsulotlar+yetkazishni hisoblaydi. Eski buyurtma tarifi o'zgarmaydi. |
| Hisobot | `/admin/reports` da davr, nom/SKU va sotilmagan filtrini tanlang. Sotilmagan = tanlangan davrda savdosi yo'q mahsulot. Qoldiq/rezerv joriy, sotuv va qaytish davr mezoni bo'yicha; cancelled/unpaid haqiqiy tushumga kirmaydi. Moliyaviy ustunlar operator/superadminda; bu mahsulot tushumi, yetkazish alohida buyurtmada. |
| Nazorat | Superadmin `/admin/audit` da kim/qachon/nimani o'zgartirganini ko'radi va filtrlangan CSV oladi. `/admin/settings` da faqat tasdiqlangan oferta/maxfiylik/qaytarish matnlarini saqlang; kalit/parol yozmang. |

Tafsilot va namuna: PRODUCT_ADMIN_GUIDE.md, examples/product-import.csv, DELIVERY_GUIDE.md. Faqat nusxada mashq qiling. Noma'lum biznes sharti yoki tarif o'rniga taxminiy qiymat kiritmang.
