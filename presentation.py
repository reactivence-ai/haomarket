"""Opt-in local presentation evidence; never approves media or changes database rows."""
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent


def settings(db):
    filename=db.execute('PRAGMA database_list').fetchone()[2]
    if not filename:return {}
    database=Path(filename).resolve()
    if not database.is_relative_to(ROOT/'.audit'):return {}
    sidecar=database.parent/'presentation.json'
    if not sidecar.is_file():return {}
    data=json.loads(sidecar.read_text(encoding='utf-8'))
    return data if data.get('database')==str(database) else {}


def media(db, product):
    entry=settings(db).get('media',{}).get(str(product['id']))
    if not entry or entry['original_path']!=product['image']:return None
    return entry['path']


def visible(db, products, tests=False):
    hidden=set(settings(db).get('test_products',{}))
    return [p for p in products if (str(p['id']) in hidden)==tests]
