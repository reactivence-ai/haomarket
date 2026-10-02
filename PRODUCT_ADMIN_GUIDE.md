# Operator: mahsulot kiritish va import

Joriy sinov kirish: http://127.0.0.1:59305/kirish?next=/admin. `.audit/action-browser-20261002-140542/ADMIN_LOGIN.txt` dagi mavjud tegishli hisobdan foydalaning. `product_admin` — kategoriya admini; mahsulotlarni `operator` kiritadi. Namuna va mashqlar faqat test bazasi uchun. Haqiqiy mahsulot ma'lumotlari va surat huquqini mahsulot egasi tasdiqlaydi.

## Bir mahsulotni kiritish

1. **Kategoriya admini (`product_admin`) yoki superadmin — /admin/categories:** kategoriya/ichki kategoriya yarating yoki tahrirlang. Xususiyatning kaliti, nomi, turi (matn/son/tanlov), product yoki variant doirasi, majburiyligini belgilang. Xususiyat ostidagi tahrirlash formasidan foydalaning. Arxivlash bog'langan mahsulotlarni o'chirmaydi. Operator bu sxemani o'zgartirmaydi.
2. **Operator — /admin/products:** yangi mahsulotni ochib faol kategoriyani tanlang; maydonlar avtomatik yuklanadi. Nom, tavsif, brend, birlik, manba/yetkazib beruvchi, narx va kategoriya xususiyatlarini kiriting. Yangi mahsulotda erkin kategoriya matni qabul qilinmaydi; eski yozuvlar saqlanadi. Tayyor bo'lmaguncha arxivda saqlang.
3. **Variantlar / SKU:** takrorlanmaydigan SKU, tushunarli variant nomi va majburiy xususiyatlarni to'ldiring. Narx butun so'mda; bo'sh variant narxi asosiy narxni oladi. Boshlang'ich variantni ham tekshiring: majburiy atributlari to'ldirilmaguncha arxivda qolishi mumkin. Sotilmaydigan variantni arxivlang.
4. **Suratlar:** JPEG/PNG/WebP (8 MB gacha) yuklang. Yuklash avtomatik tasdiqlamaydi. Moslik va foydalanish huquqi daliliga manba yoki hujjat havolasi/raqamini kiriting. Surat aynan mahsulotga mos va foydalanishga ruxsatli bo'lgandagina katakni belgilang. Sababni yozib saqlang.
5. **Asosiy/tartib/almashtirish:** kerakli tasdiqlangan suratda “Asosiy rasm qilib tanlash”ni belgilang va saqlang. Kartada “Asosiy rasm” holati chiqadi. Kichik tartib raqami oldin, teng raqamda oldin yuklangan surat keladi. Almashtirish uchun yangi suratni yuklab tasdiqlang va asosiy qiling, eski surat kerak bo'lmasa uning tasdig'ini oling. Eski fayl va manba qaydi saqlanadi. Dalil yangilanishi auditga yoziladi; tasdiq olinishi oldingi auditni o'chirmaydi.
6. **Omborchi — /admin?view=warehouse:** nom/SKU bilan variantni toping. Kirim miqdori va sababini yozing. Fizik qoldiq va rezervni solishtiring. Operator kirim vakolatiga ega emas.
7. **Operator:** tayyor mahsulot va sotiladigan variantni faol qiling. **Xaridor ko'rinishi:** katalog, mahsulot sahifasi va savatda nom, variant, narx, asosiy rasm va mavjud miqdor mosligini tekshiring. Surat tasdiqlanmasa neytral belgi chiqishi to'g'ri holat.

Demo yoki huquqi noma'lum suratni tasdiqlamang. Sinovdagi sintetik suratlar haqiqiy mahsulot kontenti emas.

## CSV import

Namuna: [examples/product-import.csv](examples/product-import.csv). UTF-8, vergul ajratgich, aynan 10 ustun:

`name,category_id,sku,price,brand,unit,source,description,attributes,variant_attributes`

- `CATEGORY_ID` ni test bazasidagi faol kategoriya raqamiga almashtiring; u ataylab tayyor biznes IDsi sifatida berilmagan.
- Namuna kategoriyasida product doirasida `material` (choice: Canvas,Paper), variant doirasida `capacity` (number) bo'lishi kerak. Haqiqiy importda o'z kategoriyangiz kalitlari/qiymatlarini ishlating. Xususiyatsiz kategoriyada ikkala JSON `{}` bo'ladi.
- `price` butun so'm, kamida 1; namuna 18000 faqat sinov qiymati. SKU 1–64 belgi: harf, raqam, `_`, `-`, `.`; bazada va shu import ichida takrorlanmasin.
- JSON ichidagi qo'shtirnoq CSVda ikki marta yoziladi. Excel ishlatilsa UTF-8 va vergul ajratgichini saqlang; ortiqcha ustun/sarlavha qo'shmang. BOM yoki nuqtali vergul chiqsa matn muharririda to'g'rilang.
- `/admin/import` da CSV matnini joylang, **Tekshirish va oldindan ko'rish**ni bosing. 200 qatorgacha, 100 KB gacha. Xatoni tuzatib yana tekshiring; so'ng sabab bilan tasdiqlang.
- Har qator **yangi mahsulot va bitta variant** yaratadi; mavjud mahsulotni yangilamaydi va bir xil nomlarni bitta mahsulotga birlashtirmaydi. Qo'shimcha variantlarni mahsulot formasida yarating.
- Import natijasi arxivda va nol qoldiqda bo'ladi. Surat va stok CSV orqali kiritilmaydi: yuqoridagi 4–7 qadamlarni bajaring. Bir SKU bilan qayta import xato beradi.

## Biznes matnlari

Superadmin `/admin/delivery` da funksional hudud/usul/tarif/muddatni sozlaydi; checkout yakuniy summani serverda hisoblaydi (DELIVERY_GUIDE.md). `/admin/settings` dagi yetkazish matni qo'shimcha izoh; Oferta, Maxfiylik va Qaytarish qoidalari shu yerda qoladi. Noma'lum tarifni nol/bepul deb yozmang. Tasdiqlanishi kerak bo'lgan ma'lumotlar BUSINESS_REQUIREMENTS.md da.
