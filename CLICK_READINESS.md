# Click: lokal protokol tayyorligi

2026-09-30: **o'chiq, real to'lovga tayyor deb belgilanmaydi**.

Rasmiy manbalar: [Click Shop tekshiruvi](https://github.com/click-llc/click-integration-php/blob/master/click/models/BasicPaymentsErrors.php), [prepare/complete javoblari](https://github.com/click-llc/click-integration-php/blob/master/click/models/BasicPaymentMethods.php). docs.click.uz ushbu tekshiruvda ochilmadi. Rasmiy namunada imzo MD5, prepare/complete maydonlari va -1/-2/-3/-4/-5/-6/-8/-9 xatolari tekshirildi. Hisoblash lokal kodda float emas, butun tiyin asosida.

`click_payments.py`: `/payments/click/prepare`, `/payments/click/complete`; server imzo, service, order/payment bog'lanishi, summa va prepare ID ni tekshiradi. Tranzaksiya takrori yangi tushum yaratmaydi. Xato callback va rezerv muddati tugashi xavfsiz bekor qilishga olib keladi; paid holatidagi to'lov ortga o'tmaydi. Brauzerning return querysi to'lovni tasdiqlamaydi. Provider amallari payment_events da actor_id=NULL, reference=click:... bilan qayd etiladi; ular inson bajargan amal sifatida yozilmaydi.

Standart holatda callback 404, checkout faqat naqd. `HAO_CLICK_ENABLED=1`, `HAO_CLICK_SERVICE_ID`, `HAO_CLICK_SECRET` callback adapterini yoqadi, lekin checkoutni yoqmaydi. Sirlar Git/jurnalga yozilmaydi. Ushbu ishda bu sozlamalar haqiqiy serverga kiritilmadi, tashqi to'lov so'rovi yuborilmadi.

Bloklangan tashqi qabul ishlari:

1. Merchant/sandbox xizmatini ulash, HTTPS callback va amaldagi Shop hujjatini merchant bilan tasdiqlash.
2. Hosted checkout/invoice boshlash, valyuta va merchant parametrlarini rasmiy joriy hujjat bilan bog'lash. Hozir bu qism taxminan yozilmagan; UI Clickni taklif qilmaydi.
3. Sandboxda prepare/complete, takror/kechikkan callback, bekor qilish, reversal va reconciliation. Pul qaytarish uchun tashqi API hali ulangan emas; naqd refund kodi Click pulini qaytarmaydi.
4. Kelajak checkout adapteri buyurtmaga reserve_expires_at muddatini tayinlashi kerak. MarketServer Click yoqilgan bo'lsa har 30 soniyada BEGIN IMMEDIATE ichida expiry sweep bajaradi; callback ham muddatni tekshiradi. O'chiq rejimda sweep yozmaydi; callback kelmasdan expiry va takror sweep lokal testdan o'tgan. Merchant qabulida TTL qiymati va kechikkan to'lov reconciliation qoidasi tasdiqlanadi.

Dalil: `python -B tools/test_click.py` — 4/4 lokal guruh; hech qanday tarmoqli to'lov sinovi emas.
