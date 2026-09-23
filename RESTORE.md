# Zaxiradan tiklash

Oxirgi ish oldi zaxira: backups/finish-20260923-165542/. Unda code.zip, mustaqil haomarket.db va sha256.json bor. DB SQLite backup API bilan olindi; integrity_check o'tdi. Arxiv mahalliy konfiguratsiyani ham o'z ichiga olishi mumkin: uni ommaga tarqatmang.

1. Loyiha serverini to'xtating. Joriy kod va joriy .db/-wal/-shm fayllarini boshqa xavfsiz papkaga birga saqlang.
2. Tiklanadigan code.zip va haomarket.db SHA-256 qiymatlarini sha256.json bilan solishtiring. Vaqtinchalik shm fayli database backupning zarur qismi emas.
3. Eng xavfsiz usul: code.zip ni yangi bo'sh papkaga oching va shu zaxiradagi haomarket.db ni uning ildiziga qo'ying. Keyingi versiyaning qo'shimcha fayllari bilan aralashtirmang. Eski -wal/-shm fayllarini tiklangan mustaqil bazaga qo'shmang.
4. .env ichidagi HAO_DB_PATH va HAO_ENV_FILE tiklangan papkaga tegishli ekanini maxfiy qiymatlarni oshkor qilmasdan tekshiring. Demo seedni yoqmang.
5. Bazani faqat o'qish rejimida integrity_check qiling, keyin lokal serverni oching. Katalog, login va buyurtmalarni tekshiring. Yozuvli sinovlarni yana alohida nusxada bajaring.

Tiklash zaxiradan keyin yaratilgan yozuvlarni avtomatik birlashtirmaydi. Ishlayotgan bazani eski backup bilan bevosita bosib yozmang; joriy nusxani saqlab, kerakli vaqt nuqtasini aniq tanlang.
