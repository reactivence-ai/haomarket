"""Action-level regression, existing accounts only, per-test database copies."""
import concurrent.futures
import io
import json
import sqlite3
import time
import unittest
import uuid
from PIL import Image
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_click import ClickTests
from test_p0 import database


class PanelAudit(ExistingFixture,CommerceTests,ClickTests):
    def test_uploaded_webp_has_image_mime_without_windows_registry(self):
        from unittest.mock import patch
        self.login('operator');out=io.BytesIO();Image.new('RGB',(30,40),'blue').save(out,'PNG')
        self.assertEqual(self.image_upload(out.getvalue())[0],303)
        with database(self.app.DB) as db:route=db.execute('SELECT path FROM product_images WHERE product_id=?',(self.pid,)).fetchone()[0]
        with patch.object(self.app.mimetypes,'guess_type',return_value=(None,None)):
            for method in ('GET','HEAD'):
                status,_,headers=self.request(route,method=method)
                self.assertEqual(status,200);self.assertEqual(headers['Content-Type'],'image/webp')

    def test_image_replacement_revokes_approval_and_preserves_original_file(self):
        from pathlib import Path
        self.login('operator');out=io.BytesIO();Image.new('RGB',(30,40),'blue').save(out,'PNG')
        self.assertEqual(self.image_upload(out.getvalue())[0],303)
        with database(self.app.DB) as db:old=db.execute('SELECT id,path FROM product_images WHERE product_id=?',(self.pid,)).fetchone()
        route=f'/admin/products/{self.pid}/images/{old[0]}'
        self.assertEqual(self.post(route,confirmed='1',evidence='Synthetic unit fixture approval',primary='1')[0],303)
        out=io.BytesIO();Image.new('RGB',(40,30),'green').save(out,'PNG');boundary='ReplaceImageTest'
        values={'_token':self.csrf,'confirmed':'1','primary':'1','evidence':'DEMO synthetic illustration; replacement'}
        body=''.join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k,v in values.items()).encode()
        body+=f'--{boundary}\r\nContent-Disposition: form-data; name="image_file"; filename="new.png"\r\nContent-Type: image/png\r\n\r\n'.encode()+out.getvalue()+f'\r\n--{boundary}--\r\n'.encode()
        self.assertEqual(self.request(route,raw=body,method='POST',content_type='multipart/form-data; boundary='+boundary)[0],303)
        with database(self.app.DB) as db:
            new=db.execute('SELECT path,confirmed,confirmed_at,confirmed_by FROM product_images WHERE id=?',(old[0],)).fetchone()
            self.assertEqual(db.execute('SELECT COUNT(*) FROM product_images WHERE product_id=?',(self.pid,)).fetchone()[0],1)
        self.assertNotEqual(new[0],old[1]);self.assertEqual(new[1:],(0,None,None))
        self.assertTrue((self.root/old[1].lstrip('/')).is_file());self.assertTrue((self.root/new[0].lstrip('/')).is_file())

    def test_audit_01_all_write_permissions_and_navigation(self):
        endpoints=[('/admin/categories',{'superadmin','product_admin'}),('/admin/categories/99999/attributes',{'superadmin','product_admin'}),('/admin/settings',{'superadmin'}),
          ('/admin/users',{'superadmin'}),(f'/admin/users/{self.accounts["operator"][0]}',{'superadmin'}),
          ('/admin/import/confirm',{'superadmin','operator'}),
          ('/admin/products',{'superadmin','operator'}),('/admin/import/preview',{'superadmin','operator'}),
          (f'/admin/products/{self.pid}/variants',{'superadmin','operator'}),
          (f'/admin/products/{self.pid}/images/999999',{'superadmin','operator'}),
          (f'/admin/variants/{self.variant}/stock',{'superadmin','warehouse'}),
          ('/admin/items/999999/return',{'superadmin','warehouse'}),
          ('/admin/orders/999999/cash',{'superadmin','operator'}),
          ('/admin/returns/999999/refund',{'superadmin','operator'})]
        for role in self.accounts:
            self.app.RATE_LIMIT.clear();self.login(role)
            for endpoint,allowed in endpoints:
                if role not in allowed:
                    self.assertEqual(self.post(endpoint,reason='Denied',revision='0')[0],403,(role,endpoint))
            if role=='operator':
                page=self.request('/admin?view=warehouse')[1]
                self.assertFalse('/stock"' in page)
                self.assertTrue('Buyurtmalar' in page)
        self.login('operator');self.assertEqual(self.post(f'/admin/products/{self.pid}',_token='bad',reason='CSRF')[0],403)

    def test_audit_02_gallery_evidence_order_replay_and_revocation(self):
        self.login('operator');out=io.BytesIO();Image.new('RGB',(20,20),'blue').save(out,'PNG')
        for _ in range(2):self.assertEqual(self.image_upload(out.getvalue())[0],303)
        with database(self.app.DB) as db:photos=db.execute('SELECT id,path FROM product_images WHERE product_id=? ORDER BY id',(self.pid,)).fetchall()
        route=f'/admin/products/{self.pid}/images/{photos[1][0]}'
        self.assertEqual(self.post(route,confirmed='1',reason='Unknown rights')[0],409)
        data=dict(confirmed='1',primary='1',position='8',evidence='Synthetic test image made here; matches synthetic product',reason='Known test rights')
        self.assertEqual(self.post(route,**data)[0],303)
        with database(self.app.DB) as db:before=db.execute('SELECT id,position,confirmed_at,confirmed_by FROM product_images WHERE product_id=? ORDER BY id',(self.pid,)).fetchall()
        self.assertEqual(self.post(route,**data)[0],303)
        with database(self.app.DB) as db:self.assertEqual(before,db.execute('SELECT id,position,confirmed_at,confirmed_by FROM product_images WHERE product_id=? ORDER BY id',(self.pid,)).fetchall())
        self.login();self.add()
        for page in ('/katalog?q=P1',f'/mahsulot/test-{self.pid}','/savat'):
            self.assertTrue(photos[1][1] in self.request(page)[1])
        self.login('operator');self.assertEqual(self.post(route,position='0',confirmed='0',reason='Revoke')[0],303)
        self.assertFalse(photos[1][1] in self.request(f'/mahsulot/test-{self.pid}')[1])
        self.assertEqual(self.post(route,position='-1',reason='Invalid')[0],409)

    def test_audit_03_category_rename_inheritance_and_archive(self):
        cid=self.category();self.login('operator')
        self.assertEqual(self.post(f'/admin/products/{self.pid}',category_id=str(cid),reason='Assign category')[0],303)
        self.login('superadmin');name='Renamed '+uuid.uuid4().hex[:8]
        self.assertEqual(self.post('/admin/categories',id=str(cid),name=name,reason='Rename')[0],303)
        self.assertTrue(name in self.request(f'/mahsulot/test-{self.pid}')[1])
        self.login('operator');self.assertEqual(self.post(f'/admin/products/{self.pid}',active='0',reason='Archive')[0],303)
        self.assertEqual(self.request(f'/mahsulot/test-{self.pid}')[0],404)
        self.assertEqual(self.post(f'/admin/products/{self.pid}',active='1',reason='Restore')[0],409)
        self.assertEqual(self.request(f'/mahsulot/test-{self.pid}')[0],404)

    def test_audit_04_status_retry_cash_return_and_report_sql(self):
        oid,number=self.checkout(3);self.login('operator')
        self.fulfill(oid, retry=True)
        self.login('operator')
        self.app.RATE_LIMIT.clear();key=uuid.uuid4().hex
        for _ in range(2):self.assertEqual(self.post(f'/admin/orders/{oid}/cash',key=key,reason='Test cash receipt')[0],303)
        self.assertEqual(self.post(f'/admin/orders/{oid}/cash',key=uuid.uuid4().hex,reason='Duplicate with new key')[0],409)
        with database(self.app.DB) as db:item=db.execute('SELECT id FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]
        self.login('warehouse');key=uuid.uuid4().hex
        for _ in range(2):self.assertEqual(self.post(f'/admin/items/{item}/return',quantity='1',restock='0',key=key,reason='Quarantine')[0],303)
        with database(self.app.DB) as db:rid=db.execute('SELECT id FROM returns WHERE order_item_id=?',(item,)).fetchone()[0]
        self.login('operator');key=uuid.uuid4().hex
        for _ in range(2):self.assertEqual(self.post(f'/admin/returns/{rid}/refund',key=key,reason='Cash return receipt')[0],303)
        import admin_reports
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            row=next(r for r in admin_reports.rows(db,0,int(time.time())+1) if r['id']==self.variant)
            sold=db.execute('SELECT SUM(quantity) FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]
            paid=db.execute('SELECT amount FROM payments WHERE order_id=?',(oid,)).fetchone()[0]
            refund=db.execute("SELECT SUM(amount) FROM payment_events WHERE new_status='refunded' AND payment_id IN (SELECT id FROM payments WHERE order_id=?)",(oid,)).fetchone()[0]
            self.assertEqual((row['sold'],row['net'],row['returned'],row['shipped'],row['stock'],row['reserved']),(sold,paid-refund,1,3,7,0))

    def test_audit_05_settings_long_text_and_csv_formula(self):
        self.login('superadmin')
        with database(self.app.DB) as db:revision=db.execute('SELECT revision FROM site_settings').fetchone()[0]
        data=dict(revision=str(revision),reason='=1+1',catalog_notice='Click test notice approved',delivery_notice='14 kun test delivery statement',terms='<script>not executable</script>')
        self.assertEqual(self.post('/admin/settings',**data)[0],303)
        self.assertTrue('Click test notice approved' in self.request('/katalog')[1])
        self.assertTrue('&lt;script&gt;' in self.request('/shartlar')[1])
        export=self.request('/admin/audit?q=settings.update&format=csv')[1];self.assertTrue("'=1+1" in export)
        self.login();self.add();self.assertTrue('14 kun test delivery statement' in self.request('/rasmiylashtirish')[1])
        self.login('superadmin');data.update(revision=str(revision+1),terms='\u0414'*10000,privacy='\u0414'*10000,returns='\u0414'*10000)
        self.assertEqual(self.post('/admin/settings',**data)[0],303)

    def test_audit_06_existing_users_block_restore_and_last_admin(self):
        self.login('superadmin');uid=self.accounts['operator'][0]
        for state in ('blocked','active'):
            self.assertEqual(self.post(f'/admin/users/{uid}',role='operator',status=state,reason='Audit existing account')[0],303)
        self.assertEqual(self.post(f'/admin/users/{self.accounts["superadmin"][0]}',role='customer',status='active',reason='Last admin')[0],409)
        for role in ('warehouse','operator'):
            self.assertEqual(self.post(f'/admin/users/{uid}',role=role,status='active',reason='Existing role reassignment')[0],303)
        with database(self.app.DB) as db:self.assertTrue(db.execute('SELECT * FROM users ORDER BY id').fetchall()==self.user_snapshot,'Existing account rows changed')

    def test_audit_07_parallel_stock_replay(self):
        import commerce
        key=uuid.uuid4().hex;actor=self.accounts['warehouse'][0]
        def apply():
            with database(self.app.DB) as db:
                db.row_factory=sqlite3.Row;db.execute('BEGIN IMMEDIATE')
                self.app.require_permission(db,{'id':actor},'warehouse.manage')
                commerce.move_stock(db,actor,self.variant,'receipt',2,'Concurrent receipt',key,10,self.app.record_audit,self.app.sync_inventory)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(lambda _:apply(),range(2)))
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],12)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM inventory_movements WHERE operation_key=?',(key,)).fetchone()[0],1)

    def test_audit_08_click_duplicate_payment_and_binding(self):
        oid,_,amount=self.pending()
        prepare=self.callback(self.form(oid,amount));tid=prepare['merchant_prepare_id']
        self.assertEqual(prepare['error'],0)
        other,_,other_amount=self.pending()
        self.assertEqual(self.callback(self.form(other,other_amount,'1',tid))['error'],-6)
        self.assertEqual(self.callback(self.form(oid,amount+'1'))['error'],-2)
        self.assertEqual(self.callback(self.form(oid,amount,'1',tid))['error'],0)
        with database(self.app.DB) as db:
            db.execute("INSERT INTO payments(order_id,provider,amount,status,created_at,updated_at) SELECT order_id,provider,amount,'pending',created_at,updated_at FROM payments WHERE order_id=?",(oid,))
        import hashlib
        f=self.form(oid,amount);f['click_trans_id']='56799'
        f['sign_string']=hashlib.md5(('56799'+'1234'+'synthetic-click-secret'+str(oid)+amount+'0'+f['sign_time']).encode()).hexdigest()
        self.assertEqual(self.callback(f)['error'],-4)

    def test_audit_09_click_parallel_complete(self):
        oid,_,amount=self.pending();tid=self.callback(self.form(oid,amount))['merchant_prepare_id'];f=self.form(oid,amount,'1',tid)
        def complete():
            with database(self.app.DB) as db:
                db.row_factory=sqlite3.Row;db.execute('BEGIN IMMEDIATE')
                return self.app.click_payments.callback(db,f,'1','1234','synthetic-click-secret',self.app.change_order_status)['error']
        with concurrent.futures.ThreadPoolExecutor(2) as pool:results=list(pool.map(lambda _:complete(),range(2)))
        self.assertEqual(sorted(results),[-4,0])
        with database(self.app.DB) as db:self.assertEqual(db.execute("SELECT COUNT(*) FROM payment_events WHERE new_status='paid' AND payment_id IN (SELECT id FROM payments WHERE order_id=?)",(oid,)).fetchone()[0],1)

    def test_audit_10_unicode_import_and_migration_preserves_rows(self):
        import csv
        cid=self.category();self.login('operator')
        text=io.StringIO();writer=csv.writer(text)
        writer.writerow(['name','category_id','sku','price','brand','unit','source','description','attributes','variant_attributes'])
        for i in range(8):writer.writerow(['Unicode item',cid,'UNICODE-'+str(i),'1000','Test','dona','','\u0414'*4000,'{}','{}'])
        self.assertEqual(self.post('/admin/import/preview',csv=text.getvalue())[0],303)
        self.assertFalse('role="alert"' in self.request('/admin/import')[1])
        with database(self.app.DB) as db:
            before={table:db.execute('SELECT * FROM "'+table+'" ORDER BY rowid').fetchall() for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        self.app.setup_db();self.app.setup_db()
        with database(self.app.DB) as db:
            for table,rows in before.items():self.assertTrue(rows==db.execute('SELECT * FROM "'+table+'" ORDER BY rowid').fetchall(),'Migration changed existing table '+table)

    def test_audit_11_schema_change_cannot_break_live_variants(self):
        cid=self.category();self.login('operator')
        self.assertEqual(self.post(f'/admin/products/{self.pid}',category_id=str(cid),reason='Initial category')[0],303)
        self.login('superadmin')
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',key='required_later',label='Required later',kind='number',scope='variant',required='1',reason='Would invalidate active variant')[0],422)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM category_attributes WHERE category_id=?',(cid,)).fetchone()[0],0)
        other=self.category()
        self.assertEqual(self.post(f'/admin/categories/{other}/attributes',key='capacity',label='Capacity',kind='number',scope='variant',required='1',reason='Required in new category')[0],303)
        self.login('operator')
        self.assertEqual(self.post(f'/admin/products/{self.pid}',category_id=str(other),reason='Would invalidate category switch')[0],409)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT category_id FROM catalog_products WHERE id=?',(self.pid,)).fetchone()[0],cid)


if __name__=='__main__':
    names=[n for n in unittest.defaultTestLoader.getTestCaseNames(PanelAudit) if n.startswith(('test_audit_','test_commerce_','test_click_'))]
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(PanelAudit(n) for n in names))
    raise SystemExit(not result.wasSuccessful())
