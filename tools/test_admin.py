"""Internal administration regressions; all writes use disposable copied databases."""
import contextlib
import json
import sqlite3
import unittest
import uuid
from test_p1 import P1Tests
from test_p0 import database, ROOT


class AdminTests(P1Tests):
    def post(self, path, **fields):
        return self.request(path, {'_token': self.csrf, **fields})

    def test_admin_01_permission_matrix(self):
        for role in self.accounts:
            self.app.RATE_LIMIT.clear()
            self.login(role)
            for path, allowed in [('/admin/users', {'superadmin'}), ('/admin/audit', {'superadmin'}),
                                  ('/admin/products', {'superadmin', 'product_admin'})]:
                self.assertEqual(self.request(path)[0], 200 if role in allowed else 403, (role, path))
            if role not in ('superadmin', 'product_admin'):
                self.assertEqual(self.post('/admin/products', name='Blocked product')[0], 403)
                self.assertEqual(self.post(f'/admin/products/{self.pid}', price='1')[0], 403)
            if role != 'superadmin':
                self.assertEqual(self.post('/admin/users', role='superadmin')[0], 403)
            if role not in ('warehouse', 'superadmin'):
                self.assertEqual(self.post(f'/admin/inventory/{self.pid}', stock='20', reason='Test')[0], 403)
            self.assertEqual(self.post('/seller/products', name='Legacy write')[0], 403)
            self.assertEqual(self.post(f'/seller/products/{self.pid}', price='1')[0], 403)
        self.login('superadmin')
        self.assertEqual(self.request('/admin/products', {'_token': 'wrong'})[0], 403)

    def test_admin_02_product_source_archive_history(self):
        oid, number = self.checkout(2)
        with database(self.app.DB) as db:
            original_items = db.execute('SELECT * FROM order_items WHERE order_id=?', (oid,)).fetchall()
            original_stock = db.execute('SELECT stock,reserved FROM product_variants WHERE product_id=?', (self.pid,)).fetchall()
        self.login('product_admin')
        self.assertEqual(self.post(f'/admin/products/{self.pid}', name='Admin renamed product', source='Supplier A',
                                   description='<script>sample</script>', price='140000', active='0', reason='Archive with history')[0], 303)
        self.assertEqual(self.request(f'/mahsulot/test-{self.pid}')[0], 404)
        self.assertEqual(self.request('/buyurtma/'+number)[0], 404)  # Product staff cannot read customer details.
        self.login('seller')
        self.assertEqual(self.request('/buyurtma/'+number)[0], 404)
        self.login('product_admin')
        with database(self.app.DB) as db:
            self.assertEqual(original_items, db.execute('SELECT * FROM order_items WHERE order_id=?',(oid,)).fetchall())
            self.assertEqual(original_stock, db.execute('SELECT stock,reserved FROM product_variants WHERE product_id=?',(self.pid,)).fetchall())
            row = db.execute("SELECT actor_id,action,before_json,after_json FROM admin_audit WHERE entity='product' AND entity_id=? ORDER BY id DESC",(str(self.pid),)).fetchone()
            self.assertEqual(row[:2], (self.accounts['product_admin'][0], 'product.archive'))
            self.assertEqual(json.loads(row[3])['source'], 'Supplier A')
        page = self.request(f'/admin/products?edit={self.pid}')[1]
        self.assertIn('&lt;script&gt;sample&lt;/script&gt;', page)
        self.assertNotIn('<script>sample</script>', page)
        self.assertEqual(self.post(f'/admin/products/{self.pid}', stock='100', reason='No stock privilege')[0], 422)
        self.assertEqual(self.post(f'/admin/products/{self.pid}', _method='DELETE', reason='No deletion')[0], 422)
        self.login()
        self.assertEqual(self.request('/buyurtma/'+number)[0], 200)

    def test_admin_03_create_product_zero_stock_and_audit(self):
        self.login('product_admin')
        self.assertEqual(self.post('/admin/products', name='Admin New Product', category='Universal', price='9000',
                                   description='Specification', source='Supplier B', reason='New catalog entry')[0], 303)
        with database(self.app.DB) as db:
            product = db.execute("SELECT id,seller_id,image FROM catalog_products WHERE name='Admin New Product'").fetchone()
            self.assertIsNone(product[1])
            self.assertEqual(product[2], '/assets/photo-pending.svg')
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE product_id=?',(product[0],)).fetchone(),(0,0))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM admin_audit WHERE entity_id=? AND action='product.create'",(str(product[0]),)).fetchone()[0],1)
        page=self.request(f'/mahsulot/test-{product[0]}')[1]
        self.assertIn('Specification',page)
        self.assertNotIn('Supplier B',page)  # Procurement source is internal.

    def test_admin_04_staff_create_and_last_superadmin(self):
        self.login('superadmin')
        uid = self.accounts['superadmin'][0]
        for role, status in [('customer','active'), ('superadmin','blocked')]:
            self.assertEqual(self.post(f'/admin/users/{uid}', role=role, status=status, reason='Last admin test')[0],409)
        suffix = uuid.uuid4().hex
        fields = dict(name='Test Staff', email=suffix+'@example.test', phone='+99899'+str(int(suffix[:7],16)%10000000).zfill(7),
                      password='SyntheticStaff123', role='operator', reason='Internal account test')
        self.assertEqual(self.post('/admin/users', **fields)[0],303)
        with database(self.app.DB) as db:
            created = db.execute('SELECT id,role,status FROM users WHERE email=?',(fields['email'],)).fetchone()
            self.assertEqual(created[1:], ('operator','active'))
            audit = db.execute("SELECT before_json,after_json FROM admin_audit WHERE action='user.create' AND entity_id=?",(str(created[0]),)).fetchone()
            self.assertNotIn(fields['password'], str(audit)); self.assertNotIn(fields['email'], str(audit))
        self.assertEqual(self.post('/admin/users', **fields)[0],409)
        fields.update(email=uuid.uuid4().hex+'@example.test',role='seller')
        self.assertEqual(self.post('/admin/users', **fields)[0],422)

    def test_admin_05_revocation_and_unknown_role(self):
        self.login('product_admin'); old_client=self.client
        target=self.accounts['product_admin'][0]
        self.login('superadmin')
        self.assertEqual(self.post(f'/admin/users/{target}',role='customer',status='active',reason='Remove privilege')[0],303)
        self.client=old_client
        self.assertEqual(self.request('/admin/products')[0],303)
        with database(self.app.DB) as db:
            db.execute("UPDATE users SET role='unknown_role' WHERE id=?",(target,))
        self.login('product_admin')
        self.assertEqual(self.request('/admin/products')[0],403)
        with database(self.app.DB) as db:
            db.execute("UPDATE users SET role='product_admin' WHERE id=?",(target,))

    def test_admin_06_audit_failure_rolls_back(self):
        self.login('product_admin')
        with database(self.app.DB) as db:
            before=db.execute('SELECT price,active FROM catalog_products WHERE id=?',(self.pid,)).fetchone()
            db.execute("CREATE TRIGGER reject_audit BEFORE INSERT ON admin_audit BEGIN SELECT RAISE(ABORT,'synthetic audit failure'); END")
        try:
            self.assertEqual(self.post(f'/admin/products/{self.pid}',price='55',active='0',reason='Rollback test')[0],409)
            with database(self.app.DB) as db:
                self.assertEqual(db.execute('SELECT price,active FROM catalog_products WHERE id=?',(self.pid,)).fetchone(),before)
        finally:
            with database(self.app.DB) as db: db.execute('DROP TRIGGER reject_audit')

    def test_admin_07_inventory_reason_and_operator_fulfilment(self):
        oid,number=self.checkout(2)
        self.login('warehouse')
        self.assertEqual(self.post(f'/admin/inventory/{self.pid}',stock='20')[0],410)
        self.assertEqual(self.post(f'/admin/variants/{self.variant}/stock',kind='receipt',quantity='2',expected_stock='10',key=uuid.uuid4().hex,reason='Counted receipt')[0],303)
        self.login('operator')
        for state in ('confirmed','warehouse','packing','shipped','delivered'):
            self.assertEqual(self.post(f'/admin/orders/{oid}/status',status=state,note='Operator workflow')[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'cash_on_delivery')
            self.assertEqual(db.execute("SELECT COUNT(*) FROM admin_audit WHERE action='order.status' AND entity_id=?",(str(oid),)).fetchone()[0],5)

    def test_admin_08_copy_migration_preserves_original_columns(self):
        copied = self.root/'migration-test.db'
        with contextlib.closing(sqlite3.connect((ROOT/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as src, contextlib.closing(sqlite3.connect(copied)) as dst:
            src.backup(dst)
            baseline={}
            for (table,) in src.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
                cols=[row[1] for row in src.execute('PRAGMA table_info("'+table+'")')]
                query='SELECT '+','.join('"'+c+'"' for c in cols)+' FROM "'+table+'" ORDER BY rowid'
                baseline[query]=src.execute(query).fetchall()
        original=self.app.DB
        try:
            self.app.DB=copied
            self.app.setup_db();self.app.setup_db()
            with database(copied) as db:
                for query,rows in baseline.items():self.assertEqual(db.execute(query).fetchall(),rows)
                self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
        finally:self.app.DB=original

    def test_admin_09_public_registration_cannot_assign_role(self):
        suffix=uuid.uuid4().hex
        email=suffix+'@example.test'
        original_sender=self.app.send_email
        self.app.send_email=lambda *args:False
        try:
            result=self.post('/registratsiya',name='Public Test',email=email,
                             phone='+99899'+str(int(suffix[:7],16)%10000000).zfill(7),
                             password='SyntheticRegister123',password_confirmation='SyntheticRegister123',
                             terms='1',role='superadmin')
            self.assertEqual(result[0],503)  # Account created; delivery deliberately disabled.
            with database(self.app.DB) as db:
                self.assertEqual(db.execute('SELECT role FROM users WHERE email=?',(email,)).fetchone()[0],'customer')
        finally:self.app.send_email=original_sender

    def test_admin_10_workflow_buttons_follow_server(self):
        import re
        oid,number=self.checkout(1)
        self.login('operator')
        for state in ('confirmed','warehouse','packing','shipped'):
            self.assertEqual(self.post(f'/admin/orders/{oid}/status',status=state)[0],303)
        for role in ('operator','warehouse','superadmin'):
            self.login(role)
            page=self.request('/admin?view=warehouse&q='+number)[1]
            self.assertTrue('admin-header' in page, 'Staff shell must survive page preparation')
            article=next(a for a in re.findall(r'<article.*?</article>',page,re.S) if number in a)
            self.assertIn('value="delivered"',article)
            self.assertNotIn('value="packing"',article)
            self.assertEqual(self.post(f'/admin/orders/{oid}/status',status='packing')[0],409)
        self.assertIn('yo‘q',self.request('/admin?view=operator&q=absent-unique-order')[1])


if __name__ == '__main__':
    suite=unittest.TestSuite(AdminTests(n) for n in sorted(dir(AdminTests)) if n.startswith('test_admin_'))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
