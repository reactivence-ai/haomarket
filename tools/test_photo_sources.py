import unittest
from unittest.mock import patch
import photo_sources


class CreditsTests(unittest.TestCase):
    def test_credit_is_bound_to_its_image_and_unsafe_links_are_not_rendered(self):
        row=dict(path='/assets/front.webp',product_id=9,product_name='<name>',kind='Foto',author='<author>',page='javascript:alert(1)',license='CC BY-SA',license_url='https://example.org/license',changes='WebP',sample=True)
        rendered=photo_sources.render([row])
        self.assertIn('data-source-path="/assets/front.webp"',rendered)
        self.assertIn('&lt;author&gt;',rendered)
        self.assertNotIn('javascript:',rendered)
        self.assertIn('https://example.org/license',rendered)

    def test_each_photo_and_banner_keeps_the_correct_source(self):
        class DB:
            def execute(self,*args):return [dict(id=9)]
        product=dict(id=9,name='Product',demo_preview=True)
        sources={'/assets/a.webp':dict(author='A'),'/assets/b.webp':dict(author='B')}
        with patch.object(photo_sources.presentation,'settings',return_value={'photo_sources':sources}),patch.object(photo_sources.commerce,'public_product',return_value=product),patch.object(photo_sources.presentation,'visible',side_effect=lambda db,rows:rows),patch.object(photo_sources.presentation,'preview_images',return_value=[dict(path=p) for p in sources]),patch.object(photo_sources.presentation,'image_exists',return_value=True),patch.object(photo_sources.presentation,'banner_media',return_value=dict(source='/assets/b.webp',desktop='/assets/wide.png',mobile='/assets/tall.png')):
            rows=photo_sources.entries(DB())
        self.assertEqual([(r['path'],r['author']) for r in rows],[('/assets/a.webp','A'),('/assets/b.webp','B'),('/assets/wide.png','B'),('/assets/tall.png','B')])
        self.assertEqual(rows[-1]['source_image'],'/assets/b.webp')

if __name__=='__main__':unittest.main()
