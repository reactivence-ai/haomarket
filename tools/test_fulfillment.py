"""Stock changed after quote: no order, reservation or partial history may survive."""
import unittest
from test_delivery import DeliveryTests
from test_p0 import database


class FulfillmentTests(DeliveryTests):
    def test_stock_disappears_after_quote(self):
        self.login();self.add(2);data=self.fields();quote,_=self.estimate(data)
        with database(self.app.DB) as db:
            before=db.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
            history=db.execute('SELECT COUNT(*) FROM order_status_history').fetchone()[0]
            db.execute('UPDATE product_variants SET stock=1 WHERE id=?',(self.variant,))
        status,body,_=self.post('/rasmiylashtirish',**data,delivery_quote=quote)
        self.assertEqual(status,409)
        self.assertIn('yetarli qoldiq',body)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0],before)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM order_status_history').fetchone()[0],history)
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(1,0))


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([FulfillmentTests('test_stock_disappears_after_quote')]))
    raise SystemExit(not result.wasSuccessful())
