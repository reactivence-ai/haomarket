"""Universal catalogue and later workflow regressions on a disposable DB copy."""
import contextlib
import csv
import io
import json
import sqlite3
import unittest
import uuid
from test_admin import AdminTests
from test_p0 import database


class CommerceTests(AdminTests):
    def fulfill(self,oid,retry=False):
        self.login('operator')
        for state in ('warehouse','packing','shipped','delivered'):
            self.app.RATE_LIMIT.clear()
            if state=='packing':self.login('warehouse')
            self.assertEqual(self.post(f'/admin/orders/{oid}/status',status=state)[0],303)
            if retry:self.assertEqual(self.post(f'/admin/orders/{oid}/status',status=state)[0],409)

    def category(self):
        self.login('superadmin')
        name='Category '+uuid.uuid4().hex[:8]
        self.assertEqual(self.post('/admin/categories',name=name,reason='Category test')[0],303)
        with database(self.app.DB) as db:return db.execute('SELECT id FROM categories WHERE name=?',(name,)).fetchone()[0]

    def test_commerce_01_categories_attributes_and_permissions(self):
        cid=self.category()
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',key='capacity',label='Capacity',kind='number',scope='product',required='1',reason='Required attribute')[0],303)
        self.assertEqual(self.post('/admin/categories',id=str(cid),parent_id=str(cid),name='Cycle',reason='Cycle')[0],409)
        self.login('operator')
        self.assertEqual(self.request('/admin/categories')[0],403)
        self.assertEqual(self.post('/admin/categories',name='Forbidden',reason='Denied')[0],403)
        data=dict(name='Universal electronic device',category_id=str(cid),brand='Example',unit='dona',price='12000',reason='Product test')
        self.assertEqual(self.post('/admin/products',**data)[0],409)
        data['attr:capacity']='256'
        self.assertEqual(self.post('/admin/products',**data)[0],303)
        with database(self.app.DB) as db:
            p=db.execute("SELECT id,attributes_json FROM catalog_products WHERE name=?",(data['name'],)).fetchone()
            self.assertEqual(json.loads(p[1]),{'capacity':'256'})
        self.assertEqual(self.request(f'/mahsulot/test-{p[0]}')[0],404)
        self.assertTrue('256' in self.request(f'/admin/products?edit={p[0]}')[1])

    def test_commerce_02_variant_price_snapshot_and_archive(self):
        self.login('operator');sku='SKU-'+uuid.uuid4().hex[:10]
        data=dict(id=str(self.variant),sku=sku,label='256 GB / Wi-Fi',price='180000',active='1',reason='Variant price')
        self.assertEqual(self.post(f'/admin/products/{self.pid}/variants',**data)[0],303)
        oid,number=self.checkout(2)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT total FROM orders WHERE id=?',(oid,)).fetchone()[0],36000000)
            snapshot=db.execute('SELECT sku,variant_label,unit_price FROM order_items WHERE order_id=?',(oid,)).fetchone()
            self.assertEqual(snapshot,(sku,'256 GB / Wi-Fi',18000000))
        self.login('operator');data.update(price='200000',label='Renamed',active='0')
        self.assertEqual(self.post(f'/admin/products/{self.pid}/variants',**data)[0],303)
        with database(self.app.DB) as db:self.assertEqual(snapshot,db.execute('SELECT sku,variant_label,unit_price FROM order_items WHERE order_id=?',(oid,)).fetchone())
        self.login()
        self.assertEqual(self.post(f'/savat/{self.pid}',variant_id=str(self.variant),quantity='1')[0],422)

    def image_upload(self,data,filename='image.png'):
        boundary='SyntheticUploadBoundary'
        body=(f'--{boundary}\r\nContent-Disposition: form-data; name="_token"\r\n\r\n{self.csrf}\r\n--{boundary}\r\nContent-Disposition: form-data; name="reason"\r\n\r\nPhoto test\r\n--{boundary}\r\nContent-Disposition: form-data; name="image_file"; filename="{filename}"\r\nContent-Type: image/png\r\n\r\n').encode()+data+f'\r\n--{boundary}--\r\n'.encode()
        return self.request(f'/admin/products/{self.pid}/images',raw=body,method='POST',content_type='multipart/form-data; boundary='+boundary)

    def test_commerce_03_safe_gallery_and_confirmation(self):
        from PIL import Image
        out=io.BytesIO();Image.new('RGB',(32,32),'green').save(out,format='PNG')
        self.login('customer');self.assertEqual(self.image_upload(out.getvalue())[0],403)
        self.login('operator');self.assertEqual(self.image_upload(b'not an image')[0],409)
        self.assertEqual(self.image_upload(out.getvalue(),'../../escape.php')[0],303)
        with database(self.app.DB) as db:photo=db.execute('SELECT id,path,confirmed FROM product_images WHERE product_id=?',(self.pid,)).fetchone()
        self.assertEqual(photo[2],0);self.assertTrue(photo[1].startswith('/assets/products/uploads/'));self.assertTrue(photo[1].endswith('.webp'))
        page=self.request(f'/mahsulot/test-{self.pid}')[1];self.assertTrue(photo[1] not in page)
        self.assertEqual(self.post(f'/admin/products/{self.pid}/images/{photo[0]}',position='0',confirmed='1',primary='1',evidence='Synthetic image created by test; matches test fixture',reason='Permission and identity confirmed')[0],303)
        self.assertTrue(photo[1] in self.request(f'/mahsulot/test-{self.pid}')[1])
        self.assertTrue(photo[1] in self.request('/katalog?q=P1')[1])

    def test_commerce_04_import_preview_atomic_and_replay(self):
        cid=self.category();self.login('operator')
        columns=['name','category_id','sku','price','brand','unit','source','description','attributes','variant_attributes']
        sku='IMPORT-'+uuid.uuid4().hex[:8]
        text=io.StringIO();writer=csv.writer(text);writer.writerow(columns);writer.writerow(['Imported product',cid,sku,'45000','Brand','dona','Supplier','Description','{}','{}'])
        self.assertEqual(self.post('/admin/import/preview',csv=text.getvalue())[0],303)
        with database(self.app.DB) as db:self.assertFalse(db.execute('SELECT 1 FROM product_variants WHERE sku=?',(sku,)).fetchone())
        import re
        page=self.request('/admin/import')[1];key=re.search(r'name="key" value="([^"]+)"',page).group(1)
        for _ in range(2):self.assertEqual(self.post('/admin/import/confirm',key=key,reason='Approved preview')[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM product_variants WHERE sku=?',(sku,)).fetchone()[0],1)
            self.assertEqual(db.execute('SELECT p.active,v.stock FROM product_variants v JOIN catalog_products p ON p.id=v.product_id WHERE v.sku=?',(sku,)).fetchone(),(0,0))
        self.assertEqual(self.post('/admin/import/preview',csv=text.getvalue())[0],303)
        self.assertTrue('SKU takrorlangan' in self.request('/admin/import')[1])

    def test_commerce_05_stock_replay_stale_and_reserved(self):
        self.login('warehouse')
        key=uuid.uuid4().hex
        data=dict(kind='receipt',quantity='3',expected_stock='10',key=key,reason='Incoming stock')
        for _ in range(2):self.assertEqual(self.post(f'/admin/variants/{self.variant}/stock',**data)[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],13)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM inventory_movements WHERE operation_key=?',(key,)).fetchone()[0],1)
        data['quantity']='4';self.assertEqual(self.post(f'/admin/variants/{self.variant}/stock',**data)[0],409)
        data['key']=uuid.uuid4().hex;self.assertEqual(self.post(f'/admin/variants/{self.variant}/stock',**data)[0],409)
        oid,_=self.checkout(2);self.login('warehouse')
        self.assertEqual(self.post(f'/admin/variants/{self.variant}/stock',kind='adjustment',quantity='-12',expected_stock='13',key=uuid.uuid4().hex,reason='Below reserve')[0],409)

    def test_commerce_06_return_replay_quantity_and_history(self):
        oid,number=self.checkout(2)
        self.login('operator')
        self.fulfill(oid)
        self.login('operator')
        with database(self.app.DB) as db:item=db.execute('SELECT id FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]
        data=dict(quantity='1',restock='1',reason='Customer return',key=uuid.uuid4().hex)
        self.assertEqual(self.post(f'/admin/items/{item}/return',**data)[0],403)
        self.login('warehouse')
        for _ in range(2):self.assertEqual(self.post(f'/admin/items/{item}/return',**data)[0],303)
        data.update(key=uuid.uuid4().hex,quantity='2');self.assertEqual(self.post(f'/admin/items/{item}/return',**data)[0],409)
        data.update(key=uuid.uuid4().hex,quantity='1',restock='0');self.assertEqual(self.post(f'/admin/items/{item}/return',**data)[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(9,0))
            self.assertEqual(db.execute('SELECT SUM(quantity) FROM returns WHERE order_item_id=?',(item,)).fetchone()[0],2)
            self.assertEqual(db.execute('SELECT quantity FROM order_items WHERE id=?',(item,)).fetchone()[0],2)
        self.login();self.assertTrue('qaytarilgan 2 / 2' in self.request('/buyurtma/'+number)[1])

    def test_commerce_07_complete_catalog_stock_sale_refund_reports(self):
        from PIL import Image
        import time
        import admin_reports
        cid=self.category();self.login('operator')
        name='End to end '+uuid.uuid4().hex[:8];sku='E2E-'+uuid.uuid4().hex[:8]
        self.assertEqual(self.post('/admin/products',name=name,category_id=str(cid),brand='Test Brand',unit='dona',price='22500',active='1',reason='Full flow')[0],303)
        with database(self.app.DB) as db:self.pid=db.execute('SELECT id FROM catalog_products WHERE name=?',(name,)).fetchone()[0]
        self.assertEqual(self.post(f'/admin/products/{self.pid}/variants',sku=sku,label='Universal variant',price='22500',active='1',reason='Full flow')[0],303)
        with database(self.app.DB) as db:self.variant=db.execute('SELECT id FROM product_variants WHERE sku=?',(sku,)).fetchone()[0]
        image=io.BytesIO();Image.new('RGB',(24,24),'blue').save(image,'PNG')
        self.assertEqual(self.image_upload(image.getvalue())[0],303)
        with database(self.app.DB) as db:photo=db.execute('SELECT id,path FROM product_images WHERE product_id=?',(self.pid,)).fetchone()
        self.assertEqual(self.post(f'/admin/products/{self.pid}/images/{photo[0]}',position='0',confirmed='1',evidence='Synthetic image created by test; matches test fixture',reason='Test image approved')[0],303)
        with database(self.app.DB) as db:revision=db.execute('SELECT revision FROM catalog_products WHERE id=?',(self.pid,)).fetchone()[0]
        self.assertEqual(self.post(f'/admin/products/{self.pid}',unified='1',revision=str(revision),category_id=str(cid),name=name,unit='dona',description='Synthetic workflow product',mxik_status='unverified',trade_state='allowed',trade_evidence='Synthetic fixture only',intent='publish')[0],200)
        self.login('warehouse')
        self.assertEqual(self.post(f'/admin/variants/{self.variant}/stock',kind='receipt',quantity='3',expected_stock='0',key=uuid.uuid4().hex,reason='First receipt')[0],303)
        self.assertTrue(photo[1] in self.request('/katalog?q=End')[1])
        self.login();self.assertEqual(self.post(f'/sevimlilar/{self.pid}')[0],303)
        self.assertTrue(photo[1] in self.request('/sevimlilar')[1])
        oid,number=self.checkout(2);self.login('operator')
        self.assertEqual(self.post(f'/admin/orders/{oid}/cash',key=uuid.uuid4().hex,reason='Too early')[0],409)
        self.fulfill(oid)
        self.login('operator')
        cashkey=uuid.uuid4().hex
        for _ in range(2):self.assertEqual(self.post(f'/admin/orders/{oid}/cash',key=cashkey,reason='Cash received')[0],303)
        self.login();self.assertTrue('paid' in self.request('/buyurtma/'+number)[1])
        with database(self.app.DB) as db:item=db.execute('SELECT id FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]
        self.login('warehouse');self.assertEqual(self.post(f'/admin/items/{item}/return',quantity='1',restock='1',key=uuid.uuid4().hex,reason='Return one')[0],303)
        with database(self.app.DB) as db:rid=db.execute('SELECT id FROM returns WHERE order_item_id=?',(item,)).fetchone()[0]
        self.login('operator');refundkey=uuid.uuid4().hex
        for _ in range(2):self.assertEqual(self.post(f'/admin/returns/{rid}/refund',key=refundkey,reason='Cash refunded')[0],303)
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            report=next(r for r in admin_reports.rows(db,0,int(time.time())+10) if r['id']==self.variant)
            self.assertEqual((report['sold'],report['returned'],report['net'],report['stock'],report['reserved']),(2,1,2250000,2,0))
            db.execute("INSERT INTO payments(order_id,provider,amount,status,created_at,updated_at,paid_at) SELECT order_id,provider,amount,status,created_at,updated_at,paid_at FROM payments WHERE order_id=?",(oid,))
            report=next(r for r in admin_reports.rows(db,0,int(time.time())+10) if r['id']==self.variant)
            self.assertEqual((report['sold'],report['net']),(2,2250000))
        cancelled,cancel_number=self.checkout(1)
        self.assertEqual(self.post('/buyurtma/'+cancel_number+'/bekor-qilish')[0],303)
        self.app.RATE_LIMIT.clear()  # This long synthetic flow is not a login-rate-limit test.
        unpaid,_=self.checkout(1)
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            report=next(r for r in admin_reports.rows(db,0,int(time.time())+10) if r['id']==self.variant)
            self.assertEqual((report['sold'],report['net'],report['pending']),(2,2250000,2250000))
            old=next(r for r in admin_reports.rows(db,0,1) if r['id']==self.variant)
            self.assertTrue(old['unsold'])
        self.login('warehouse');page=self.request('/admin/reports')[1]
        self.assertTrue('Tasdiqlangan sof tushum:' not in page)
        self.login('operator');self.assertEqual(self.request('/admin/reports')[0],200)
        self.assertEqual(self.request('/admin/reports?from=2026-10-01&to=2026-09-01')[0],422)


    def test_commerce_08_category_filters_and_editorial_settings(self):
        cid=self.category()
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',key='type',label='Type',kind='choice',scope='product',choices='Tablet,Phone',reason='Filter test')[0],303)
        self.login('operator')
        self.assertEqual(self.post(f'/admin/products/{self.pid}',category_id=str(cid),**{'attr:type':'Tablet'},reason='Category assignment')[0],303)
        self.assertTrue('P1 Test Product' in self.request(f'/katalog?category_id={cid}&attr:type=Tablet')[1])
        self.assertTrue('P1 Test Product' not in self.request(f'/katalog?category_id={cid}&attr:type=Phone')[1])
        self.assertEqual(self.request('/admin/settings')[0],403)
        self.assertEqual(self.request('/admin/audit?format=csv')[0],403)
        self.assertEqual(self.post('/admin/settings',revision='0',reason='Denied')[0],403)
        self.login('superadmin')
        with database(self.app.DB) as db:revision=db.execute('SELECT revision FROM site_settings').fetchone()[0]
        data=dict(revision=str(revision),reason='Approved synthetic text',catalog_notice='<script>Example</script>',terms='Synthetic test terms',delivery_notice='Test delivery information')
        self.assertEqual(self.post('/admin/settings',**data)[0],303)
        self.assertEqual(self.post('/admin/settings',**data)[0],409)
        self.assertTrue('&lt;script&gt;Example&lt;/script&gt;' in self.request('/katalog')[1])
        self.assertTrue('Synthetic test terms' in self.request('/shartlar')[1])
        self.assertEqual(self.request('/maxfiylik')[0],404)
        self.assertEqual(self.request('/admin/users?q=no-such-account')[0],200)
        self.assertEqual(self.request('/admin/audit?q=settings.update')[0],200)
        status,export,headers=self.request('/admin/audit?q=settings.update&format=csv')
        self.assertEqual(status,200)
        self.assertTrue('text/csv' in headers['Content-Type'])
        self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertTrue('settings.update' in export)

    def test_commerce_09_required_variant_stays_unavailable_until_valid(self):
        cid=self.category()
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',key='capacity',label='Capacity',kind='number',scope='variant',required='1',reason='Required variant')[0],303)
        self.login('operator')
        name='Required variant '+uuid.uuid4().hex[:8]
        self.assertEqual(self.post('/admin/products',name=name,category_id=str(cid),price='1000',active='1',reason='Required variant product')[0],303)
        with database(self.app.DB) as db:
            pid=db.execute('SELECT id FROM catalog_products WHERE name=?',(name,)).fetchone()[0]
            vid,active=db.execute('SELECT id,active FROM product_variants WHERE product_id=?',(pid,)).fetchone()
            self.assertEqual(active,0)
        data=dict(id=str(vid),sku='REQUIRED-'+str(vid),label='Capacity variant',active='1',reason='Variant activation')
        self.assertEqual(self.post(f'/admin/products/{pid}/variants',**data)[0],409)
        self.assertEqual(self.post(f'/admin/products/{pid}/variants',**data,**{'attr:capacity':'256'})[0],303)


if __name__=='__main__':
    suite=unittest.TestSuite(CommerceTests(n) for n in sorted(dir(CommerceTests)) if n.startswith('test_commerce_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
