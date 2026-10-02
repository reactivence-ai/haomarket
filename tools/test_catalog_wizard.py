"""Simplified schema and product steps on existing-account test copies."""
import io
import json
import unittest
from PIL import Image
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database


class WizardTests(ExistingFixture,CommerceTests):
    def schema(self):
        cid=self.category();self.login('product_admin')
        for label,scope in [('Brend','product'),('O‘lcham','variant'),('Rang','variant')]:
            self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',label=label,kind='text',scope=scope,required='1')[0],303)
        return cid

    def test_auto_keys_duplicate_and_safe_rename(self):
        cid=self.schema()
        with database(self.app.DB) as db:
            fields=dict(db.execute('SELECT key,id FROM category_attributes WHERE category_id=?',(cid,)))
            self.assertEqual(set(fields),{'brend','olcham','rang'})
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',label='Brend',kind='text',scope='variant')[0],422)
        self.login('operator')
        self.assertEqual(self.post(f'/admin/products/{self.pid}',category_id=str(cid),active='0',**{'attr:brend':'Nike'})[0],303)
        self.login('product_admin')
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',id=str(fields['brend']),label='Ishlab chiqaruvchi',kind='text',scope='product',required='1')[0],303)
        with database(self.app.DB) as db:self.assertEqual(json.loads(db.execute('SELECT attributes_json FROM catalog_products WHERE id=?',(self.pid,)).fetchone()[0]),{'brend':'Nike'})
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',id=str(fields['brend']),key='changed',label='Changed',kind='text',scope='product')[0],422)

    def test_draft_steps_publish_and_snapshot(self):
        cid=self.schema();self.login('operator')
        code,_,headers=self.post('/admin/products',wizard='1',name='Wizard item',description='Synthetic item',category_id=str(cid),active='0',price='1000',**{'attr:brend':'Nike'})
        self.assertEqual(code,303);self.assertIn('step=3',headers['Location'])
        with database(self.app.DB) as db:
            self.pid=db.execute("SELECT id FROM catalog_products WHERE name='Wizard item'").fetchone()[0]
            self.variant=db.execute('SELECT id FROM product_variants WHERE product_id=?',(self.pid,)).fetchone()[0]
            self.assertEqual(db.execute('SELECT active,brand FROM catalog_products WHERE id=?',(self.pid,)).fetchone(),(0,'Nike'))
        self.assertEqual(self.post(f'/admin/products/{self.pid}',publish='1',active='1')[0],409)
        out=io.BytesIO();Image.new('RGB',(20,20),'green').save(out,'PNG');self.assertEqual(self.image_upload(out.getvalue())[0],303)
        with database(self.app.DB) as db:iid=db.execute('SELECT id FROM product_images WHERE product_id=?',(self.pid,)).fetchone()[0]
        self.assertEqual(self.post(f'/admin/products/{self.pid}/images/{iid}',confirmed='1',evidence='Synthetic image created for synthetic product',position='0')[0],303)
        self.assertEqual(self.post(f'/admin/products/{self.pid}/variants',id=str(self.variant),sku='WIZARD-SKU',price='12000',active='1',**{'attr:olcham':'42','attr:rang':'qora'})[0],303)
        self.assertEqual(self.post(f'/admin/products/{self.pid}',publish='1',active='1')[0],303)
        self.assertIn('12,000',self.request('/admin/products?q=Wizard')[1])
        with database(self.app.DB) as db:
            db.execute('UPDATE product_variants SET stock=3 WHERE id=?',(self.variant,));self.app.sync_inventory(db,self.pid)
        oid,number=self.checkout(1)
        with database(self.app.DB) as db:
            item=db.execute('SELECT sku,attributes_json,variant_label,unit_price FROM order_items WHERE order_id=?',(oid,)).fetchone()
            self.assertEqual(item[0],'WIZARD-SKU');self.assertEqual(json.loads(item[1]),{'olcham':'42','rang':'qora'});self.assertIn('qora',item[2]);self.assertEqual(item[3],1200000)
        self.login('operator');self.assertEqual(self.post(f'/admin/orders/{oid}/status',status='warehouse')[0],303)
        self.login('warehouse');page=self.request('/buyurtma/'+number)[1];self.assertIn('WIZARD-SKU',page);self.assertIn('qora',page)

    def test_important_reasons_remain_required(self):
        oid,_=self.checkout();self.login('operator')
        self.assertEqual(self.post(f'/admin/orders/{oid}/status',status='cancelled')[0],422)
        self.assertEqual(self.post(f'/admin/orders/{oid}/status',status='cancelled',note='Customer requested cancellation')[0],303)
        self.login('superadmin');self.assertEqual(self.post(f'/admin/users/{self.accounts["operator"][0]}',role='operator',status='active')[0],422)


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(WizardTests(name) for name in WizardTests.__dict__ if name.startswith('test_')))
    raise SystemExit(not result.wasSuccessful())
