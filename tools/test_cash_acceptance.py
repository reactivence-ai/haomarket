"""Cash/refund UI and server invariants using existing accounts in copies."""
import sqlite3
import unittest
import uuid
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database

class CashAcceptance(ExistingFixture,CommerceTests):
    def test_partial_and_full_refund_labels_and_stock(self):
        oid,number=self.checkout(2);self.fulfill(oid);route='/buyurtma/'+number
        # Rapid transitions can share one second; newest ID must break the tie.
        with database(self.app.DB) as db:
            db.execute('UPDATE order_status_history SET created_at=1700000000 WHERE order_id=?',(oid,))
        self.login();body=self.request(route)[1]
        history=body.split('Holat tarixi</h2>',1)[1].split('</aside>',1)[0]
        self.assertLess(history.index('Yetkazildi'),history.index('Jo‘natildi'))
        self.assertLess(history.index('Jo‘natildi'),history.index('Qadoqlandi'))
        self.login('operator');key=uuid.uuid4().hex
        for _ in range(2):self.assertEqual(self.post(f'/admin/orders/{oid}/cash',key=key,reason='Test cash received')[0],303)
        with database(self.app.DB) as db:item=db.execute('SELECT id FROM order_items WHERE order_id=?',(oid,)).fetchone()[0]
        for n in (1,2):
            self.app.RATE_LIMIT.clear();self.login('warehouse');self.assertEqual(self.post(f'/admin/items/{item}/return',quantity='1',restock='1' if n==1 else '0',key=uuid.uuid4().hex,reason='Test physical return')[0],303)
            with database(self.app.DB) as db:rid=db.execute('SELECT max(id) FROM returns WHERE order_item_id=?',(item,)).fetchone()[0]
            self.login('operator');key=uuid.uuid4().hex
            for _ in range(2):self.assertEqual(self.post(f'/admin/returns/{rid}/refund',key=key,reason='Test cash refunded')[0],303)
            self.login();body=self.request(route)[1]
            self.assertTrue('data-refund-summary' in body)
            self.assertTrue(('Qisman pul qaytarilgan' if n==1 else 'Pul qaytarilgan') in body)
            self.assertTrue('>refunded ·' not in body and '>paid ·' not in body)
            with database(self.app.DB) as db:
                self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'paid' if n==1 else 'refunded')
                self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(9,0))
                self.assertEqual(db.execute("SELECT count(*),sum(pe.amount) FROM payment_events pe JOIN payments p ON p.id=pe.payment_id WHERE p.order_id=? AND pe.new_status='refunded'",(oid,)).fetchone(),(n,n*self.price))

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([CashAcceptance('test_partial_and_full_refund_labels_and_stock')]))
    raise SystemExit(not result.wasSuccessful())
