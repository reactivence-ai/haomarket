"""Category attribute errors stay in the form; existing-account copies only."""
import json
import unittest
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database


class AttributeForm(ExistingFixture,CommerceTests):
    def setUp(self):
        super().setUp();self.cid=self.category();self.login('product_admin')
        self.route=f'/admin/categories/{self.cid}/attributes'
        self.data=dict(key='brend',label='Brend',kind='text',scope='product',required='1',choices='',reason='Mahsulot brendini ko‘rsatish')

    def test_valid_brand_and_variant_fields_persist(self):
        for key,label,scope in [('brend','Brend','product'),('olcham','O‘lcham','variant'),('rang','Rang','variant')]:
            self.assertEqual(self.post(self.route,**{**self.data,'key':key,'label':label,'scope':scope})[0],303)
        self.assertIn('value="brend"',self.request('/admin/categories')[1])
        self.login('operator');page=self.request(f'/admin/products?edit=new&form_category={self.cid}')[1]
        self.assertIn('name="attr:brend"',page)
        self.assertEqual(self.post(f'/admin/products/{self.pid}',category_id=str(self.cid),active='0',reason='Test',**{'attr:brend':'Nike'})[0],303)
        page=self.request(f'/admin/products?edit={self.pid}')[1]
        self.assertIn('name="attr:olcham"',page);self.assertIn('name="attr:rang"',page)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT count(*) FROM category_attributes WHERE category_id=?',(self.cid,)).fetchone()[0],3)

    def test_invalid_and_duplicate_preserve_form(self):
        self.assertEqual(self.post(self.route,**self.data)[0],303)
        cases=[({'key':'Brend'},'kichik lotin'),({'key':'bad key'},'kichik lotin'),({'label':''},'Ko‘rinadigan nomni kiriting'),({'kind':''},'Turdan'),({'scope':''},'Qayerda maydonidan'),({'kind':'choice','choices':''},'1–50'),({'reason':''},'Sababni kiriting'),({},'bunday kalit mavjud')]
        for changes,message in cases:
            self.app.RATE_LIMIT.clear()
            code,page,_=self.post(self.route,**{**self.data,**changes})
            self.assertEqual(code,422);self.assertIn(message,page);self.assertIn('Xususiyat saqlanmadi',page)
            self.assertIn(f'action="{self.route}"',page);self.assertIn('name="required" value="1" checked',page)
            self.assertIn('value="'+changes.get('key','brend')+'"',page)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT count(*) FROM category_attributes WHERE category_id=?',(self.cid,)).fetchone()[0],1)

    def test_edit_duplicate_rollback_and_escape(self):
        for key in ('brend','other'):self.assertEqual(self.post(self.route,**{**self.data,'key':key})[0],303)
        with database(self.app.DB) as db:aid=db.execute("SELECT id FROM category_attributes WHERE category_id=? AND key='other'",(self.cid,)).fetchone()[0]
        code,page,_=self.post(self.route,**{**self.data,'id':str(aid),'label':'<script>unsafe</script>'})
        self.assertEqual(code,422);self.assertIn('&lt;script&gt;unsafe&lt;/script&gt;',page);self.assertNotIn('<script>unsafe</script>',page)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT key FROM category_attributes WHERE id=?',(aid,)).fetchone()[0],'other')
        self.login('operator');self.assertEqual(self.post(self.route,**self.data)[0],403)


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(AttributeForm(name) for name in AttributeForm.__dict__ if name.startswith('test_')))
    raise SystemExit(not result.wasSuccessful())
