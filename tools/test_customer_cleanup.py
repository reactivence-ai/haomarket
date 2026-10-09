import json,sqlite3,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import presentation,storefront,banner_selection

class CleanupTests(unittest.TestCase):
    def test_seed_provenance_not_name(self):
        db=sqlite3.connect(':memory:')
        db.executescript('CREATE TABLE catalog_products(id INTEGER,slug TEXT,source TEXT);CREATE TABLE admin_audit(entity TEXT,entity_id TEXT,reason TEXT,action TEXT);CREATE TABLE product_images(product_id INTEGER,evidence TEXT);CREATE TABLE inventory_movements(product_id INTEGER,reference TEXT,reason TEXT);INSERT INTO catalog_products VALUES(201,"real-looking-name",""),(22,"FINAL-synthetic-looking-real",""),(225,"butsa","");INSERT INTO inventory_movements VALUES(201,"catalog_expansion","initial_stock");')
        with patch.object(presentation,'settings',return_value={}):self.assertEqual(presentation.test_ids(db),{'201'})
        db.close()

    def test_browser_created_ids_recorded_even_without_demo_flag(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'.audit') as directory:
            p=Path(directory);db=sqlite3.connect(p/'haomarket.db');db.executescript('CREATE TABLE catalog_products(id INTEGER);CREATE TABLE categories(id INTEGER);INSERT INTO catalog_products VALUES(225);');db.commit();db.close()
            args=[sys.executable,'-B',str(ROOT/'tools/browser_provenance.py'),str(p),str(p/'before.json')]
            subprocess.run(args+['begin'],check=True)
            with sqlite3.connect(p/'haomarket.db') as db:db.executescript('INSERT INTO catalog_products VALUES(251);INSERT INTO categories VALUES(42);')
            db.close();subprocess.run(args+['finish'],check=True)
            config=json.loads((p/'presentation.json').read_text())
            self.assertEqual(set(config['test_products']),{'251'});self.assertEqual(set(config['test_categories']),{'42'})
            with patch.object(presentation,'settings',return_value=config):self.assertEqual(presentation.visible(None,[{'id':225},{'id':251}]),[{'id':225}])

    def test_card_choices_stock_and_missing_image_geometry(self):
        p=dict(id=1,slug='one',name='One',image='/assets/photo-pending.svg',available=2,price=120000)
        v=dict(id=2,size='Standart',color='Asosiy',label='',attributes_json='{}')
        plain=storefront.card(p,[v],'','token',0,0)
        self.assertIn('data-cart-add-form',plain);self.assertIn('catalog-photo-pending',plain);self.assertNotIn('card-rating',plain)
        choice=storefront.card(p,[{**v,'size':'M'}],'','token',0,0)
        self.assertNotIn('data-cart-add-form',choice);self.assertIn('Variant tanlash',choice)
        empty=storefront.card({**p,'available':0},[v],'','token',0,0)
        self.assertIn('disabled',empty);self.assertNotIn('data-cart-add-form',empty)

    def test_demo_cannot_bypass_banner_exclusion(self):
        with patch.object(presentation,'test_ids',return_value={'9'}):
            self.assertFalse(banner_selection.eligible(None,{'id':9,'active':1,'demo_preview':True}))

if __name__=='__main__':unittest.main()
