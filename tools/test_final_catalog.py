"""New editor/domain contracts, only copied existing accounts and synthetic goods."""
import json
import unittest
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database

class FinalCatalog(ExistingFixture,CommerceTests):
    def draft(self,**extra):
        cid=self.category();self.login('operator')
        data=dict(unified='1',draft_key='isolated-draft',category_id=str(cid),intent='draft',mxik_status='unverified',trade_state='review',name='',unit='dona',revision='0')
        data.update(extra);status,body,*_=self.post('/admin/products',**data)
        self.assertEqual(status,200);return json.loads(body),data

    def test_draft_partial_revision_errors_and_no_publish(self):
        result,data=self.draft();pid=result['id'];route=f'/admin/products/{pid}'
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT active,revision FROM catalog_products WHERE id=?',(pid,)).fetchone(),(0,1))
        self.assertEqual(self.post(route,**data)[0],409)
        data.update(revision='1',mxik='invalid');self.assertEqual(self.post(route,**data)[0],422)
        data.update(mxik='',intent='publish',name='Synthetic incomplete');self.assertEqual(self.post(route,**data)[0],422)
        data.update(intent='draft',autosave='1');self.assertEqual(self.post(route,**data)[0],200)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT active,revision FROM catalog_products WHERE id=?',(pid,)).fetchone(),(0,2))
            self.assertEqual(db.execute("SELECT count(*) FROM admin_audit WHERE entity_id=? AND action='product.autosave'",(str(pid),)).fetchone()[0],1)

    def test_raw_publication_gate_and_settings(self):
        result,data=self.draft(name='Synthetic draft')
        self.assertEqual(self.post('/admin/products/'+str(result['id']),active='1')[0],409)
        cid=data['category_id']
        self.assertEqual(self.post('/admin/products',name='Legacy client draft',category_id=cid,price='100',active='1')[0],303)
        with database(self.app.DB) as db:self.assertEqual(db.execute("SELECT active FROM catalog_products WHERE name='Legacy client draft'").fetchone()[0],0)
        self.login('superadmin')
        with database(self.app.DB) as db:revision=db.execute('SELECT revision FROM site_settings').fetchone()[0]
        self.assertEqual(self.post('/admin/settings',revision=str(revision),reason='Synthetic policies',seller_details='Synthetic seller details',warranty='Synthetic warranty')[0],303)
        self.assertTrue('Synthetic seller details' in self.request('/sotuvchi')[1])
        self.assertTrue('Synthetic warranty' in self.request('/kafolat')[1])

    def test_template_preserves_values_and_barcode(self):
        cid=self.category();self.login('product_admin')
        self.assertEqual(self.post(f'/admin/categories/{cid}/template',template='clothing')[0],303)
        with database(self.app.DB) as db:before=db.execute('SELECT * FROM category_attributes WHERE category_id=?',(cid,)).fetchall()
        self.assertEqual(self.post(f'/admin/categories/{cid}/template',template='clothing')[0],303)
        with database(self.app.DB) as db:self.assertEqual(before,db.execute('SELECT * FROM category_attributes WHERE category_id=?',(cid,)).fetchall())
        self.login('operator')
        self.assertEqual(self.post(f'/admin/products/{self.pid}/variants',id=str(self.variant),sku='SEPARATE-SKU',barcode='1234567890123',price='123000',active='1')[0],303)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT sku,barcode FROM product_variants WHERE id=?',(self.variant,)).fetchone(),('SEPARATE-SKU','1234567890123'))

    def test_warehouse_ownership_and_explicit_assignment(self):
        oid,number=self.checkout();route=f'/admin/orders/{oid}/status'
        with database(self.app.DB) as db:other=db.execute("SELECT id FROM users WHERE role='warehouse' AND status='active' AND id!=?",(self.accounts['warehouse'][0],)).fetchone()[0]
        self.login('operator')
        self.assertEqual(self.request(route,{'_token':self.csrf,'status':'warehouse'})[0],409)
        self.assertEqual(self.post(route,status='warehouse',warehouse_id=str(other))[0],303)
        self.login('warehouse');self.assertEqual(self.request('/buyurtma/'+number)[0],404)
        self.assertTrue(number not in self.request('/admin?view=warehouse')[1], 'Other warehouse order leaked')
        self.assertEqual(self.post(route,status='packing')[0],403)
        with database(self.app.DB) as db:item=db.execute('SELECT id FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]
        self.assertEqual(self.post(f'/admin/items/{item}/return',quantity='1',restock='1',reason='Denied',key='denied')[0],403)
        self.assertEqual(self.post(f'/admin/orders/{oid}/assign',warehouse_id=str(self.accounts['warehouse'][0]),reason='Denied')[0],403)
        with database(self.app.DB) as db:db.execute('UPDATE warehouse_tasks SET assigned_to=NULL WHERE order_id=?',(oid,))
        self.assertEqual(self.post(f'/admin/orders/{oid}/claim')[0],403)
        self.assertEqual(self.post(route,status='packing')[0],403)
        self.login('superadmin')
        for _ in range(2):self.assertEqual(self.post(f'/admin/orders/{oid}/assign',warehouse_id=str(self.accounts['warehouse'][0]),reason='Legacy assignment')[0],303)
        with database(self.app.DB) as db:self.assertEqual(db.execute("SELECT count(*) FROM admin_audit WHERE action='warehouse.assign' AND entity_id=?",(str(oid),)).fetchone()[0],1)
        self.login('warehouse');self.assertEqual(self.request('/buyurtma/'+number)[0],200)

    def test_bulk_archive_stale_replay_and_history(self):
        self.login('operator');data={f'product_{self.pid}':'1'}
        self.assertEqual(self.post('/admin/products/bulk/preview',**data)[0],200)
        key=next(s['bulk_archive']['key'] for s in self.app.SESSIONS.values() if 'bulk_archive' in s)
        self.assertEqual(self.post('/admin/products/bulk/confirm',key=key,reason='Synthetic archival')[0],303)
        self.assertEqual(self.post('/admin/products/bulk/confirm',key=key,reason='Retry')[0],409)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT active FROM catalog_products WHERE id=?',(self.pid,)).fetchone()[0],0)
            self.assertEqual(db.execute('SELECT stock FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],10)
        self.assertEqual(self.post('/admin/products/bulk/preview',**data)[0],200)
        key=next(s['bulk_archive']['key'] for s in self.app.SESSIONS.values() if 'bulk_archive' in s)
        with database(self.app.DB) as db:db.execute('UPDATE catalog_products SET revision=revision+1 WHERE id=?',(self.pid,))
        self.assertEqual(self.post('/admin/products/bulk/confirm',key=key,reason='Stale')[0],409)

    def test_order_codes_snapshot_and_fiscal_separation(self):
        with database(self.app.DB) as db:
            db.execute("UPDATE catalog_products SET mxik='00000000000000000',mxik_status='unverified' WHERE id=?",(self.pid,))
            db.execute("UPDATE product_variants SET barcode='123456789' WHERE id=?",(self.variant,))
        oid,_=self.checkout()
        with database(self.app.DB) as db:
            codes=json.loads(db.execute('SELECT codes_json FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]);self.assertEqual(codes['barcode'],'123456789');self.assertEqual(codes['mxik'],'00000000000000000')
            db.execute("UPDATE catalog_products SET mxik='' WHERE id=?",(self.pid,))
            self.assertEqual(json.loads(db.execute('SELECT codes_json FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]),codes)
            self.assertEqual(db.execute('SELECT fiscal_status FROM orders WHERE id=?',(oid,)).fetchone()[0],'not_configured')
        import admin_reports,sqlite3,time
        def report():
            with database(self.app.DB) as db:
                db.row_factory=sqlite3.Row
                return next(r for r in admin_reports.rows(db,0,int(time.time())+2) if r['id']==self.variant)
        row=report();self.assertEqual((row['pending_qty'],row['pending'],row['reserved_value']),(2,2*self.price,2*self.price))
        self.login('operator');self.assertEqual(self.post(f'/admin/orders/{oid}/status',status='cancelled',note='Synthetic cancellation')[0],303)
        row=report();self.assertEqual((row['cancelled'],row['cancelled_value'],row['pending_qty'],row['reserved_value'],row['net']),(2,2*self.price,0,0,0))

if __name__=='__main__':
    suite=unittest.TestSuite(FinalCatalog(name) for name in FinalCatalog.__dict__ if name.startswith('test_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
