"""Pure presentation contracts; no live DB or accounts."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import storefront

class Photos(unittest.TestCase):
    def test_banner_preview_rejects_drawing_and_uses_fewer_than_five(self):
        import banner_selection,presentation
        from unittest.mock import patch
        rows=[dict(id=i,active=1,demo_preview=True,image=f'/assets/{i}.webp',created_at=i) for i in range(1,4)]
        def images(db,pid):return [dict(path=f'/assets/{pid}.webp',evidence='DEMO synthetic illustration; sample' if pid==3 else 'DEMO licensed photograph; sample')]
        with patch.object(presentation,'preview_images',side_effect=images):
            self.assertEqual([p['id'] for p in banner_selection.latest(None,rows)],[2,1])
            self.assertFalse(banner_selection.eligible(None,{**rows[0],'active':0}))
            self.assertFalse(banner_selection.eligible(None,{**rows[0],'image':'/assets/other.webp'}))

    def test_gallery_accessible_thumbnails_and_direct_lightbox(self):
        result=storefront.gallery(['/assets/front.webp','/assets/rear.webp'],'Name <test>')
        self.assertEqual(result.count('data-gallery-open'),2)
        self.assertEqual(result.count('data-thumb'),2)
        self.assertIn('<dialog',result)
        self.assertIn('Name &lt;test&gt;',result)
        self.assertNotIn('data-zoom',result)
        self.assertNotIn('data-play',result)
        self.assertNotIn('data-next',result)
        self.assertNotIn('<dialog',storefront.gallery([],'None'))

    def test_card_real_rating_variant_selection_and_availability(self):
        p=dict(id=1,slug='one',name='Photo',image='/assets/photo.webp',price=10000,available=1)
        implicit=dict(id=2,size='',color='',label='',attributes_json='{}')
        card=lambda vs,**changes:storefront.card({**p,**changes},vs,'','csrf',None,0)
        self.assertIn('data-cart-add-form',card([implicit]))
        self.assertNotIn('card-rating',card([implicit]))
        self.assertNotIn('data-cart-add-form',card([{**implicit,'attributes_json':'{"size":"42"}'}]))
        self.assertIn('Variant tanlash',card([implicit,implicit]))
        self.assertIn('disabled',card([implicit],available=0))
        self.assertNotIn('<img',card([implicit],image='/assets/photo-pending.svg'))

if __name__=='__main__':unittest.main()
