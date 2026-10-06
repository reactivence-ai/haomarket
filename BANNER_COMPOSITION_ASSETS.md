# Banner kompozitsiyalari — faqat sinov nusxasi

2026-10-06. Vosita: built-in `image_gen.imagegen`. Mavjud litsenziyali namuna fotosuratlaridan alohida desktop va mobil **AI tahrirlangan kompozitsiyalar** yaratildi. Bu haqiqiy sotilayotgan SKU fotosini tasdiqlash emas; generativ tahrir mayda detallarni o‘zgartirishi mumkin. Mahsulot galereyasidagi original fayllar almashtirilmadi. 239 uchun ikkinchi haqiqiy rakurs topilgan deb hisoblanmaydi.

Fayllar: `assets/products/uploads/hero-compose-{ID}-desktop-v1.png` va `hero-compose-{ID}-mobile-v1.png`, IDlar 242, 241, 240, 239, 238. PNGlar lokal saqlanadi; uploads va DBga bog‘langan `presentation.json` Gitdan chiqarilgan.

| ID | Asos bo‘lgan namuna va muallif | Kompozitsiya litsenziyasi |
|---|---|---|
| 242 | [Spruehflasche 01 (fcm)](https://commons.wikimedia.org/wiki/File:Spruehflasche_01_(fcm).jpg), Frank C. Müller | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 241 | [Czech Glass Perfume Bottle-1](https://commons.wikimedia.org/wiki/File:Czech_Glass_Perfume_Bottle-1.jpg), Tangerineduel | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 240 | [Toy blocks - Snap 2532](https://commons.wikimedia.org/wiki/File:Toy_blocks_-_Snap_2532.JPG), Rameshng | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| 239 | [Pot (IMG 0264)](https://commons.wikimedia.org/wiki/File:Pot_(IMG_0264).jpg), Matti Blume | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 238 | [Logitech Z130-8049](https://commons.wikimedia.org/wiki/File:Logitech_Z130-8049.jpg), Raimond Spekking | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

O‘zgartirishlar: AI orqali fon va kompozitsiya qayta tuzildi; obyekt keng kadrning o‘ng tomoniga yoki mobil kadrning yuqorisiga joylashtirildi. Mualliflar bu tahrirni yoki HAO Marketni tasdiqlagan degan ma’no yo‘q. Dastlabki foto manbalari tekshiruvi [PHOTO_SOURCES.md](PHOTO_SOURCES.md) da saqlangan.

## Ishlatilgan promptlar to‘plami

- Desktop 242/241/240: landscape 2:1; reference product identity/colors/details preserved; whole object upper right x58–92%, y7–73%; bottom quarter clear photographic surface for overlapping cards; left half clear for HTML text; continuous opaque studio background; no added text/UI/black bars/transparency.
- Desktop 239/238: landscape 2:1; exact reference object on right x54–94%, y12–80%; left 45% clean photographic background; no added text or UI.
- Mobil: portrait 9:16; reference object centered in upper part; lower half continuous photographic background for HTML; opaque image, no added text/UI/borders.
- 242 mobil takror: opaque RGB; exact bottle top4%, bottom44%; continuous gray-green tabletop lower half, no transparency.
- 240 mobil muqobil takror: portrait9:16; exact block arrangement within x15–85%, y8–48%; at least15% clear margins on BOTH sides; lower50% continuous gray studio tabletop; sharp full object; no text/UI/transparency. Bu natija tanlanmadi: obyekt pastga ko‘proq cho‘zilgan. 360px kesimi mavjud mobil kadr va ekran kengligiga mos banner balandligi orqali tuzatildi.

Banner xaritasi faqat demo preview ruxsat etilgan shu baza uchun ishlaydi. Original asosiy rasm yo‘li o‘zgarsa, eski kompozitsiya avtomatik ishlatilmaydi. Public bannerga demo kompozitsiya qo‘shilmaydi; mahsulot yaratish sanasi, tartibi, narxi, qoldig‘i yoki rasm tasdiqlanish holatiga yozuv kiritilmaydi.
