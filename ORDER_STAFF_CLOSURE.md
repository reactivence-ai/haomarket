# Buyurtma va xodimlar jarayoni — 2026-10-10

Boshlang‘ich commit2261a53. Foydalanuvchi **hozirgi mobil ko‘rinishni ma’qulladi**. Bu vizual qabul qaydi; barcha jismoniy telefon funksiyalari yoki PWA o‘rnatilishi PASS degani emas. Bosh sahifa, banner, kartalar, menyu va HAO + MARKET saqlanadi.

## Bandma-band holat

| Kelishilgan band | Holat | Dalil |
|---|---|---|
| Yangi buyurtma operator panelida | Oldindan ishlagan | `admin_workflow.workflow` buyurtmalarni yangidan eskiga chiqaradi; oldingi nusxadagi #37–40 brauzer oqimlari. |
| Tarkib, variant, miqdor va manzilni ko‘rish | Oldindan ishlagan | Paneldagi `packing_list` snapshot nom/SKU/variant/miqdor va `delivery.order_summary`; tafsilotda manzil, to‘lov va tarix. |
| Aniq omborchiga yuborish | Oldindan ishlagan | Mavjud panelda mas’ul omborchi tanlovi va “Omborga yuborish”. #40 DBda assigned_by10 → assigned_to11; bitta `warehouse.handoff` auditi. |
| Xaridorda darhol “Yig‘ilyapti” | Oldindan ishlagan | Handoff transaction statusni warehouse qiladi; yagona STATUS_LABELS. Oldingi real brauzer profil tekshiruvi va saqlangan holat tarixi. |
| Omborchi faqat biriktirilgan buyurtmani yuritishi | Oldindan ishlagan | Panel assigned_to bilan filtrlanadi; `change_order_status` boshqa omborchini serverda rad etadi. #40 packing/shipped/delivered actor11. Oldingi rol/assignment regressiyalari va brauzer dalili saqlangan. |
| Qadoqlash → jo‘natish → yetkazish | Oldindan ishlagan | #40 DB tarixi: new → warehouse → packing → shipped → delivered. Xaridor brauzeridagi tarix: Yetkazildi → Jo‘natildi → Qadoqlandi → Yig‘ilyapti → Yangi. |
| Joriy holat va keyingi amal tushunarli | Oldindan ishlagan | Panelda alohida Yetkazish/To‘lov, faqat ruxsatli keyingi holatlar; tafsilotda Joriy holat. Yig‘ish ma’lumotlari panelning o‘zida, har bosqichda manzil/tarkibni qayta kiritish talab qilinmaydi. Oddiy status izohi ixtiyoriy; bekor qilish sababi majburiy. |
| Superadmin kim/qachon/nima qilganini ko‘rishi | Oldindan ishlagan | `/admin/audit`; #40 uchun4 status auditi va1 handoff, barchasida actor_id/created_at. Oldingi Edge audit sahifasi qabuli. |
| Yetkazish va pul tasdig‘i alohida | Oldindan ishlagan | #39/#40 yetkazilganda cash_on_delivery/event0; keyin operator alohida naqd tasdiq. Shu qabulda qayta pul/to‘lov sinovi qilinmadi. |
| Rezerv, qoldiq, bekor va takroriy amallar | Oldindan ishlagan | BEGIN IMMEDIATE, ruxsatli oldingi status, yagona task, shartli qoldiq update. Oldingi replay/parallel/rollback/return testlari; yetkazish o‘zi paid qilmaydi. |
| Mobil ko‘rinish qabuli | Hozir qayd etildi | Foydalanuvchining ushbu topshiriqdagi aniq ma’qullashi. Dizayn kodi o‘zgarmadi. |

**Hozir tuzatilgan dastur xatosi: yo‘q.** Ushbu kelishilgan buyurtma oqimida qayta yaratish yoki yangi panel talab qiladigan ochiq funksiya topilmadi. Mavjud jarayonni o‘zgartirish va oldingi testlarni sababsiz takrorlash bajarilmadi.

Ichki nomlar: new/legacy confirmed=Yangi; warehouse=Yig‘ilyapti; packing=Qadoqlandi; shipped=Jo‘natildi; delivered=Yetkazildi. Legacy tarix qayta yozilmaydi. Bekor va qaytarish alohida himoyalari saqlanadi.

