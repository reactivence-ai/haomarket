import unittest
from unittest.mock import patch
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database

class BannerTests(ExistingFixture,CommerceTests):
    def test_permissions_selection_order_removal_and_demo_rejection(self):
        import banner_selection,presentation
        with database(self.app.DB) as db:
            db.execute('INSERT INTO product_images(product_id,path,confirmed,created_at,evidence,confirmed_by) VALUES(?,?,1,1,?,?)',(self.pid,'/assets/products/uploads/unit.png','Isolated unit fixture',self.accounts['operator'][0]))
        fields={'banner_'+str(self.pid):'1','position_'+str(self.pid):'2'}
        for role in ['operator','warehouse','customer']:
            self.login(role);self.assertEqual(self.post('/admin/categories/banner',**fields)[0],403)
        self.login('product_admin')
        with patch.object(presentation,'image_exists',return_value=True):
            for _ in range(2):self.assertEqual(self.post('/admin/categories/banner',**fields)[0],303)
            with database(self.app.DB) as db:
                self.assertEqual(db.execute('SELECT product_id,position FROM home_banner').fetchall(),[(self.pid,2)])
                self.assertEqual(db.execute("SELECT count(*) FROM admin_audit WHERE action='banner.selection'").fetchone()[0],1)
            self.assertEqual(self.post('/admin/categories/banner',**{**fields,'position_'+str(self.pid):'-1'})[0],303)
            with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT position FROM home_banner').fetchone()[0],2)
            self.assertEqual(self.post('/admin/categories/banner',banner_2='1',position_2='0')[0],303)
            with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT product_id FROM home_banner').fetchone()[0],self.pid)
            self.assertEqual(self.post('/admin/categories/banner')[0],303)
            with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT count(*) FROM home_banner').fetchone()[0],0)

    def test_public_eligibility_and_idempotent_schema(self):
        import banner_selection,presentation,commerce,sqlite3
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            for _ in range(2):banner_selection.migrate(db)
            db.execute('INSERT INTO home_banner VALUES(?,0,?,1)',(self.pid,self.accounts['product_admin'][0]))
            db.execute('INSERT INTO product_images(product_id,path,confirmed,created_at,evidence,confirmed_by) VALUES(?,?,1,1,?,?)',(self.pid,'/assets/products/uploads/unit.png','Unit fixture',self.accounts['operator'][0]))
            def chosen():return banner_selection.selected(db,[commerce.public_product(db,db.execute('SELECT * FROM catalog_products WHERE id=?',(self.pid,)).fetchone())])
            with patch.object(presentation,'image_exists',return_value=True):
                self.assertEqual(len(chosen()),1)
                db.execute('UPDATE catalog_products SET active=0 WHERE id=?',(self.pid,));self.assertEqual(chosen(),[])
                db.execute('UPDATE catalog_products SET active=1 WHERE id=?',(self.pid,))
                db.execute('UPDATE product_images SET confirmed=0 WHERE product_id=?',(self.pid,));self.assertEqual(chosen(),[])
                db.execute('UPDATE product_images SET confirmed=1,path=? WHERE product_id=?',('/assets/products/demo/hao-0002.webp',self.pid));self.assertEqual(chosen(),[])
            self.assertEqual(chosen(),[])

if __name__=='__main__':
    suite=unittest.TestSuite(BannerTests(n) for n in BannerTests.__dict__ if n.startswith('test_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
