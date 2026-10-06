"""Home merchandising regressions: no live database or account creation."""
import sys
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import home_products
import presentation
import commerce


class HomeProductsTests(unittest.TestCase):
    def product(self,**changes):
        return dict(id=1,slug='one',name='Bir <mahsulot>',image='/assets/one.webp',price=2500000,category='Kiyim',available=2,**changes)

    def test_banner_zero_single_multiple_and_escaping(self):
        p=self.product()
        empty=home_products.banner([{**p,'image':'/assets/photo-pending.svg'}])
        self.assertNotIn('data-hero-slide',empty)
        single=home_products.banner([p]);self.assertNotIn('data-hero-next',single)
        self.assertNotIn('Bir &lt;mahsulot&gt;',single);self.assertNotIn('25,000',single);self.assertIn('/mahsulot/one-1',single);self.assertIn('Uslubingiz.',single)
        multiple=home_products.banner([p,{**p,'id':2,'presentation_image':True}])
        self.assertNotIn('data-hero-next',multiple);self.assertNotIn('/mahsulot/one-2',multiple)
        self.assertEqual(multiple.count('data-hero-slide'),1)

    def test_card_implicit_explicit_variant_and_unavailable(self):
        p=self.product();v=dict(id=2,size='',color='',label='',attributes_json='{}')
        self.assertIn('data-cart-add-form',home_products.card(p,[v],'csrf'))
        self.assertIn('data-cart-add-form',home_products.card(p,[{**v,'size':'Standart','color':'Asosiy','label':'Standart'}],'csrf'))
        self.assertNotIn('data-cart-add-form',home_products.card(p,[{**v,'label':'Katta'}],'csrf'))
        self.assertIn('Variantni tanlash',home_products.card(p,[v,v],'csrf'))
        out=home_products.card({**p,'available':0},[v],'csrf');self.assertIn('disabled',out);self.assertNotIn('data-cart-add-form',out)
        pending=home_products.card({**p,'image':'/assets/photo-pending.svg'},[v],'csrf')
        self.assertIn('Surat tayyorlanmoqda',pending);self.assertNotIn('<img',pending)

    def test_existing_provenance_survives_copy_without_sidecar(self):
        db=sqlite3.connect(':memory:')
        db.executescript('''CREATE TABLE catalog_products(id INTEGER,slug TEXT,source TEXT,category_id INTEGER);
          CREATE TABLE admin_audit(entity TEXT,entity_id TEXT,reason TEXT,action TEXT);
          CREATE TABLE product_images(product_id INTEGER,evidence TEXT);
          CREATE TABLE categories(id INTEGER,parent_id INTEGER);
          INSERT INTO categories VALUES(1,NULL),(2,1),(3,NULL);
          INSERT INTO catalog_products VALUES(1,'FINAL-synthetic-name-only','',3),(2,'any','Synthetic supplier',2),(3,'any','',2),(217,'uitest-basic-abcdef','',2);
          INSERT INTO admin_audit VALUES('product','2','Browser acceptance','product.create'),('product','3','','product.autosave');
          INSERT INTO product_images VALUES(3,'Locally generated synthetic image');''')
        with patch.object(presentation,'settings',return_value={}):
            self.assertEqual(presentation.test_ids(db),{'2','3','217'})
            self.assertEqual(presentation.test_categories(db),{'1','2'})
            products=[{'id':1},{'id':2}]
            self.assertEqual(presentation.visible(db,products),[{'id':1}])
            self.assertEqual(presentation.visible(db,products,True),[{'id':2}])
        db.close()

    def test_photo_path_must_resolve_to_existing_asset(self):
        self.assertTrue(presentation.image_exists('/assets/photo-pending.svg'))
        for value in ['/assets/absent-file-hero.webp','/assets/../../.env','https://wrong.example/assets/photo-pending.svg','//wrong.example/assets/photo-pending.svg','/.env']:
            self.assertFalse(presentation.image_exists(value))

    def test_missing_confirmed_file_does_not_render_broken_url(self):
        db=sqlite3.connect(':memory:')
        db.executescript('''CREATE TABLE product_variants(product_id INTEGER,price INTEGER,active INTEGER,stock INTEGER,reserved INTEGER);
            CREATE TABLE product_images(id INTEGER,product_id INTEGER,path TEXT,confirmed INTEGER,position INTEGER);
            INSERT INTO product_variants VALUES(1,3100000,1,4,1);
            INSERT INTO product_images VALUES(1,1,'/assets/hero-file-that-does-not-exist.webp',1,0);''')
        p=commerce.public_product(db,{**self.product(),'category_id':None})
        self.assertEqual(p['image'],'/assets/photo-pending.svg')
        self.assertEqual((p['price'],p['base_price'],p['available']),(3100000,2500000,3))
        self.assertFalse(p['presentation_image']);db.close()


if __name__=='__main__':unittest.main(verbosity=2)
