"""Current role contract, existing accounts only; all writes in isolated copies."""
import concurrent.futures
import json
import sqlite3
import unittest
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database


class RoleWorkflow(ExistingFixture,CommerceTests):
    def test_roles_endpoint_matrix(self):
        endpoints={'/admin/categories':{'product_admin','superadmin'},'/admin/products':{'operator','superadmin'},'/admin/import':{'operator','superadmin'},'/admin/users':{'superadmin'},'/admin/audit':{'superadmin'}}
        writes={'/admin/categories':{'product_admin','superadmin'},'/admin/categories/999999/attributes':{'product_admin','superadmin'},'/admin/products':{'operator','superadmin'},f'/admin/products/{self.pid}/variants':{'operator','superadmin'},f'/admin/products/{self.pid}/images/999999':{'operator','superadmin'},'/admin/import/preview':{'operator','superadmin'},f'/admin/variants/{self.variant}/stock':{'warehouse','superadmin'},'/admin/items/999999/return':{'warehouse','superadmin'},'/admin/users/999999':{'superadmin'}}
        for role in self.accounts:
            self.app.RATE_LIMIT.clear();self.login(role)
            for route,allowed in endpoints.items():self.assertEqual(self.request(route)[0],200 if role in allowed else 403,(role,route))
            for route,allowed in writes.items():
                if role not in allowed:self.assertEqual(self.post(route,reason='Denied')[0],403,(role,route))

    def test_category_and_operator_product_contract(self):
        self.login('product_admin');self.assertEqual(self.post('/admin/categories',name='Role category',reason='Test')[0],303)
        with database(self.app.DB) as db:cid=db.execute("SELECT id FROM categories WHERE name='Role category'").fetchone()[0]
        attr=dict(key='material',label='Material',kind='text',scope='product',required='1',reason='Schema')
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',**attr)[0],303)
        with database(self.app.DB) as db:aid=db.execute('SELECT id FROM category_attributes WHERE category_id=?',(cid,)).fetchone()[0]
        self.assertEqual(self.post(f'/admin/categories/{cid}/attributes',**{**attr,'id':str(aid),'label':'Materials'})[0],303)
        self.login('operator');product=dict(name='Role product',price='12000',active='1',reason='Test')
        self.assertEqual(self.post('/admin/products',**product,category='Free text')[0],409)
        self.assertEqual(self.post('/admin/products',**product,category_id=str(cid))[0],409)
        self.assertEqual(self.post('/admin/products',**product,category_id=str(cid),**{'attr:material':'Paper'})[0],303)
        self.assertNotIn('name="category"',self.request('/admin/products?edit=new')[1])
        self.login('product_admin');self.assertEqual(self.post('/admin/categories',id=str(cid),name='Role category',active='0',reason='Archive')[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM catalog_products WHERE name='Role product'").fetchone()[0],1)
            self.assertEqual(db.execute("SELECT count(*) FROM admin_audit WHERE action='attribute.update'").fetchone()[0],1)

    def test_handoff_statuses_replay_and_payment_separation(self):
        oid,number=self.checkout(2);route=f'/admin/orders/{oid}/status'
        self.login('warehouse');self.assertEqual(self.request('/buyurtma/'+number)[0],404)
        self.assertEqual(self.post(route,status='packing')[0],409)
        self.login('operator');self.assertEqual(self.post(route,status='packing')[0],422)
        self.assertEqual(self.post(route,status='confirmed')[0],422)
        self.assertEqual(self.post(route,status='warehouse')[0],303)
        self.assertEqual(self.post(route,status='warehouse')[0],409)
        self.login();self.assertIn('Yig‘ilyapti',self.request('/profil')[1])
        self.login('warehouse');self.assertIn('SKU:',self.request('/buyurtma/'+number)[1])
        for status,label in [('packing','Qadoqlandi'),('shipped','Jo‘natildi'),('delivered','Yetkazildi')]:
            self.app.RATE_LIMIT.clear()
            self.assertEqual(self.post(route,status=status)[0],303)
            self.assertEqual(self.post(route,status=status)[0],409)
            self.login();self.assertIn(label,self.request('/profil')[1]);self.login('warehouse')
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(8,0))
            self.assertEqual(db.execute('SELECT assigned_to FROM warehouse_tasks WHERE order_id=?',(oid,)).fetchone()[0],self.accounts['warehouse'][0])
            self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'cash_on_delivery')
            self.assertEqual(db.execute('SELECT count(*) FROM order_status_history WHERE order_id=?',(oid,)).fetchone()[0],5)

    def test_parallel_handoff_and_shipping(self):
        oid,_=self.checkout();actor=self.accounts['operator'][0]
        def transition(status):
            try:
                with database(self.app.DB) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN IMMEDIATE')
                    order=db.execute('SELECT * FROM orders WHERE id=?',(oid,)).fetchone()
                    self.app.change_order_status(db,order,status,actor,'Parallel test',warehouse_id=self.accounts['warehouse'][0])
                return True
            except ValueError:return False
        with concurrent.futures.ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(lambda _:transition('warehouse'),range(2))),[False,True])
        actor=self.accounts['warehouse'][0];self.assertTrue(transition('packing'))
        with concurrent.futures.ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(lambda _:transition('shipped'),range(2))),[False,True])
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM warehouse_tasks WHERE order_id=?',(oid,)).fetchone()[0],1)
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(8,0))

    def test_revocation_existing_session_and_audit(self):
        self.login('operator');old_client,old_csrf=self.client,self.csrf
        self.login('superadmin');uid=self.accounts['operator'][0]
        self.assertEqual(self.post(f'/admin/users/{uid}',role='operator',status='blocked',reason='Temporary isolated revocation')[0],303)
        staff_client,staff_csrf=self.client,self.csrf;self.client,self.csrf=old_client,old_csrf
        self.assertNotEqual(self.post(f'/admin/products/{self.pid}',price='1000',reason='Old session')[0],303)
        self.client,self.csrf=staff_client,staff_csrf
        self.assertEqual(self.post(f'/admin/users/{uid}',role='operator',status='active',reason='Restore existing account')[0],303)
        self.assertEqual(self.post(f'/admin/users/{self.accounts["superadmin"][0]}',role='operator',status='active',reason='Last admin')[0],409)
        with database(self.app.DB) as db:
            row=db.execute("SELECT before_json,after_json FROM admin_audit WHERE entity='user' AND entity_id=? ORDER BY id LIMIT 1",(str(uid),)).fetchone()
            self.assertEqual(json.loads(row[0])['status'],'active');self.assertEqual(json.loads(row[1])['status'],'blocked')
            self.assertEqual(db.execute('SELECT * FROM users ORDER BY id').fetchall(),self.user_snapshot)

    def test_role_change_revokes_old_session_without_password_change(self):
        self.login('operator');old_client,old_csrf=self.client,self.csrf
        self.login('superadmin');uid=self.accounts['operator'][0]
        self.assertEqual(self.post(f'/admin/users/{uid}',role='product_admin',status='active',reason='Isolated permission removal')[0],303)
        admin_client,admin_csrf=self.client,self.csrf;self.client,self.csrf=old_client,old_csrf
        self.assertEqual(self.post(f'/admin/products/{self.pid}',price='2000',reason='Stale operator role')[0],403)
        self.login('operator') # Existing password, current DB role is now category admin.
        self.assertEqual(self.request('/admin/products')[0],403)
        self.assertEqual(self.request('/admin/categories')[0],200)
        self.client,self.csrf=admin_client,admin_csrf
        self.assertEqual(self.post(f'/admin/users/{uid}',role='operator',status='active',reason='Restore isolated role')[0],303)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT * FROM users ORDER BY id').fetchall(),self.user_snapshot)

    def test_migration_repeat_and_legacy_rows(self):
        with database(self.app.DB) as db:
            tables=['users','catalog_products','orders','order_status_history','product_variants'];before={t:db.execute('SELECT * FROM '+t+' ORDER BY id').fetchall() for t in tables}
            tasks=db.execute('SELECT * FROM warehouse_tasks ORDER BY order_id').fetchall()
        self.app.setup_db();self.app.setup_db()
        with database(self.app.DB) as db:
            for t in tables:self.assertEqual(before[t],db.execute('SELECT * FROM '+t+' ORDER BY id').fetchall())
            self.assertEqual(tasks,db.execute('SELECT * FROM warehouse_tasks ORDER BY order_id').fetchall())
        self.assertEqual(self.app.allowed_order_actions('operator','confirmed'),['warehouse','cancelled'])

    def test_claim_permissions_and_legacy_handoff(self):
        oid,_=self.checkout();route=f'/admin/orders/{oid}'
        with database(self.app.DB) as db:db.execute("UPDATE orders SET status='confirmed' WHERE id=?",(oid,))
        self.login('operator');self.assertEqual(self.post(route+'/status',status='warehouse')[0],303)
        for role in ('operator','product_admin','customer'):
            self.login(role);self.assertEqual(self.post(route+'/claim')[0],403)
        self.login('warehouse');self.assertEqual(self.post(route+'/claim')[0],303);self.assertEqual(self.post(route+'/claim')[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM admin_audit WHERE action='warehouse.claim' AND entity_id=?",(str(oid),)).fetchone()[0],0)
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(10,2))

    def test_failed_shipping_rolls_back_task_history_stock(self):
        oid,_=self.checkout();route=f'/admin/orders/{oid}/status'
        self.login('operator');self.assertEqual(self.post(route,status='warehouse')[0],303)
        self.login('warehouse');self.assertEqual(self.post(route,status='packing')[0],303)
        with database(self.app.DB) as db:
            db.execute('UPDATE product_variants SET reserved=0 WHERE id=?',(self.variant,))
            tables=['warehouse_tasks','order_status_history','inventory_movements','orders'];before={t:db.execute('SELECT * FROM '+t).fetchall() for t in tables}
        self.assertEqual(self.post(route,status='shipped')[0],409)
        with database(self.app.DB) as db:
            for t in tables:self.assertEqual(before[t],db.execute('SELECT * FROM '+t).fetchall())


if __name__=='__main__':
    names=[name for name in RoleWorkflow.__dict__ if name.startswith('test_')]
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(RoleWorkflow(name) for name in names))
    raise SystemExit(not result.wasSuccessful())
