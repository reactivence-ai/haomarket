"""Read-only inventory of original product images; never infer rights from appearance."""
import contextlib
import hashlib
from pathlib import Path
import sqlite3
from urllib.parse import urlparse,unquote
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent


def main():
    rows=[]
    with contextlib.closing(sqlite3.connect((ROOT/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as db:
        products=db.execute('SELECT id,name,image FROM catalog_products WHERE active=1 ORDER BY id').fetchall()
    for pid,name,source in products:
        url=urlparse(source or '');local=unquote(url.path)
        if url.netloc=='haomarket.uz' and local.startswith('/storage/'):local='/assets/'+local[len('/storage/'):]
        file=(ROOT/local.lstrip('/')).resolve()
        status='Yetishmaydi yoki xavfsiz lokal yo‘l emas';digest='—'
        if file.is_relative_to((ROOT/'assets').resolve()) and file.is_file():
            try:
                with Image.open(file) as im:im.verify()
                digest=hashlib.sha256(file.read_bytes()).hexdigest()[:12]
                status='Demo/namuna; haqiqiy mahsulot surati emas' if '/demo/' in local or '/market/' in local else 'Fayl ochiladi; moslik va foydalanish huquqi noma’lum'
            except (OSError,ValueError):status='Yetishmaydi: fayl ochilmaydi'
        rows.append((pid,name,source or '',status,digest))
    from collections import Counter
    counts=Counter(r[4] for r in rows)
    rows=[(pid,name,source,('Umumiy demo; haqiqiy mahsulot surati emas' if '/market/' in source or counts[digest]>1 else 'Alohida demo/namuna; mosligi tasdiqlanmagan') if status.startswith('Demo/') else status,digest) for pid,name,source,status,digest in rows]
    text='# Mahsulot suratlari inventari\n\nAsl baza faqat o‘qildi. Faol mahsulotlar: '+str(len(rows))+'. Haqiqiy mos va huquqi tasdiqlangan: **0**. Umumiy demo: **'+str(sum(r[3].startswith('Umumiy') for r in rows))+'**; alohida demo/namuna: **'+str(sum(r[3].startswith('Alohida') for r in rows))+'**. Moslik/huquqi noma’lum: **'+str(sum('noma’lum' in r[3] for r in rows))+'**. Yetishmaydi/buzilgan: **'+str(sum(r[3].startswith('Yetishmaydi') for r in rows))+'**.\n\nTasvirning ochilishi uning aynan shu mahsulotga mosligini yoki foydalanish huquqini isbotlamaydi. Hech qanday original surat tasdiqlanmadi va o‘zgartirilmadi. Sintetik test mahsulotlari/suratlari bu biznes inventariga kiritilmagan.\n\n| ID | Nom | Saqlangan yo‘l | Holat | SHA256 qisqa |\n|---|---|---|---|---|\n'
    for row in rows:text+='| '+' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in row)+' |\n'
    (ROOT/'PHOTO_INVENTORY.md').write_text(text,encoding='utf-8')
    print('Read-only image inventory:',len(rows),'products; no approvals or modifications')


if __name__=='__main__':main()
