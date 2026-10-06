"""Latest eligible main-assortment products; creation date is immutable ordering."""
import presentation

def eligible(db,p):
    if p.get('demo_preview'):
        return bool(p['active'] and any(
            image['path']==p['image'] and image['evidence'].startswith('DEMO licensed photograph;')
            for image in presentation.preview_images(db,p['id'])))
    if not p['active'] or str(p['id']) in presentation.test_ids(db):return False
    photo=db.execute('SELECT path,evidence,confirmed_by FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id LIMIT 1',(p['id'],)).fetchone()
    return bool(photo and photo[0].startswith('/assets/products/uploads/') and photo[1].strip() and photo[2] and presentation.image_exists(photo[0]) and p['image']==photo[0] and not p.get('presentation_image'))

def latest(db,rows):
    selected=sorted([p for p in rows if eligible(db,p)],key=lambda p:(p["created_at"],p["id"]),reverse=True)[:5]
    return [{**p,'banner_media':presentation.banner_media(db,p)} for p in selected]
