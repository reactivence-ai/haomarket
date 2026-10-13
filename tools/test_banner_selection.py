import unittest,sqlite3
from unittest.mock import patch
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database

class BannerTests(ExistingFixture,CommerceTests):
    def test_existing_card_photo_can_render_hero_only_in_bound_local_preview(self):
        import banner_selection,presentation,home_products
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            original=dict(db.execute('SELECT * FROM catalog_products WHERE id=?',(self.pid,)).fetchone())
            p={**original,'active':1,'presentation_image':True,'image':'/assets/products/archive.webp'}
            config={'media':{str(self.pid):{'original_path':original['image'],'path':p['image']}}}
            before=[tuple(r) for r in db.execute('SELECT * FROM product_images')]
            with patch.object(presentation,'settings',return_value=config),patch.object(presentation,'test_ids',return_value=set()),patch.object(presentation,'image_exists',return_value=True),patch.object(presentation,'local_preview',return_value=True),patch.object(banner_selection,'composition_eligible',return_value=True):
                self.assertTrue(banner_selection.eligible(db,p))
                self.assertIn('data-hero-slide',home_products.banner(banner_selection.latest(db,[p])))
                with patch.object(presentation,'local_preview',return_value=False):self.assertFalse(banner_selection.eligible(db,p))
                with patch.object(presentation,'test_ids',return_value={str(self.pid)}):self.assertFalse(banner_selection.eligible(db,p))
                with patch.object(presentation,'image_exists',return_value=False):self.assertFalse(banner_selection.eligible(db,p))
                self.assertFalse(banner_selection.eligible(db,{**p,'active':0}))
                config['media'][str(self.pid)]['original_path']='stale'
                self.assertFalse(banner_selection.eligible(db,p))
            self.assertEqual(before,[tuple(r) for r in db.execute('SELECT * FROM product_images')])

    def test_preview_does_not_approve_trade_or_bypass_explicit_block(self):
        import catalog_wizard,presentation
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            p=dict(db.execute('SELECT * FROM catalog_products WHERE id=?',(self.pid,)).fetchone())
            p['trade_state']='review'
            with patch.object(presentation,'preview_images',return_value=[]):
                ordinary=catalog_wizard.readiness(db,p)
            with patch.object(presentation,'preview_images',return_value=[{'confirmed':0}]):
                preview=catalog_wizard.readiness(db,p)
                blocked=catalog_wizard.readiness(db,{**p,'trade_state':'blocked'})
            self.assertEqual(len(ordinary)-len(preview),2)
            self.assertEqual(len(blocked)-len(preview),1)
            self.assertEqual(p['trade_state'],'review')
            self.assertTrue(preview,'Required category and variant fields still enforced')

    def test_latest_five_creation_date_and_eligibility(self):
        import banner_selection,presentation,commerce
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            source=dict(db.execute('SELECT * FROM catalog_products WHERE id=?',(self.pid,)).fetchone());source.pop('id');ids=[]
            for i in range(6):
                item={**source,'slug':'auto-banner-'+str(i),'created_at':100+i,'updated_at':100+i}
                pid=db.execute('INSERT INTO catalog_products('+','.join(item)+') VALUES('+','.join('?' for _ in item)+')',list(item.values())).lastrowid;ids.append(pid)
                db.execute("INSERT INTO product_images(product_id,path,confirmed,created_at,evidence,confirmed_by) VALUES(?,'/assets/products/uploads/unit.png',1,1,'Unit fixture',?)",(pid,self.accounts['operator'][0]))
            def result():
                rows=[commerce.public_product(db,db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone()) for pid in ids]
                return [p['id'] for p in banner_selection.latest(db,rows)]
            with patch.object(presentation,'image_exists',return_value=True),patch.object(banner_selection,'composition_eligible',return_value=True):
                self.assertEqual(result(),ids[:0:-1])
                # A newly added eligible row is selected on the very next read.
                item={**source,'slug':'auto-banner-new','created_at':106,'updated_at':106}
                new=db.execute('INSERT INTO catalog_products('+','.join(item)+') VALUES('+','.join('?' for _ in item)+')',list(item.values())).lastrowid
                db.execute("INSERT INTO product_images(product_id,path,confirmed,created_at,evidence,confirmed_by) VALUES(?,'/assets/products/uploads/unit.png',1,1,'Unit fixture',?)",(new,self.accounts['operator'][0]))
                ids.append(new);self.assertEqual(result(),ids[::-1][:5])
                db.execute('UPDATE catalog_products SET active=0 WHERE id=?',(new,));self.assertEqual(result(),ids[-2:0:-1])
                db.execute('DELETE FROM product_images WHERE product_id=?',(new,));db.execute('DELETE FROM catalog_products WHERE id=?',(new,));ids.pop()
                db.execute("UPDATE catalog_products SET updated_at=999999,name='Edited oldest' WHERE id=?",(ids[0],));self.assertEqual(result(),ids[:0:-1])
                db.execute('UPDATE catalog_products SET active=0 WHERE id=?',(ids[-1],));self.assertEqual(result(),ids[-2::-1])
                db.execute('UPDATE product_images SET confirmed=0 WHERE product_id=?',(ids[-2],));self.assertEqual(result(),ids[-3::-1])
                db.execute("UPDATE product_images SET path='/assets/products/demo/hao-0002.webp' WHERE product_id=?",(ids[-3],));self.assertEqual(result(),ids[-4::-1])
                with patch.object(presentation,'test_ids',return_value={str(ids[2])}):self.assertEqual(result(),ids[1::-1])
                db.execute('UPDATE catalog_products SET created_at=100 WHERE id=?',(ids[1],));self.assertEqual(result()[-2:],ids[1::-1])
            self.assertEqual(result(),[])

    def test_manual_panel_and_endpoint_retired(self):
        for role in ['operator','warehouse','customer']:
            self.login(role);self.assertEqual(self.post('/admin/categories/banner',banner_2='1')[0],403)
        self.login('product_admin');self.assertNotIn('form action="/admin/categories/banner"',self.request('/admin/categories')[1]);self.assertEqual(self.post('/admin/categories/banner',banner_2='1')[0],410)

if __name__=='__main__':
    suite=unittest.TestSuite(BannerTests(n) for n in BannerTests.__dict__ if n.startswith('test_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
