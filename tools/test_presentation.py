"""Presentation sidecar isolation; no application database or accounts are modified."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import presentation


class PresentationTests(unittest.TestCase):
    def test_demo_requires_explicit_local_disabled_payment_environment(self):
        good={'HAO_DEMO_PREVIEW':'1','HAO_BASE_URL':'http://127.0.0.1:51197','HAO_CLICK_ENABLED':'0','HAO_CLICK_HOSTED_ENABLED':'0'}
        config={'demo_preview_ids':[9],'test_products':{'9':'explicit demo ID'}}
        with patch.object(presentation,'settings',return_value=config),patch.dict('os.environ',good):
            self.assertEqual(presentation.preview_ids(None),{'9'})
            self.assertEqual(presentation.visible(None,[{'id':9}]),[{'id':9}])
            for key,value in [('HAO_DEMO_PREVIEW','0'),('HAO_BASE_URL','https://haomarket.uz'),('HAO_CLICK_ENABLED','1'),('HAO_CLICK_HOSTED_ENABLED','1'),('HAO_BASE_URL','')]:
                with patch.dict('os.environ',{key:value}):
                    self.assertFalse(presentation.preview_ids(None))
                    self.assertEqual(presentation.visible(None,[{'id':9}]),[])

    def test_demo_images_never_change_confirmation(self):
        db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
        db.execute('CREATE TABLE product_images(id INTEGER,product_id INTEGER,path TEXT,position INTEGER,confirmed INTEGER,evidence TEXT)')
        db.executemany('INSERT INTO product_images VALUES(?,?,?,?,?,?)',[(1,9,'/assets/a.webp',1,0,'DEMO synthetic illustration; front'),(2,9,'/assets/b.webp',0,0,'DEMO synthetic illustration; rear'),(3,9,'/assets/c.webp',2,0,'unknown'),(4,8,'/assets/d.webp',3,0,'DEMO synthetic illustration; another product')])
        before=db.execute('SELECT * FROM product_images').fetchall()
        with patch.object(presentation,'preview_ids',return_value={'9'}),patch.object(presentation,'image_exists',return_value=True):
            self.assertEqual([r['id'] for r in presentation.preview_images(db,9)],[2,1])
            self.assertEqual(presentation.preview_images(db,8),[])
        self.assertEqual(db.execute('SELECT * FROM product_images').fetchall(),before);db.close()

    def test_exact_database_binding_and_original_exclusion(self):
        with tempfile.TemporaryDirectory(dir=presentation.ROOT/'.audit') as directory:
            root=Path(directory)
            (root/'.audit').mkdir()
            target=root/'.audit/review.db'
            data={'database':str(target.resolve()),'test_products':{'9':'audit evidence'}}
            (target.parent/'presentation.json').write_text(json.dumps(data))
            with patch.object(presentation,'ROOT',root):
                for name,expected in [(target,data),(target.parent/'copy.db',{}),(root/'haomarket.db',{})]:
                    db=sqlite3.connect(name)
                    try:self.assertEqual(presentation.settings(db),expected)
                    finally:db.close()

    def test_media_stale_path_and_collection_partition(self):
        products=[{'id':1,'image':'original'},{'id':9,'image':'test'}]
        config={'test_products':{'9':'audit evidence'},'media':{'1':{'original_path':'original','path':'/assets/same.webp'}}}
        with patch.object(presentation,'settings',return_value=config):
            self.assertEqual(presentation.visible(None,products),products[:1])
            self.assertEqual(presentation.visible(None,products,True),products[1:])
            self.assertEqual(presentation.media(None,products[0]),'/assets/same.webp')
            self.assertIsNone(presentation.media(None,{'id':1,'image':'changed'}))
        with patch.object(presentation,'settings',return_value={}):
            self.assertEqual(presentation.visible(None,products),products)
            self.assertIsNone(presentation.media(None,products[0]))


if __name__=='__main__':unittest.main(verbosity=2)
