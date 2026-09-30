"""Delivery acceptance using existing accounts and isolated database copies."""
import json
import re
import sqlite3
import unittest
import concurrent.futures
from existing_fixture import ExistingFixture
from test_click import ClickTests
from test_p0 import database


class DeliveryTests(ExistingFixture,ClickTests):
    def setUp(self):
        ExistingFixture.setUp(self)
        self.login('superadmin')
        self.assertEqual(self.post('/admin/delivery/region',name='TEST AREA',reason='Synthetic area')[0],303)
        with database(self.app.DB) as db:self.area=db.execute('SELECT max(id) FROM delivery_regions').fetchone()[0]
        self.assertEqual(self.post('/admin/delivery/method',name='TEST Courier',region_id=str(self.area),fee='15000',eta='TEST 2 days',reason='Synthetic tariff')[0],303)
        with database(self.app.DB) as db:self.method=db.execute('SELECT max(id) FROM delivery_methods').fetchone()[0]

    def fields(self):
        return dict(address_choice='new',customer_name='Test Customer',customer_phone='+998900000000',shipping_address='Synthetic street 1',delivery_region='TEST AREA',delivery_method=str(self.method),payment_method='cash')

    def estimate(self,data):
        status,page,_=self.post('/rasmiylashtirish',**data,checkout_action='quote')
        self.assertEqual(status,200)
        return re.search(r'name="delivery_quote" value="([^"]*)"',page)[1],page

    def checkout(self,quantity=2):
        self.login();self.add(quantity);data=self.fields();token,_=self.estimate(data)
        self.assertTrue(token)
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token,total='1',delivery_fee='0')[0],303)
        with database(self.app.DB) as db:return db.execute('SELECT id,number FROM orders ORDER BY id DESC LIMIT 1').fetchone()

    def test_shipping_01_total_snapshot_operator_and_forgery(self):
        oid,number=self.checkout()
        with database(self.app.DB) as db:
            row=db.execute('SELECT total,items_total,delivery_fee,address_text,delivery_snapshot FROM orders WHERE id=?',(oid,)).fetchone()
            self.assertEqual(row[:3],(self.price*2+1500000,self.price*2,1500000));self.assertIn('TEST AREA',row[3])
            self.assertEqual(db.execute('SELECT amount FROM payments WHERE order_id=?',(oid,)).fetchone()[0],row[0])
        self.login('superadmin')
        self.assertEqual(self.post('/admin/delivery/method',id=str(self.method),revision='1',region_id=str(self.area),name='Changed method',fee='25000',eta='TEST 5 days',reason='Synthetic tariff change')[0],303)
        self.login('operator');page=self.request('/buyurtma/'+number)[1]
        self.assertIn('TEST Courier',page);self.assertIn('15,000',page);self.assertNotIn('Changed method',page)
        self.assertEqual(self.post(f'/admin/orders/{oid}/status',status='confirmed')[0],303)
        with database(self.app.DB) as db:self.assertEqual(row,db.execute('SELECT total,items_total,delivery_fee,address_text,delivery_snapshot FROM orders WHERE id=?',(oid,)).fetchone())

    def test_shipping_02_changed_tariff_and_cart_requote(self):
        self.login();self.add(1);data=self.fields();token,_=self.estimate(data)
        with database(self.app.DB) as db:
            count=db.execute('SELECT count(*) FROM orders').fetchone()[0]
            db.execute('UPDATE delivery_methods SET fee=2500000,revision=revision+1 WHERE id=?',(self.method,))
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token)[0],409)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM orders').fetchone()[0],count)
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],0)
        token,_=self.estimate(data)
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token,total='0')[0],303)

    def test_shipping_03_region_unconfigured_disabled_and_permissions(self):
        for role in ('customer','product_admin','operator','warehouse'):
            self.login(role);self.assertEqual(self.request('/admin/delivery')[0],403)
            for kind in ('region','method'):self.assertEqual(self.post('/admin/delivery/'+kind,name='Unauthorized',reason='Denied')[0],403)
        self.login();self.add();data=self.fields();data['delivery_region']='Unsupported'
        token,page=self.estimate(data);self.assertFalse(token);self.assertIn('hudud',page)
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote='fake')[0],409)
        data=self.fields()
        with database(self.app.DB) as db:db.execute('UPDATE delivery_methods SET fee=NULL WHERE id=?',(self.method,))
        self.assertFalse(self.estimate(data)[0]);self.assertEqual(self.post('/rasmiylashtirish',**data)[0],409)
        with database(self.app.DB) as db:db.execute('UPDATE delivery_methods SET fee=0,active=0 WHERE id=?',(self.method,))
        self.assertFalse(self.estimate(data)[0])
        with database(self.app.DB) as db:db.execute('UPDATE delivery_methods SET active=1 WHERE id=?',(self.method,))
        token,_=self.estimate(data);self.assertTrue(token)

    def test_shipping_04_saved_region_ownership_and_migration(self):
        self.login();self.add()
        with database(self.app.DB) as db:
            aid=db.execute("INSERT INTO addresses(user_id,label,recipient_name,phone,region,district,street,created_at) VALUES(?,'Test','Test','+998900000000','Unsupported','Test','Test street',1)",(self.accounts['customer'][0],)).lastrowid
        data=self.fields();data['address_choice']='saved:'+str(aid)
        self.assertFalse(self.estimate(data)[0]) # posted TEST AREA cannot override saved address
        with database(self.app.DB) as db:db.execute("UPDATE addresses SET region='test area' WHERE id=?",(aid,))
        token,_=self.estimate(data);self.assertTrue(token)
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token)[0],303)
        with database(self.app.DB) as db:
            before=db.execute('SELECT * FROM orders ORDER BY id').fetchall()
            import delivery
            delivery.migrate(db);delivery.migrate(db)
            self.assertEqual(before,db.execute('SELECT * FROM orders ORDER BY id').fetchall())
            db.execute('UPDATE addresses SET user_id=? WHERE id=?',(self.accounts['operator'][0],aid))
        self.add();self.assertFalse(self.estimate(data)[0])

    def test_shipping_05_click_final_amount_and_disabled(self):
        oid,_,amount=self.pending()
        self.assertEqual(self.callback(self.form(oid,str(self.price*2//100)))['error'],-2)
        f=self.form(oid,amount);reply=self.callback(f);self.assertEqual(reply['error'],0)
        self.assertEqual(self.callback(self.form(oid,amount,'1',reply['merchant_prepare_id']))['error'],0)
        self.assertEqual(self.request('/payments/click/prepare',f)[0],404)

    def test_shipping_06_admin_validation_stale_and_audit(self):
        base=dict(id=str(self.method),revision='1',region_id=str(self.area),name='TEST Courier',eta='TEST 2 days',reason='Test validation')
        for bad in ('-1','1.5','NaN'):
            self.assertEqual(self.post('/admin/delivery/method',**base,fee=bad)[0],409)
        self.assertEqual(self.post('/admin/delivery/method',**base,fee='0',_token='bad')[0],403)
        self.assertEqual(self.post('/admin/delivery/method',**base,fee='0')[0],303)
        self.assertEqual(self.post('/admin/delivery/method',**base,fee='100')[0],409)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT fee,revision FROM delivery_methods WHERE id=?',(self.method,)).fetchone(),(0,2))
            self.assertGreater(db.execute("SELECT count(*) FROM admin_audit WHERE action='delivery.method'").fetchone()[0],0)

    def test_shipping_07_cart_change_expiry_and_repeat_confirmation(self):
        self.login();self.add();data=self.fields();token,_=self.estimate(data)
        self.add(1) # quantity is replaced by this endpoint; explicitly change the price instead
        with database(self.app.DB) as db:db.execute('UPDATE catalog_products SET price=price+100 WHERE id=?',(self.pid,))
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token)[0],409)

        token,_=self.estimate(data)
        for session in self.app.SESSIONS.values():
            if token in session.get('delivery_quotes',{}):session['delivery_quotes'][token]['expires']=0
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token)[0],409)
        token,_=self.estimate(data);self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token)[0],303)
        self.add()
        self.assertEqual(self.post('/rasmiylashtirish',**data,delivery_quote=token)[0],409)

    def test_shipping_08_first_migration_preserves_original_rows(self):
        from test_p0 import ROOT
        target=self.root/'legacy-migration.db'
        with sqlite3.connect((ROOT/'haomarket.db').as_uri()+'?mode=ro',uri=True) as source,sqlite3.connect(target) as db:source.backup(db)
        with database(target) as db:
            tables=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
            before={t:([r[1] for r in db.execute('PRAGMA table_info("'+t+'")')],db.execute('SELECT * FROM "'+t+'" ORDER BY rowid').fetchall()) for t in tables}
        old=self.app.DB
        try:self.app.DB=target;self.app.setup_db()
        finally:self.app.DB=old
        with database(target) as db:
            for table,(columns,rows) in before.items():
                self.assertTrue(rows==db.execute('SELECT '+','.join('"'+c+'"' for c in columns)+' FROM "'+table+'" ORDER BY rowid').fetchall(),'Legacy rows changed: '+table)
            self.assertEqual(db.execute('SELECT count(*) FROM delivery_methods').fetchone()[0],0)
            self.assertEqual(db.execute('SELECT count(*) FROM orders WHERE delivery_fee IS NOT NULL').fetchone()[0],0)

    def test_shipping_09_parallel_confirmation_once(self):
        self.login();self.add();data=self.fields();token,_=self.estimate(data)
        with database(self.app.DB) as db:before=db.execute('SELECT count(*) FROM orders').fetchone()[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            replies=list(pool.map(lambda _:self.post('/rasmiylashtirish',**data,delivery_quote=token)[0],range(2)))
        self.assertTrue(all(code in (303,409) for code in replies))
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM orders').fetchone()[0],before+1)
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],1)


if __name__=='__main__':
    names=[n for n in unittest.defaultTestLoader.getTestCaseNames(DeliveryTests) if n.startswith(('test_shipping_','test_click_'))]
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(DeliveryTests(n) for n in names))
    raise SystemExit(not result.wasSuccessful())
