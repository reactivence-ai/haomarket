"""P1 HTTP regression tests against a temporary COPY of the project database."""
import contextlib
import gc
import hashlib
import http.cookiejar
import json
import pathlib
import sqlite3
import time
import unittest
import urllib.request
import uuid
from test_p0 import P0Tests, NoRedirect, database, ROOT

class P1Tests(P0Tests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        gc.collect()
        with contextlib.closing(sqlite3.connect((ROOT/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as src, contextlib.closing(sqlite3.connect(cls.app.DB)) as dst:
            src.backup(dst)
        cls.app.setup_db()  # Migrate only the copied database, never ROOT/haomarket.db.
        cls.accounts={}
        with database(cls.app.DB) as db:
            digest,salt=cls.app.password_hash('SyntheticTest123')
            for i,role in enumerate(('customer','seller','operator','warehouse','product_admin','superadmin')):
                email=f'p1-{uuid.uuid4().hex}@example.test'
                phone=f'+99899{int(uuid.uuid4().hex[:7],16)%10000000:07d}'
                uid=db.execute('INSERT INTO users(name,email,phone,password_hash,salt,created_at,email_verified_at,role) VALUES(?,?,?,?,?,1,1,?)',('P1 Test',email,phone,digest,salt,role)).lastrowid
                cls.accounts[role]=(uid,email,phone)
        cls.app.sync_catalog_products()

    def setUp(self):
        super().setUp()
        with database(self.app.DB) as db:
            for uid,email,phone in self.accounts.values():
                digest,salt=self.app.password_hash('SyntheticTest123')
                db.execute("UPDATE users SET status='active',email=?,email_verified_at=1,password_hash=?,salt=? WHERE id=?",(email,digest,salt,uid))
            self.pid=db.execute('INSERT INTO catalog_products(seller_id,name,slug,category,price,image,active,created_at,updated_at) VALUES(?,?,?,?,?,?,1,1,1)',(self.accounts['seller'][0],'P1 Test Product',uuid.uuid4().hex,'Test',12300000,'/assets/products/demo/hao-0001.webp')).lastrowid
            self.variants=[]
            for size in ('M','L'):
                self.variants.append(db.execute('INSERT INTO product_variants(product_id,size,color,stock,reserved) VALUES(?,?,?,?,0)',(self.pid,size,'Test',10)).lastrowid)
            self.variant=self.variants[1];self.price=12300000
            self.app.sync_inventory(db,self.pid)

    def login(self,role='customer'):
        self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
        self.csrf=json.loads(self.request('/sessiya-tokeni')[1])['csrf']
        self.assertEqual(self.request('/kirish',{'_token':self.csrf,'email':self.accounts[role][1],'password':'SyntheticTest123'})[0],303)
        self.csrf=json.loads(self.request('/sessiya-tokeni')[1])['csrf']

    def checkout(self,quantity=2):
        self.login();self.add(quantity)
        status,_,headers=self.request('/rasmiylashtirish',self.delivery_data({'_token':self.csrf,'address_choice':'new','shipping_address':'Synthetic Street 12','customer_name':'Test Customer','customer_phone':self.accounts['customer'][2],'payment_method':'cash'}))
        self.assertEqual(status,303)
        number=headers['Location'].rsplit('/',1)[-1]
        with database(self.app.DB) as db:
            oid=db.execute('SELECT id FROM orders WHERE number=?',(number,)).fetchone()[0]
        return oid,number

    def test_p1_01_price_and_inactive(self):
        self.login('product_admin')
        for price in ('0','-1'):
            self.assertEqual(self.request('/admin/products',{'_token':self.csrf,'name':'Invalid Product','category':'Test','price':price,'reason':'Price validation'})[0],422)
            self.assertEqual(self.request(f'/admin/products/{self.pid}',{'_token':self.csrf,'price':price,'active':'1','reason':'Price validation'})[0],422)
        self.assertEqual(self.request(f'/admin/products/{self.pid}',{'_token':self.csrf,'price':'123000','active':'0','reason':'Archive test'})[0],303)
        self.assertEqual(self.request(f'/mahsulot/test-{self.pid}')[0],404)
        self.assertEqual(self.request(f'/savat/{self.pid}',{'_token':self.csrf,'variant_id':str(self.variant),'quantity':'1'},multipart=True)[0],404)
        self.assertEqual(self.request(f'/tezkor-xarid/{self.pid}',{'_token':self.csrf,'variant_id':str(self.variant),'quantity':'1'})[0],404)

    def test_p1_02_exact_variant_and_stock(self):
        self.login()
        status,page,_=self.request(f'/mahsulot/test-{self.pid}')
        self.assertEqual(status,200);self.assertIn('select name="variant_id"',page)
        for bad in ('',str(self.variant+100000)):
            self.assertEqual(self.request(f'/savat/{self.pid}',{'_token':self.csrf,'variant_id':bad,'quantity':'1'},multipart=True)[0],422)
        self.assertEqual(self.request(f'/savat/{self.pid}',{'_token':self.csrf,'variant_id':str(self.variant),'quantity':'11'},multipart=True)[0],409)
        oid,_=self.checkout(2)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT variant_id,size,quantity FROM order_items WHERE order_id=?',(oid,)).fetchone(),(self.variant,'L',2))
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variants[0],)).fetchone()[0],0)
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],2)

    def test_p1_03_inventory_lifecycle(self):
        oid,number=self.checkout(2)
        for role,status in [('operator','confirmed'),('operator','warehouse'),('warehouse','packing'),('warehouse','shipped'),('warehouse','delivered')]:
            self.login(role)
            self.assertEqual(self.request(f'/admin/orders/{oid}/status',{'_token':self.csrf,'status':status})[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(8,0))
            self.assertEqual(db.execute('SELECT stock FROM inventory WHERE product_id=?',(self.pid,)).fetchone()[0],18)
            count=db.execute('SELECT count(*) FROM order_status_history WHERE order_id=?',(oid,)).fetchone()[0]
        self.assertEqual(self.request(f'/admin/orders/{oid}/status',{'_token':self.csrf,'status':'shipped'})[0],409)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM order_status_history WHERE order_id=?',(oid,)).fetchone()[0],count)
        oid,number=self.checkout(1)
        self.assertEqual(self.request(f'/buyurtma/{number}/bekor-qilish',{'_token':self.csrf})[0],303)
        self.assertEqual(self.request(f'/buyurtma/{number}/bekor-qilish',{'_token':self.csrf})[0],409)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],0)
            self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'cancelled')

    def test_p1_04_atomic_rollback(self):
        oid,_=self.checkout(2)
        with database(self.app.DB) as db:
            db.execute("UPDATE orders SET status='packing' WHERE id=?",(oid,))
            db.execute('INSERT INTO order_items(order_id,product_id,variant_id,product_name,size,color,unit_price,quantity) VALUES(?,?,?,?,?,?,?,?)',(oid,self.pid,self.variants[0],'Rollback test','M','Test',self.price,1))
            before=db.execute('SELECT count(*) FROM inventory_movements').fetchone()[0]
        self.login('warehouse')
        self.assertEqual(self.request(f'/admin/orders/{oid}/status',{'_token':self.csrf,'status':'shipped'})[0],409)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT status FROM orders WHERE id=?',(oid,)).fetchone()[0],'packing')
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(10,2))
            self.assertEqual(db.execute('SELECT count(*) FROM inventory_movements').fetchone()[0],before)

    def test_p1_05_blocked_and_password_sessions(self):
        self.login();old=(self.client,self.csrf)
        with database(self.app.DB) as db:db.execute("UPDATE users SET status='blocked' WHERE id=?",(self.accounts['customer'][0],))
        self.assertEqual(self.request('/profil')[0],303)
        self.assertEqual(self.request('/kirish',{'_token':self.csrf,'email':self.accounts['customer'][1],'password':'SyntheticTest123'})[0],403)
        with database(self.app.DB) as db:db.execute("UPDATE users SET status='active' WHERE id=?",(self.accounts['customer'][0],))
        self.login();old=(self.client,self.csrf);self.login()
        self.assertEqual(self.request('/profil/parol',{'_token':self.csrf,'_method':'PUT','current_password':'SyntheticTest123','password':'ChangedTest123','password_confirmation':'ChangedTest123'})[0],303)
        self.assertEqual(self.request('/profil')[0],303)
        self.client,self.csrf=old;self.assertEqual(self.request('/profil')[0],303)

    def test_p1_06_reset_and_email(self):
        self.login();uid,email,phone=self.accounts['customer'];old=(self.client,self.csrf)
        token='synthetic-reset-token'
        with database(self.app.DB) as db:db.execute('INSERT INTO password_reset_tokens(user_id,token_hash,expires_at) VALUES(?,?,?)',(uid,hashlib.sha256(token.encode()).hexdigest(),int(time.time())+1000))
        self.assertEqual(self.request('/parolni-yangilash',{'_token':self.csrf,'reset_token':token,'password':'ResetTest123','password_confirmation':'ResetTest123'})[0],303)
        self.assertEqual(self.request('/profil')[0],303)
        self.csrf=json.loads(self.request('/sessiya-tokeni')[1])['csrf']
        self.assertEqual(self.request('/kirish',{'_token':self.csrf,'email':email,'password':'ResetTest123'})[0],303)
        self.csrf=json.loads(self.request('/sessiya-tokeni')[1])['csrf']
        self.assertEqual(self.request('/profil',{'_token':self.csrf,'_method':'PATCH','name':'P1 Test','email':'changed-'+uuid.uuid4().hex+'@example.test','phone':phone})[0],403)
        self.assertEqual(self.request('/profil')[0],303)
        with database(self.app.DB) as db:self.assertIsNone(db.execute('SELECT email_verified_at FROM users WHERE id=?',(uid,)).fetchone()[0])

    def test_p1_07_unicode_errors(self):
        self.login()
        status,body,_=self.request('/admin');self.assertEqual(status,403);self.assertIn('role="alert"',body)
        status,body,_=self.request(f'/savat/{self.pid}',{'_token':self.csrf,'quantity':'1'},multipart=True)
        self.assertEqual(status,422);self.assertIn('message',json.loads(body))
        self.assertEqual(self.request('/')[0],200)

    def test_p1_08_seller_revenue(self):
        oid,_=self.checkout(2)
        with database(self.app.DB) as db:
            # Isolate this synthetic seller's report across test cases.
            db.execute("UPDATE payments SET status='pending' WHERE order_id IN (SELECT oi.order_id FROM order_items oi JOIN catalog_products p ON p.id=oi.product_id WHERE p.seller_id=?)",(self.accounts['seller'][0],))
        self.login('seller');status,body,_=self.request('/admin');self.assertEqual(status,200)
        self.assertNotIn('246,000 so',body)
        with database(self.app.DB) as db:db.execute("UPDATE payments SET status='paid' WHERE order_id=?",(oid,))
        self.assertIn('246,000',self.request('/admin')[1])
        with database(self.app.DB) as db:db.execute("UPDATE orders SET status='cancelled' WHERE id=?",(oid,))
        self.assertNotIn('246,000',self.request('/admin')[1])

    def test_p1_09_concurrent_checkout(self):
        from concurrent.futures import ThreadPoolExecutor
        import urllib.parse
        import urllib.error
        with database(self.app.DB) as db:
            db.execute('UPDATE product_variants SET stock=1,reserved=0 WHERE id=?',(self.variant,))
            self.app.sync_inventory(db,self.pid)
        buyers=[]
        for _ in range(2):
            self.login();self.add(1);buyers.append((self.client,self.csrf))
        def purchase(pair):
            client,csrf=pair
            fields={'_token':csrf,'address_choice':'new','shipping_address':'Concurrent Test Street','customer_name':'Test Buyer','customer_phone':self.accounts['customer'][2],'payment_method':'cash'}
            request=urllib.request.Request(self.base+'/rasmiylashtirish',data=urllib.parse.urlencode(fields).encode())
            try:
                response=client.open(request,timeout=10)
            except urllib.error.HTTPError as error:
                response=error
            with response:return response.status
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(purchase,buyers))
        self.assertEqual(sorted(results),[303,409])
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(1,1))
            self.assertEqual(db.execute('SELECT SUM(quantity) FROM order_items WHERE variant_id=?',(self.variant,)).fetchone()[0],1)

    def test_p1_10_reverification_and_foreign_variant(self):
        self.login()
        with database(self.app.DB) as db:
            other=db.execute('SELECT id FROM product_variants WHERE product_id!=? LIMIT 1',(self.pid,)).fetchone()[0]
        self.assertEqual(self.request(f'/savat/{self.pid}',{'_token':self.csrf,'variant_id':str(other),'quantity':'1'})[0],422)
        uid,email,phone=self.accounts['customer']
        with database(self.app.DB) as db:
            db.execute('UPDATE users SET email_verified_at=NULL WHERE id=?',(uid,))
            token='synthetic-verification-'+uuid.uuid4().hex
            db.execute('INSERT INTO email_verification_tokens(user_id,token_hash,expires_at,created_at) VALUES(?,?,?,?)',(uid,hashlib.sha256(token.encode()).hexdigest(),int(time.time())+600,int(time.time())))
        self.assertEqual(self.request('/profil')[0],303)
        self.assertEqual(self.request('/emailni-tasdiqlash?token='+token)[0],303)
        self.assertEqual(self.request('/profil')[0],200)
        self.assertEqual(self.request('/emailni-tasdiqlash?token='+token)[0],400)

if __name__=='__main__':
    import sys
    sys.dont_write_bytecode=True
    suite=unittest.TestSuite(P1Tests(name) for name in sorted(dir(P1Tests)) if name.startswith('test_p1_'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
