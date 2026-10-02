# HAO Market ? joriy holat

Joriy yagona holat: [FINAL_STATUS.md](FINAL_STATUS.md).

2026-10-02: rol/oqim moslashtirildi. product_admin — kategoriya, operator — mahsulot/yangi buyurtma, warehouse — yig'ishdan yetkazishgacha. Joriy server http://127.0.0.1:59305; nusxa `.audit/action-browser-20261002-140542/haomarket.db`. Dalil: ROLE_WORKFLOW_REPORT.md. Quyidagi eski URL/rollar tarixiydir.

Kechki yangilanish: 4282d21 / f6766c8 — TLS SMTP adapteri, email origin tuzatishi, 6 test; Edge yetkazishli to'liq oqim va 85 viewport; yangi original nusxada DB/media/env/settings restore hamda 40 read-only Edge o'lchovi PASS. Originalga yozilmadi. Joriy sinov URLlari, tashqi bloklar va ertangi qadamlar FINAL_STATUS.md da; DEPLOYMENT_READINESS.md production cheklovlarini ochiq ko'rsatadi.

2026-09-30, funksional baseline 5c9e84c. Mahsulot/admin/ombor/to‘lov qaydi/hisobot va funksional yetkazish mavjud; sinov dalillari FINAL_STATUS.md da commitlar bo‘yicha ajratilgan. Click o‘chiq, haqiqiy provider qabuli va PWA OS install bajarilmagan.

Asl bazadan yangi nusxada backup, ikki marta migratsiya, committed koddan server, tiklash va qayta migratsiya o‘tdi. Mavjud operator/omborchi bilan HTTP login/sahifalar faqat alohida nusxada vaqtinchalik parol yordamida tekshirildi. Original parollar o‘zgarmadi; asl parol bilan login va manbada mavjud bo‘lmagan superadmin/product_admin qabuli ochiq.

- Reja: IMPLEMENTATION_PLAN.md.
- Bajarish dalillari: REVIEW_REPORT.md.
- Ishga tushirish/tiklash: MIGRATION_RUNBOOK.md.
- Admin yo‘riqnomasi: ADMIN_QUICK_GUIDE.md.
- Biznesdan kerakli yagona ro‘yxat: FINAL_STATUS.md ? Tashqi ma’lumot kutilayotgan.

Oldingi P0/P1/F va admin auditlar tarixiy. Ularning ayrim “tarif yo‘q” yoki “brauzer tekshirilmagan” jumlalarini joriy holat sifatida ishlatmang. Asl bazaga migratsiya, production deploy yoki review hisoblarini ko‘chirish bajarilmagan.
