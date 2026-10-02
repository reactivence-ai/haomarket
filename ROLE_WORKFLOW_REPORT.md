# Rol va buyurtma oqimi qabuli — 2026-10-02

Boshlang'ich commit: **a6b8599**, Git toza. Ushbu taqsimot oldingi mahsulot administratori/operator yo'riqnomalaridan ustun. Mavjud hisob/rol/panel saqlangan, yangi hisob yoki rol yaratilmagan.

## Amalga oshirilgan

| Mavjud rol | Joriy vazifa / endpoint | Server chegarasi |
|---|---|---|
| product_admin — kategoriya admini | `/admin/categories`, `POST /admin/categories[/id/attributes]`; kategoriya/ichki kategoriya, xususiyat yaratish/tahrir, majburiylik va doira, arxiv | `categories.manage`; mahsulot, ombor, buyurtma va user yozuvi yo'q |
| operator | `/admin/products`, variant/media/import; `/admin?view=operator`, buyurtma tafsiloti, omborga yuborish, avvalgi ruxsatli bekor/cash/refund | `products.manage`, `orders.manage`; kategoriya va stock yozuvi yo'q; packing/shipped/delivered rad |
| warehouse | `/admin?view=warehouse`; kirim/tuzatish/qaytarish; topshiriqni o'ziga olish, qadoqlash/jo'natish/yetkazish | `warehouse.manage`; yangi yuborilmagan buyurtma tafsiloti yopiq, mahsulot/kategoriya/user yozuvi yo'q |
| superadmin | Barcha mavjud bo'limlar, `/admin/users`, `/admin/audit` | Huquq/status oldin/keyin auditlanadi, eski sessiya bekor; oxirgi faol superadmin himoyasi saqlandi |

Kategoriya tanlanganda maydonlar avtomatik yuklanadi. Yangi mahsulotda faol category_id majburiy, eski matnli yozuvlarni tahrirlash yo'li saqlangan. Kategoriya arxivi mahsulotlarni o'chirmaydi. Xususiyat tahriri faol mahsulot/variantni yaroqsiz qilsa tranzaksiya bekor qilinadi. Demo surat tasdiqlanmaydi; manba/huquq dalili talabi saqlangan.

Yagona xaridor/admin nomlari `server.py:STATUS_LABELS` da:

| Ichki status | Ko'rinadigan holat | Keyingi amal |
|---|---|---|
| new | Yangi | Operator: Omborga yuborish |
| confirmed (faqat eski yozuv) | Yangi | Operator: Omborga yuborish; tarix o'zgartirilmaydi |
| warehouse | Yig‘ilyapti | Omborchi: o'zimga olish, Qadoqlandi |
| packing | Qadoqlandi | Omborchi: Jo‘natildi |
| shipped | Jo‘natildi | Omborchi: Yetkazildi |
| delivered | Yetkazildi | Avvalgi qaytarish qoidalari |

Handoff, topshiriq va status/audit yozuvlari bitta BEGIN IMMEDIATE tranzaksiyada. Rezerv checkoutda yaratiladi; handoff uni ikkinchi marta oshirmaydi. Jo'natish stok/rezervni bir marta kamaytiradi. Bekor va qaytarish qoidalari saqlangan; to'lov alohida. `warehouse_tasks.order_id` yagona; parallel/replay/backward amallar rad etiladi. O'ziga olish mas'ul va vaqtni auditga yozadi; mas'ulga biriktirilgan ishni boshqa omborchi davom ettira olmaydi, superadmin nazorati bor. Alohida “hozir faol” kuzatuvi yaratilmagan.

Migratsiya eski warehouse/packing/shipped/delivered buyurtmalar uchun bir martalik navbat yozuvi qo'shadi; mas'ulni taxmin qilmaydi (NULL). Vaqt eski buyurtmaning updated_at qiymatidan olinadi; bu tarixiy xodim handoffini tasdiqlamaydi. Eski status, summa va tarix o'zgarmaydi.

## Avtomatik tekshirilgan

