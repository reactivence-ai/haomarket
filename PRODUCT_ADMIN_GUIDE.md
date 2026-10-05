# Operator: mahsulot kiritish va import

Joriy yangi variant kirishi: http://127.0.0.1:61460/kirish?next=/admin. Ushbu worktree `.audit/action-browser-20261006-012021/ADMIN_LOGIN.txt` faylidagi mavjud tegishli hisobdan foydalaning. `product_admin` — kategoriya admini; mahsulotlarni `operator` kiritadi. Mahsulot muharriri bitta sahifa; quyidagilar shu sahifaning bo‘limlari. Namuna va mashqlar faqat test bazasi uchun. Haqiqiy mahsulot ma'lumotlari va surat huquqini mahsulot egasi tasdiqlaydi.

## Bir mahsulotni kiritish

1. **Kategoriya admini — /admin/categories:** bo‘lim va “Qaysi bo‘lim ichida?”ni tanlang. Tayyor Brend/O‘lcham/Rang/Material/Hajm/Og‘irlikdan foydalaning yoki xususiyat nomini yozing. Ichki kalit avtomatik. Umumiy yoki har bir variant uchun ma’lumotni va majburiylikni belgilang. Admin Nike/42/qora qiymatlarini yozmaydi. Oddiy saqlashda izoh ixtiyoriy, audit avtomatik.
2. **Operator — /admin/products → Yangi mahsulot → Kategoriya:** admin tayyorlagan faol bo‘limni tanlang; maydonlar avtomatik ochiladi.
3. **Asosiy ma’lumotlar:** nom, tavsif, birlik, manba va Brend kabi umumiy qiymatlarni kiriting. Qoralama 1,6 soniyalik tanaffusdan so‘ng serverga saqlanadi; «Qoralama serverda saqlandi» xabarini kuting. «Qoralamani saqlash» ham mavjud. Yetishmagan majburiy qiymatlar qoralamaga to‘sqinlik qilmaydi. Aloqa xatosida oynani yopmang. Boshqa oynada tahrir bo‘lsa revision xatosi chiqadi: o‘z yozuvingizni saqlab, yangi holatni oching.
4. **Suratlar:** JPEG/PNG/WebP (8 MB gacha) yuklang. Manba/foydalanish huquqi dalilini kiriting; faqat mos va ruxsatli suratni tasdiqlang. Asosiy suratni tanlang va tartibni saqlang. Almashtirishda yangi suratni yuklang, tasdiqlab asosiy qiling; eskisining tasdig‘ini oling. Fayllar va tarix qoladi.
5. **Variantlar va narx:** boshlang‘ich variantni ham to‘ldiring. Noyob SKU, har bir variant uchun rang/o‘lcham va aniq narxni butun so‘mda kiriting. Variant nomi ixtiyoriy; qiymatlardan hosil bo‘ladi. Sotilmaydigan variantni arxivlang. Eski bazadagi asosiy narxga tayanadigan variantni tahrirlashda narxni aniq kiriting.
6. **Ko‘rib chiqish va saytga joylash:** «MXIK, soliq va savdo tekshiruvi»ni oching. Tegishli kodni rasmiy katalogdan solishtiring; kod/nom/birlik/manba va qo‘lda tekshiruv holatini qayd eting. Stavka noma’lum bo‘lsa bo‘sh qoldiring. Savdo ruxsati yoki zarur hujjatlar asosini yozing; review/blocked holati e’lon qilinmaydi. «Oldindan ko‘rish»da tavsif/surat/SKU/variant/narxni tekshiring; «Saytga chiqarish» serverdagi majburiyliklarni tekshiradi. SKU va MXIK bir xil identifikator emas; shtrix-kod har variantda alohida.
7. **Omborchi — /admin?view=warehouse:** aniq SKUga kirim va sababni kiriting. Operator qoldiqni o‘zgartirmaydi. Katalog, variant tanlovi va savatda qiymat/narx/suratni tekshiring. Sotib olish uchun mavjud qoldiq kerak.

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
