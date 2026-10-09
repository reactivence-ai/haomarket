"""Opt-in local presentation evidence; never approves media or changes database rows."""
import json
import re
import os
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
    hidden=test_ids(db)
    seen=set()
    result=[]
    for p in products:
        if p['id'] not in seen and (str(p['id']) in hidden)==tests:
            result.append(p);seen.add(p['id'])
    return result

def local_preview():
    return (os.environ.get('HAO_DEMO_PREVIEW')=='1'
        and urlsplit(os.environ.get('HAO_BASE_URL','')).hostname in ('127.0.0.1','localhost','::1')
        and all(os.environ.get(k)=='0' for k in ('HAO_CLICK_ENABLED','HAO_CLICK_HOSTED_ENABLED')))


def preview_ids(db):
    """Explicit local-only allowlist. Never turns a demo image into an approval."""
    if not local_preview():return set()
    return {str(pid) for pid in settings(db).get('demo_preview_ids',[]) if str(pid).isdigit()}

def preview_images(db,pid):
    if str(pid) not in preview_ids(db):return []
    config=settings(db)
    prefixes=('DEMO licensed photograph;',) if config.get('licensed_photos_only') else ('DEMO licensed photograph;','DEMO synthetic illustration;')
    return [dict(r) for r in db.execute("SELECT * FROM product_images WHERE product_id=? AND confirmed=0 ORDER BY position,id",(pid,)) if r['evidence'].startswith(prefixes) and image_exists(r['path'])]

def photo_credits(db,pid):
    """Credits bind to the actual current image, never just a product name."""
    sources=settings(db).get('photo_sources',{})
    return [sources[r['path']] for r in preview_images(db,pid) if r['path'] in sources]


def banner_media(db,product):
    """Edited demo compositions are confined to the exact local preview/source image."""
    if not product.get('demo_preview') or str(product['id']) not in preview_ids(db):return {}
    media=settings(db).get('banner_images',{}).get(str(product['id']),{})
    if media.get('source')!=product['image']:return {}
    if not all(image_exists(media.get(key,'')) for key in ('desktop','mobile')):return {}
    positions={}
    for key in ('desktop_position','mobile_position'):
        value=media.get(key,'50% 50%')
        if not re.fullmatch(r'(?:100|[0-9]{1,2})% (?:100|[0-9]{1,2})%',value):return {}
        positions[key]=value
    return {**media,**positions}


def test_ids(db):
    """Existing fixture provenance survives DB copies; never classify by name alone."""
    config=settings(db)
    hidden=set(config.get('test_products',{})) | {str(pid) for pid in config.get('demo_preview_ids',[])}
    if db is None:return hidden
    # Exact seed provenance, not a product-name or shared-photo guess.
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='inventory_movements'").fetchone():
        hidden.update(str(r[0]) for r in db.execute("SELECT DISTINCT product_id FROM inventory_movements WHERE reference='catalog_expansion' AND reason='initial_stock' AND product_id BETWEEN 201 AND 216"))
    for row in db.execute('''SELECT p.id,p.slug,p.source,
        EXISTS(SELECT 1 FROM admin_audit a WHERE a.entity='product' AND a.entity_id=CAST(p.id AS TEXT) AND a.reason LIKE '%Browser%'),
        EXISTS(SELECT 1 FROM product_images i WHERE i.product_id=p.id AND (lower(i.evidence) LIKE '%synthetic%' OR lower(i.evidence) LIKE 'demo licensed photograph;%')),
        EXISTS(SELECT 1 FROM admin_audit a WHERE a.entity='product' AND a.entity_id=CAST(p.id AS TEXT) AND a.action='product.autosave')
        FROM catalog_products p'''):
        pid,slug,source,created,synthetic,autosave=row
        if (source=='Synthetic supplier' and created) or (synthetic and autosave) or (pid in (217,218) and re.fullmatch(r'uitest-(basic|plus)-[0-9a-f]{6}',slug)):
            hidden.add(str(pid))
    return hidden


def test_categories(db):
    hidden=set(settings(db).get('test_categories',{}));tests=test_ids(db)
    cats=[(r[0],r[1]) for r in db.execute('SELECT id,parent_id FROM categories')]
    products=[(str(r[0]),r[1]) for r in db.execute('SELECT id,category_id FROM catalog_products')]
    for cid,_ in cats:
        descendants={cid}
        while True:
            more={c for c,p in cats if p in descendants}
            if more<=descendants:break
            descendants|=more
        linked={pid for pid,cat in products if cat in descendants}
        if linked and linked<=tests:hidden.add(str(cid))
    return hidden


def image_exists(path):
    """Only local, already stored assets; never substitute another product's photo."""
    parsed=urlsplit(path)
    if parsed.scheme or parsed.netloc:return False
    relative=parsed.path
    if not relative.startswith('/assets/'):return False
    target=(ROOT/relative.lstrip('/')).resolve()
    return target.is_relative_to(ROOT/'assets') and target.is_file()
