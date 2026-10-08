"""New catalogue requirements, existing accounts only, copied database."""
import json
import sqlite3
import unittest
import time
import uuid
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database


class Stages(ExistingFixture,CommerceTests):
    def test_report_filters_payment_refund_and_unpaid_are_separate(self):
        cid=self.category()
        with database(self.app.DB) as db:db.execute('UPDATE catalog_products SET category_id=? WHERE id=?',(cid,self.pid))
        oid,_=self.checkout(2);self.fulfill(oid)
        self.login('operator');self.assertEqual(self.post(f'/admin/orders/{oid}/cash',key=uuid.uuid4().hex,reason='Test cash receipt')[0],303)
        with database(self.app.DB) as db:item=db.execute('SELECT id FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]
        self.login('warehouse');self.assertEqual(self.post(f'/admin/items/{item}/return',quantity='1',restock='1',key=uuid.uuid4().hex,reason='Physical return')[0],303)
        with database(self.app.DB) as db:rid=db.execute('SELECT id FROM returns WHERE order_item_id=?',(item,)).fetchone()[0]
        self.login('operator');self.assertEqual(self.post(f'/admin/returns/{rid}/refund',key=uuid.uuid4().hex,reason='Test cash refund')[0],303)
        pending,_=self.checkout(1)
        cancelled,_=self.checkout(1);self.login('operator');self.assertEqual(self.post(f'/admin/orders/{cancelled}/status',status='cancelled',note='Test cancellation')[0],303)
        import admin_reports
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row;end=int(time.time())+1
            result=admin_reports.order_summary(db,0,end,cid,self.pid)
            paid=db.execute('SELECT total FROM orders WHERE id=?',(oid,)).fetchone()[0]
            unpaid=db.execute('SELECT total FROM orders WHERE id=?',(pending,)).fetchone()[0]
            refund=db.execute("SELECT SUM(pe.amount) FROM payment_events pe JOIN payments p ON p.id=pe.payment_id WHERE p.order_id=? AND pe.new_status='refunded'",(oid,)).fetchone()[0]
            self.assertEqual((result['paid'],result['pending'],result['refunds'],result['net'],result['returned']),(paid,unpaid,refund,paid-refund,1))
            self.assertEqual(result['states'],{'delivered':1,'new':1,'cancelled':1})
            self.assertEqual(admin_reports.order_summary(db,0,end,cid,self.pid,self.accounts['warehouse'][0])['states'],{'delivered':1})
            self.assertEqual(admin_reports.order_summary(db,0,end,cid,self.pid,999999)['paid'],0)
            self.assertEqual(len(admin_reports.rows(db,0,end,cid,self.pid)),1)
            self.assertEqual(admin_reports.rows(db,0,end,cid,999999),[])
        self.login('warehouse');status,body,*_=self.request('/admin/reports?staff_id=999999&product_id='+str(self.pid));self.assertEqual(status,200)
        self.assertTrue('data-order-summary' in body and 'name="staff_id"' not in body and 'Tasdiqlangan to‘lovlar:' not in body)

    def test_remove_draft_image_keeps_file_and_audit(self):
        self.login('operator')
        import io
        from PIL import Image
        data=io.BytesIO();Image.new('RGB',(80,80),'green').save(data,format='PNG')
        self.assertEqual(self.image_upload(data.getvalue())[0],303)
        with database(self.app.DB) as db:
            iid,path=db.execute('SELECT id,path FROM product_images WHERE product_id=?',(self.pid,)).fetchone()
            db.execute('UPDATE catalog_products SET active=0 WHERE id=?',(self.pid,))
        self.assertEqual(self.post(f'/admin/products/{self.pid}/images/{iid}',remove='1')[0],303)
        self.assertTrue((self.root/path.lstrip('/')).is_file())
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM product_images WHERE id=?',(iid,)).fetchone()[0],0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM admin_audit WHERE action='image.remove' AND entity_id=?",(str(iid),)).fetchone()[0],1)

    def test_variant_error_retains_values_and_database(self):
        self.login('operator')
        route=f'/admin/products/{self.pid}/variants'
        self.assertEqual(self.post(route,id=str(self.variant),sku='KEPT-SKU',label='Existing',price='123',active='1')[0],303)
        status,body,*_=self.post(route,sku='KEPT-SKU',label='Keep this name',price='456',barcode='ABCD',active='1')
        self.assertEqual(status,422);self.assertTrue(all(s in body for s in ('value="Keep this name"','value="456"','value="ABCD"')),'Variant inputs must survive validation')
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM product_variants WHERE product_id=?',(self.pid,)).fetchone()[0],1)
        status,body,*_=self.post(route,id=str(self.variant),sku='KEPT-SKU',label='Existing',price='not-number',active='1')
        self.assertEqual(status,422);self.assertTrue('value="not-number"' in body and 'Narxni butun' in body)

    def test_multiple_selection_unit_inheritance_and_validation(self):
        cid=self.category();self.login('product_admin')
        for data in [dict(key='materials',label='Materiallar',kind='multichoice',choices='Paxta,Jun'),dict(key='weight',label='Vazn',kind='number',unit='kg')]:
            self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',scope='product',required='1',**data)[0],303)
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            child=db.execute('INSERT INTO categories(name,parent_id) VALUES(?,?)',('Child',cid)).lastrowid
            self.assertEqual(json.loads(self.app.commerce.attributes(db,child,'product',{'materials':'Jun, Paxta','weight':'1.25'})),{'materials':'Paxta, Jun','weight':'1.25'})
            for values in ({'materials':'Unknown','weight':'1'},{'materials':'Paxta,Paxta','weight':'1'},{'materials':'Paxta','weight':'NaN'},{'weight':'1'}):
                with self.assertRaises(ValueError):self.app.commerce.attributes(db,child,'product',values)
            self.assertEqual(next(f for f in self.app.commerce.fields_for(db,child,'product') if f['key']=='weight')['unit'],'kg')
        self.login('operator');page=self.request(f'/admin/products?edit=new&form_category={child}')[1]
        self.assertIn('multiple size=4',page);self.assertIn('Vazn (kg)',page)

    def test_category_change_keeps_draft_and_variant_properties(self):
        cid=self.category();self.login('product_admin')
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',key='brand',label='Brend',kind='text',scope='product')[0],303)
        self.login('operator')
        data=dict(unified='1',draft_key='stage-draft',category_id=str(cid),intent='draft',mxik_status='unverified',trade_state='review',name='Kept draft',unit='dona',revision='0',**{'attr:brand':'Old brand'})
        status,body,*_=self.post('/admin/products',**data);self.assertEqual(status,200);pid=json.loads(body)['id']
        with database(self.app.DB) as db:
            other=db.execute("INSERT INTO categories(name) VALUES('Incompatible')").lastrowid
            before=db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone()
        data.update(category_id=str(other),revision='1');data.pop('attr:brand')
        self.assertEqual(self.post(f'/admin/products/{pid}',**data)[0],422)
        with database(self.app.DB) as db:self.assertEqual(before,db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone())

    def test_schema_migration_repeat_retains_existing_ids_and_values(self):
        with database(self.app.DB) as db:
            tables=('users','orders','order_events','catalog_products','product_variants')
            # Existing schema names are discovered; no invented history table.
            available={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            before={t:db.execute('SELECT * FROM '+t+' ORDER BY rowid').fetchall() for t in tables if t in available}
            self.app.commerce.migrate(db);self.app.commerce.migrate(db)
            for t,rows in before.items():self.assertEqual(rows,db.execute('SELECT * FROM '+t+' ORDER BY rowid').fetchall())


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Stages(n) for n in vars(Stages) if n.startswith('test_')))
    raise SystemExit(not result.wasSuccessful())
