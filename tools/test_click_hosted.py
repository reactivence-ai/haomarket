"""Hosted redirect checks on existing-account copies; never follows Click URLs."""
import os
import sqlite3
import time
import unittest
from urllib.parse import urlsplit,parse_qs
from unittest.mock import patch
from test_delivery import DeliveryTests
from test_p0 import database

CONFIG={'HAO_CLICK_ENABLED':'1','HAO_CLICK_HOSTED_ENABLED':'1','HAO_CLICK_SERVICE_ID':'1234',
        'HAO_CLICK_SECRET':'synthetic-click-secret','HAO_CLICK_MERCHANT_ID':'9876',
        'HAO_CLICK_RESERVE_SECONDS':'900','HAO_BASE_URL':'https://shop.example.test'}


class HostedTests(DeliveryTests):
    def create_click(self):
        self.login();self.add(2);data={**self.fields(),'payment_method':'click'}
        quote,page=self.estimate(data);self.assertIn('value="click" checked',page)
        before=int(time.time())
        code,_,headers=self.post('/rasmiylashtirish',**data,delivery_quote=quote,total='1',amount='0.01',return_url='https://untrusted.invalid',merchant_id='1',delivery_fee='0')
        self.assertEqual(code,303)
        with database(self.app.DB) as db:
            db.row_factory=sqlite3.Row
            order=dict(db.execute('SELECT * FROM orders ORDER BY id DESC LIMIT 1').fetchone())
            payment=dict(db.execute('SELECT * FROM payments WHERE order_id=?',(order['id'],)).fetchone())
        self.assertEqual(payment['provider'],'click');self.assertEqual(payment['status'],'pending')
        self.assertEqual(payment['amount'],order['total']);self.assertEqual(order['total'],2*self.price+1500000)
        self.assertGreaterEqual(order['reserve_expires_at'],before+900)
        return order,headers['Location']

    def test_hosted_off_without_every_setting(self):
        for key in CONFIG:
            with patch.dict(os.environ,{**CONFIG,key:''}):self.assertIsNone(self.app.click_payments.hosted_config(),key)
        for origin in ['http://public.example','https://localhost','https://127.0.0.1','https://10.0.0.1','https://user:pass@public.example','https://public.example/path','https://public.example?x=1']:
            with patch.dict(os.environ,{**CONFIG,'HAO_BASE_URL':origin}):self.assertIsNone(self.app.click_payments.hosted_config())
        self.login();self.add(1)
        with patch.dict(os.environ,{**CONFIG,'HAO_CLICK_SECRET':''}):
            self.assertNotIn('value="click"',self.request('/rasmiylashtirish')[1])
            with database(self.app.DB) as db:count=db.execute('SELECT count(*) FROM orders').fetchone()[0]
            self.assertEqual(self.post('/rasmiylashtirish',payment_method='click')[0],422)
            with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT count(*) FROM orders').fetchone()[0],count)

    def test_hosted_total_return_retry_and_verified_complete(self):
        with patch.dict(os.environ,CONFIG):
            order,url=self.create_click();parts=urlsplit(url);params=parse_qs(parts.query)
            self.assertEqual((parts.scheme,parts.netloc,parts.path),('https','my.click.uz','/services/pay'))
            self.assertEqual(params['amount'],[f'{order["total"]//100}.{order["total"]%100:02d}'])
            self.assertEqual(params['transaction_param'],[str(order['id'])]);self.assertEqual(params['merchant_id'],['9876'])
            self.assertEqual(params['return_url'],[CONFIG['HAO_BASE_URL']+'/buyurtma/'+order['number']])
            self.assertNotIn('secret',url)
            route='/tolov/'+order['number']+'/click'
            self.assertEqual(self.post(route)[2]['Location'],url)
            self.request('/buyurtma/'+order['number']+'?paid=1&success=1')
            with patch.dict(os.environ,{'HAO_PAYMENT_MODE':'test'}):
                self.assertNotIn('Test to‘lovni tasdiqlash',self.request('/buyurtma/'+order['number'])[1])
                self.assertEqual(self.post('/tolov/'+order['number']+'/tasdiqlash')[0],403)
            with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(order['id'],)).fetchone()[0],'pending')
            amount=params['amount'][0];tid=self.callback(self.form(order['id'],amount))['merchant_prepare_id']
            self.assertEqual(self.callback(self.form(order['id'],amount,'1',tid))['error'],0)
            self.assertEqual(self.post(route)[0],422)
            with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT status FROM orders WHERE id=?',(order['id'],)).fetchone()[0],'new')

    def test_hosted_ownership_expiry_and_no_duplicate_order(self):
        with patch.dict(os.environ,CONFIG):
            order,_=self.create_click();route='/tolov/'+order['number']+'/click'
            self.login('operator');self.assertEqual(self.post(route)[0],404)
            self.login()
            with database(self.app.DB) as db:db.execute('UPDATE orders SET reserve_expires_at=1 WHERE id=?',(order['id'],))
            self.assertEqual(self.post(route)[0],422)
            with database(self.app.DB) as db:
                self.assertEqual(db.execute('SELECT count(*) FROM payments WHERE order_id=?',(order['id'],)).fetchone()[0],1)


if __name__=='__main__':
    suite=unittest.TestSuite(HostedTests(n) for n in HostedTests.__dict__ if n.startswith('test_hosted_'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