## Hozir tekshirilgan dalillar

- FINAL_STATUS, IMPLEMENTATION_PLAN, ROLE_WORKFLOW_REPORT, STAGES_REPORT, REMAINING_ACCEPTANCE_REPORT va DEPLOYMENT_READINESS o‘qildi; tarixiy ochiq bandlar yo‘qotilmadi.
- 0360e42 qabul commitiga nisbatan `allowed_order_actions`, `change_order_status`, `serve_order`, `profile_sections`, `current_user` funksiyalari AST bo‘yicha bir xil. `admin_workflow.py` to‘liq bir xil. Keyingi o‘zgarishlar mahsulot/media/dizayn bilan bog‘liq, buyurtma oqimi qayta yozilmagan.
- `.audit/action-browser-20261008-143736/browser-1791452796193/result.json`: passed=true,36 ekran; `browser-1791452630902`: sessiya huquqlari passed=true,6 ekran; `browser-1791453586249`: yakuniy tarix/hisobot passed=true,12 ekran, report_db_equal=true.
- O‘sha nusxa DBsi **read-only** ochildi: #40 uchun5 tarix yozuvi, operator10/omborchi11, biriktirish va audit soni yuqoridagi dalilga teng. Foydalanuvchi ismlari, kontakt va sirlar hisobotga chiqarilmadi.
- LAN bosh sahifa HTTP200; operator/ombor/audit sahifalari anonim so‘rovni login sahifasiga yo‘naltirdi. Bu yangi autentifikatsiyalangan brauzer qabuli deb belgilanmaydi.
- **Bu safar yangi brauzer oqimi yoki regressiya suite’i bajarilmadi:** tegishli o‘zgargan kod yoki ochiq oqim xatosi topilmadi. Yangi buyurtma/mahsulot/hisob/rol yaratilmagan. Baza, rasm, Click sozlamalari o‘zgarmagan; restart kerak bo‘lmadi.

Oldingi amaliy dalillar: [buyurtma/ombor](STAGES_REPORT.md), [to‘lov, tarix, sessiya va audit](REMAINING_ACCEPTANCE_REPORT.md), [saqlangan desktop/mobil ekranlar](REMAINING_ACCEPTANCE_GALLERY.html). Ulardagi63472/55600 URLlar tarixiy; joriy URLlar quyida.

## Hali ochiq va keyingi band

1. **Keyingi bajarilmagan texnik band:** alohida staging muhitida production server adapteri hamda restart/ko‘p jarayonda barqaror sessiya va rate-limit saqlash; keyin HTTPS/proxy/cookie/SMTP qabuli. [DEPLOYMENT_READINESS.md](DEPLOYMENT_READINESS.md). Bu bosqichda uni boshlamadik; lokal xotiradagi sessiya productionga tayyor deb belgilanmaydi.
2. PWAni OS darajasida o‘rnatish/qayta ochish va haqiqiy telefonning funksional qabuli. Mobil ko‘rinish ma’qullandi, bu ikki texnik qabulni avtomatik yopmaydi.
3. Noldan katta yetkazish haqini qaytarish siyosati va uning qabul sinovi: biznes qarori kutilmoqda. Tasdiqlangan hudud/tarif/muddat, savdo/qaytarish shartlari ham ochiq.
4. #23/#225 va boshqa haqiqiy assortiment materiallari: [yagona ro‘yxat](CATALOG_MISSING_MATERIALS.md). Hech narsa taxminan to‘ldirilmadi.
5. Click/fiskal provider qabuli tanaffusda; Click yoqilmadi.

## Amaldagi tekshirish URLlari

- http://192.168.19.100:63473/
- http://192.168.19.100:63473/kirish?next=/admin
- http://192.168.19.100:63473/admin?view=operator
- http://192.168.19.100:63473/admin?view=warehouse
- http://192.168.19.100:63473/admin/audit

Mavjud tegishli hisob bilan kiriladi. Yangi yozuvli sinov kerak bo‘lsa namoyish bazasida emas, alohida nusxada bajariladi.
