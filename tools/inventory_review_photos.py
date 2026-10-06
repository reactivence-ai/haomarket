"""Read-only photo evidence inventory of original and isolated review databases."""
import contextlib
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit, unquote
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ORIGINAL = ROOT.parent.parent


def classify(source, asset_root, name):
    parsed = urlsplit(source or '')
    local = unquote(parsed.path)
    if parsed.netloc == 'haomarket.uz' and local.startswith('/storage/'):
        local = '/assets/' + local[len('/storage/'):]
    if not source or 'photo-pending' in local:
        return 'Yetishmaydi: neytral belgi yoki bo‘sh yo‘l'
    if parsed.netloc and parsed.netloc != 'haomarket.uz':
        return 'Tekshirilmadi: tashqi rasm; moslik/huquq noma’lum'
    file = (asset_root / local.lstrip('/')).resolve()
    if not file.is_relative_to((asset_root / 'assets').resolve()) or not file.is_file():
        return 'Yetishmaydi: lokal fayl topilmadi'
    try:
        with Image.open(file) as image:
            image.verify()
    except (OSError, ValueError):
        return 'Tekshirilmadi: raster tasvir sifatida ochilmadi'
    if '/market/' in local or '/demo/' in local:
        return 'Umumiy demo/namuna: haqiqiy tovar surati emas'
    if any(marker in name.lower() for marker in ('synthetic', 'audit', 'uitest', 'test', 'wizard')):
        return 'Sinov tasviri: haqiqiy mahsulot qabuli emas'
    return 'Fayl ochiladi; moslik va foydalanish huquqi uchun ma’lumot kutilmoqda'


def inventory(database, asset_root):
    with contextlib.closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
        products = db.execute('SELECT id,name,image FROM catalog_products WHERE active=1 OR id=225 ORDER BY id').fetchall()
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        out = []
        for pid, name, legacy in products:
            media = db.execute('SELECT path,confirmed FROM product_images WHERE product_id=? ORDER BY position,id', (pid,)).fetchall() if 'product_images' in tables else []
            paths = [(legacy or '', 'eski asosiy yozuv; galereya ham mavjud' if media else 'asosiy yozuv')] + [(path, 'galereya; lokal tasdiq=' + str(confirmed)) for path, confirmed in media]
            for source, kind in paths:
                # Strip URL query/fragment: image URLs must not publish signed tokens.
                parsed = urlsplit(source)
                safe_path = parsed._replace(query='', fragment='', netloc=parsed.hostname or '').geturl()
                out.append((pid, name, kind, safe_path, classify(source, asset_root, name)))
        return len(products), out


def main():
    text = '# Suratlar: joriy yetishmayotgan ma’lumotlar — 2026-10-06\n\n'
    text += 'Faqat o‘qish rejimi. Rasm o‘chirilmadi/almashtirilmadi. Lokal `confirmed=1` mustaqil huquq yoki moslik tasdig‘i emas. Hech bir haqiqiy rasm ushbu inventar orqali tasdiqlanmadi. Faol mahsulotlar va saqlanishi so‘ralgan butsa 225 ko‘rsatilgan; test mahsulotlari alohida nusxa jadvalida. Galereya mavjud bo‘lsa, eski asosiy yozuvdagi neytral belgi mahsulotning galereyasi ham bo‘sh degani emas; har yo‘l alohida ko‘rsatilgan.\n\n'
    sources = [('Asl baza', ORIGINAL / 'haomarket.db', ORIGINAL), ('Joriy sinov nusxasi', ROOT / '.audit/action-browser-20261006-012021/haomarket.db', ROOT)]
    for title, database, assets in sources:
        count, rows = inventory(database, assets)
        text += f'## {title}: {count} mahsulot\n\n| ID | Nom | Yozuv | Mavjud yo‘l | Holat |\n|---|---|---|---|---|\n'
        for row in rows:
            text += '| ' + ' | '.join(str(value).replace('|', '\\|').replace('\n', ' ') for value in row) + ' |\n'
        text += '\n'
    (ROOT / 'PHOTO_REVIEW_20261006.md').write_text(text, encoding='utf-8')
    print('Read-only inventory written; no files or database records changed.')


if __name__ == '__main__':
    main()
