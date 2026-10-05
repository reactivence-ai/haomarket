"""P0/P1 contracts under current roles; no new users or password resets."""
import concurrent.futures
import unittest
import urllib.request
import urllib.parse
import urllib.error
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database

class Regression(ExistingFixture,CommerceTests):
    def test_last_unit_two_buyers(self):
        with database(self.app.DB) as db:db.execute('UPDATE product_variants SET stock=1,reserved=0 WHERE id=?',(self.variant,))
        buyers=[]
        for _ in range(2):
            self.login();self.add(1)
            data=self.delivery_data({'_token':self.csrf,'address_choice':'new','shipping_address':'Synthetic street','customer_name':'Test buyer','customer_phone':self.accounts['customer'][2],'payment_method':'cash'})
            buyers.append((self.client,data))
        def purchase(pair):
            client,data=pair
            request=urllib.request.Request(self.base+'/rasmiylashtirish',data=urllib.parse.urlencode(data).encode())
            try:response=client.open(request,timeout=10)
            except urllib.error.HTTPError as error:response=error
            with response:return response.status
        with concurrent.futures.ThreadPoolExecutor(2) as pool:self.assertEqual(sorted(pool.map(purchase,buyers)),[303,409])
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(1,1))
            self.assertEqual(db.execute('SELECT SUM(quantity) FROM order_items WHERE variant_id=?',(self.variant,)).fetchone()[0],1)

if __name__=='__main__':
    names=['test_static_allowlist_and_private_paths','test_browser_multipart_add_and_quantity','test_bad_form_does_not_crash','test_new_address_persists','test_p1_04_atomic_rollback','test_p1_07_unicode_errors','test_p1_10_reverification_and_foreign_variant','test_last_unit_two_buyers']
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(Regression(name) for name in names)).wasSuccessful())
