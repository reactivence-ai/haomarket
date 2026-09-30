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
    def category(self):
        self.login('superadmin')
        name='Category '+uuid.uuid4().hex[:8]
        self.assertEqual(self.post('/admin/categories',name=name,reason='Category test')[0],303)
        with database(self.app.DB) as db:return db.execute('SELECT id FROM categories WHERE name=?',(name,)).fetchone()[0]

    def test_commerce_01_categories_attributes_and_permissions(self):
        cid=self.category()
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',key='capacity',label='Capacity',kind='number',scope='product',required='1',reason='Required attribute')[0],303)
        self.assertEqual(self.post('/admin/categories',id=str(cid),parent_id=str(cid),name='Cycle',reason='Cycle')[0],409)
        self.login('product_admin')
        self.assertEqual(self.request('/admin/categories')[0],403)
        self.assertEqual(self.post('/admin/categories',name='Forbidden',reason='Denied')[0],403)
        data=dict(name='Universal electronic device',category_id=str(cid),brand='Example',unit='dona',price='12000',reason='Product test')
        self.assertEqual(self.post('/admin/products',**data)[0],409)
        data['attr:capacity']='256'
        self.assertEqual(self.post('/admin/products',**data)[0],303)
        with database(self.app.DB) as db:
            p=db.execute("SELECT id,attributes_json FROM catalog_products WHERE name=?",(data['name'],)).fetchone()
            self.assertEqual(json.loads(p[1]),{'capacity':'256'})
        self.assertTrue('256' in self.request(f'/mahsulot/test-{p[0]}')[1])

    def test_commerce_02_variant_price_snapshot_and_archive(self):
        self.login('product_admin');sku='SKU-'+uuid.uuid4().hex[:10]
        data=dict(id=str(self.variant),sku=sku,label='256 GB / Wi-Fi',price='180000',active='1',reason='Variant price')
        self.assertEqual(self.post(f'/admin/products/{self.pid}/variants',**data)[0],303)
        oid,number=self.checkout(2)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT total FROM orders WHERE id=?',(oid,)).fetchone()[0],36000000)
            snapshot=db.execute('SELECT sku,variant_label,unit_price FROM order_items WHERE order_id=?',(oid,)).fetchone()
            self.assertEqual(snapshot,(sku,'256 GB / Wi-Fi',18000000))
        self.login('product_admin');data.update(price='200000',label='Renamed',active='0')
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
        self.login('product_admin');self.assertEqual(self.image_upload(b'not an image')[0],409)
        self.assertEqual(self.image_upload(out.getvalue(),'../../escape.php')[0],303)
        with database(self.app.DB) as db:photo=db.execute('SELECT id,path,confirmed FROM product_images WHERE product_id=?',(self.pid,)).fetchone()
        self.assertEqual(photo[2],0);self.assertTrue(photo[1].startswith('/assets/products/uploads/'));self.assertTrue(photo[1].endswith('.webp'))
        page=self.request(f'/mahsulot/test-{self.pid}')[1];self.assertTrue(photo[1] not in page)
        self.assertEqual(self.post(f'/admin/products/{self.pid}/images/{photo[0]}',position='0',confirmed='1',primary='1',reason='Permission and identity confirmed')[0],303)
        self.assertTrue(photo[1] in self.request(f'/mahsulot/test-{self.pid}')[1])
        self.assertTrue(photo[1] in self.request('/katalog?q=P1')[1])

    def test_commerce_04_import_preview_atomic_and_replay(self):
        cid=self.category();self.login('product_admin')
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


if __name__=='__main__':
    suite=unittest.TestSuite(CommerceTests(n) for n in sorted(dir(CommerceTests)) if n.startswith('test_commerce_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