- **9/9** `python -B tools/test_role_workflow.py`, `.audit/actions-bc6c97eccebe`: GET/POST rol matritsasi, kategoriya/xususiyat/arxiv, operator mahsuloti, category_id talabi, handoff va profil nomlari, takror/parallel status, claim/legacy confirmed, rezerv xatosida rollback, role/status revocation eski sessiya, oxirgi superadmin, takroriy migratsiya.
- **24/24** moslashtirilgan `tools/test_panel_audit.py`, `.audit/actions-aa11e28d4d72`: yangi rolga ko'chirilgan gallery/import/variant, status/cash/qaytarish/replay, stock parallel, hisobot SQL, Click lokal protokoli. Hisoblar existing fixture orqali olinadi.
- **13/13** `tools/test_delivery.py`, `.audit/actions-67f7fc75efed`: handoff yangi oqimga mos, tarif/summa snapshot, qalbaki total, region/ownership, parallel checkout va Click final summa. 4 Click testi 24 testlik suite bilan takror qamrov; 46 soni noyob testlar soni deb ko'rsatilmaydi.

## Brauzerda tekshirilgan

Headless Microsoft Edge/CDP: `.audit/action-browser-20261002-140542/browser-1790932543985/result.json`, **PASS**, 17 sahifa × 320/360/390/768/1280 = **85 o'lchov**.

Mavjud kategoriya admini kategoriya va majburiy product/variant xususiyatlarini yaratdi → operator avtomatik formadan mahsulot/SKU/narx va demo-preview (tasdiqlanmagan) yukladi → omborchi kirim → xaridor checkout → operator handoff → xaridor profilida Yig‘ilyapti → omborchi o'ziga oldi/qadoqladi/jo'natdi/yetkazdi → har bosqichda xaridor profilidagi nom tekshirildi → cash/return/refund/cancel → superadmin mahsulot va handoff auditini ko'rdi.

Superadmin aynan sinovda ishlatilgan mavjud operatorni vaqtincha blokladi; saqlangan eski browser cookie/CSRF bilan POST **403** bo'ldi. Keyin mavjud hisob holati tiklandi. Rolni almashtirish orqali eski sessiyani bekor qilish ham avtomatik testdan o'tdi; brauzerda bu ikkinchi variant alohida bajarilmadi.

Birinchi browser run hisoblar ro'yxatidagi boshqa operatorni tanlagan harness xatosi tufayli revocationni tasdiqlamadi; target mavjud lokal login bilan aniq moslandi. Keyingi category lookup selektori tuzatildi. Yuqoridagi yakuniy run butun oqimdan o'tgan. Har bir endpoint/rol kombinatsiyasi brauzerda alohida bosilgan deb da'vo qilinmaydi; salbiy matritsa avtomatik tekshirildi. Ichki kategoriya/xususiyat tahriri/arxiv avtomatik dalili bor; bu run barcha kategoriya tugmalarining vizual qabuli emas.

## Ma'lumot va joriy server

Manba: `.audit/action-browser-20260930-175730/haomarket.db`; yangi ishchi nusxa: `.audit/action-browser-20261002-140542/haomarket.db`. `preservation-result.json`: manbadagi **47 mahsulot**, **91 variant**, **11 user** barcha maydonlari bilan saqlangan; **butsa 1 ta** saqlangan. User soni, rol/status/hash/salt yakunda bir xil. Asl `haomarket.db`ning 14 jadvali avvalgi fingerprint bilan teng. Manba nusxa va asl bazaga yozilmadi.

URL: **http://127.0.0.1:59305/kirish?next=/admin**. Jarayonning HAO_DB_PATH qiymati yuqoridagi yangi nusxaga tekshirildi; demo seed=0, Click=0. Lokal ADMIN_LOGIN.txt shu papkada, sirlar Git/chatga kiritilmaydi. Eski 60236 serveri ushbu yangi oqimning qabul manzili emas.

## Ochiq qolganlar

Haqiqiy assortiment va huquqli rasm, tasdiqlangan savdo/qaytarish/hudud/tarif, Click merchant/provider va outbound adapter, PWA OS install, production server va barqaror sessiya/rate-limit, HTTPS/SMTP/hosting qabuli avvalgidek ochiq. Bu bosqich ularni tugallangan deb belgilamaydi. Asl bazaga migratsiya, deploy, yangi hisob yoki parol almashtirish bajarilmagan.
