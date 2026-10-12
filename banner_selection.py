"""Latest eligible main-assortment products; creation date is immutable ordering."""
import presentation
import json
import re
from functools import lru_cache
from PIL import Image, ImageOps


def product_kind(db,p):
    """Structured type/category first; legacy untyped rows retain their names."""
    attrs=json.loads(p.get('attributes_json') or '{}')
    kind=' '.join(str(attrs.get(k,'')) for k in ('product_type','type','tur','mahsulot_turi')).strip()
    categories=[p.get('category','')];cid=p.get('category_id');seen=set()
    while cid and cid not in seen:
        seen.add(cid);row=db.execute('SELECT name,parent_id FROM categories WHERE id=?',(cid,)).fetchone()
        if not row:break
        categories.append(row[0]);cid=row[1]
    return ' '.join([kind,*categories,p.get('name','') if not kind else '']).casefold()


@lru_cache(maxsize=256)
def dimensions(filename,mtime,size):
    with Image.open(filename) as raw:
        return ImageOps.exif_transpose(raw).size


def composition_eligible(db,p):
    """Conservative cover-crop budget; not an automatic sales/photo approval."""
    kind=product_kind(db,p)
    if re.search(r'\b(paypoq\w*|sock\w*|носк\w*)\b',kind):return False
    filename=(presentation.ROOT/p['image'].lstrip('/')).resolve()
    if not filename.is_relative_to(presentation.ROOT/'assets'):return False
    try:
        stat=filename.stat();width,height=dimensions(str(filename),stat.st_mtime_ns,stat.st_size)
    except (OSError,ValueError):return False
    if width<960 or height<600:return False
    # Compact recognizable objects can tolerate more vertical cropping. This is
    # deliberately not a blanket accessory exemption (scarves/fabric do not).
    compact=bool(re.search(r'\b(beysbolka\w*|kepka\w*|cap|kamar\w*|belt|sumka\w*|bag)\b',kind))
    retained=min(1,(width/height)/(1400/420))
    return retained >= (.23 if compact else .48)

def eligible(db,p):
    if not p['active'] or str(p['id']) in presentation.test_ids(db):return False
    # Existing product-bound archive photos are already shown on preview cards.
    # A dedicated banner image / sales approval is not required to PREVIEW them.
    # The exact DB-bound sidecar + local opt-in keeps this out of production.
    if p.get('presentation_image') and presentation.local_preview():
        original=db.execute('SELECT image FROM catalog_products WHERE id=?',(p['id'],)).fetchone()
        entry=presentation.settings(db).get('media',{}).get(str(p['id']),{})
        if (original and entry.get('original_path')==original[0]
                and entry.get('path')==p['image'] and presentation.image_exists(p['image'])):
            return True
    import public_demo_banner
    if public_demo_banner.allowed(db,p):return True
    photo=db.execute('SELECT path,evidence,confirmed_by FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id LIMIT 1',(p['id'],)).fetchone()
    return bool(photo and photo[0].startswith('/assets/products/uploads/') and photo[1].strip() and photo[2] and presentation.image_exists(photo[0]) and p['image']==photo[0] and not p.get('presentation_image'))

def latest(db,rows):
    selected=sorted([p for p in presentation.visible(db,rows) if eligible(db,p) and composition_eligible(db,p)],key=lambda p:(p["created_at"],p["id"]),reverse=True)[:5]
    return [{**p,'banner_media':presentation.banner_media(db,p)} for p in selected]
