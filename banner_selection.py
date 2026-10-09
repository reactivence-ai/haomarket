"""Latest eligible main-assortment products; creation date is immutable ordering."""
import presentation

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
    photo=db.execute('SELECT path,evidence,confirmed_by FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id LIMIT 1',(p['id'],)).fetchone()
    return bool(photo and photo[0].startswith('/assets/products/uploads/') and photo[1].strip() and photo[2] and presentation.image_exists(photo[0]) and p['image']==photo[0] and not p.get('presentation_image'))

def latest(db,rows):
    selected=sorted([p for p in presentation.visible(db,rows) if eligible(db,p)],key=lambda p:(p["created_at"],p["id"]),reverse=True)[:5]
    return [{**p,'banner_media':presentation.banner_media(db,p)} for p in selected]
