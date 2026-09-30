"""Offline provider-protocol tests in a disposable database; never calls Click."""
import hashlib
import json
import os
import sqlite3
import time
import unittest
from unittest.mock import patch
from test_admin import AdminTests
from test_p0 import database


class ClickTests(AdminTests):
    def setUp(self):
        super().setUp()
        with database(self.app.DB) as db:
            db.execute('DELETE FROM click_transactions')
            db.execute('DELETE FROM payment_events')

    def pending(self):
        oid,number=self.checkout(2)
        with database(self.app.DB) as db:
            db.execute("UPDATE payments SET provider='click',status='pending' WHERE order_id=?",(oid,))
            db.execute('UPDATE orders SET reserve_expires_at=? WHERE id=?',(int(time.time())+900,oid))
            amount=db.execute('SELECT total FROM orders WHERE id=?',(oid,)).fetchone()[0]
        return oid,number,f'{amount//100}.{amount%100:02d}'

    def form(self,oid,amount,action='0',prepare=None,**extra):
        f=dict(click_trans_id='5678',service_id='1234',merchant_trans_id=str(oid),amount=amount,
               action=action,error='0',error_note='Success',sign_time='2026-09-30 12:00:00',click_paydoc_id='9012')
        if prepare is not None:f['merchant_prepare_id']=str(prepare)
        f.update(extra)
        # Independent protocol construction; not the implementation helper.
        message='5678'+'1234'+'synthetic-click-secret'+f['merchant_trans_id']
        if action=='1':message+=f['merchant_prepare_id']
        message+=f['amount']+action+f['sign_time']
        f['sign_string']=hashlib.md5(message.encode()).hexdigest()
        return f

    def callback(self,f):
        with patch.dict(os.environ,{'HAO_CLICK_ENABLED':'1','HAO_CLICK_SERVICE_ID':'1234','HAO_CLICK_SECRET':'synthetic-click-secret'}):
            status,body,_=self.request('/payments/click/'+('prepare' if f['action']=='0' else 'complete'),f)
        self.assertEqual(status,200)
        return json.loads(body)

    def test_click_01_disabled_and_auth(self):
        oid,number,amount=self.pending();f=self.form(oid,amount)
        with patch.dict(os.environ,{'HAO_CLICK_ENABLED':'0'}):self.assertEqual(self.request('/payments/click/prepare',f)[0],404)
        bad={**f,'sign_string':'0'*32};self.assertEqual(self.callback(bad)['error'],-1)
        self.assertEqual(self.callback({**f,'service_id':'9999'})['error'],-1)
        self.assertEqual(self.callback(self.form(oid,'0.01'))['error'],-2)
        self.assertEqual(self.callback(self.form(oid,'NaN'))['error'],-2)
        self.assertEqual(self.callback(self.form(999999,amount))['error'],-5)
        self.request('/buyurtma/'+number+'?paid=1&success=1')
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM click_transactions').fetchone()[0],0)
            self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'pending')

    def test_click_02_replay_and_order_mapping(self):
        oid,_,amount=self.pending();f=self.form(oid,amount)
        self.assertEqual(self.callback(self.form(oid,amount,'1',888))['error'],-6)
        first=self.callback(f);self.assertEqual(first['error'],0)
        self.assertEqual(first,self.callback(f));tid=first['merchant_prepare_id']
        self.assertEqual(self.callback(self.form(oid,amount,'1',tid+1))['error'],-6)
        self.assertEqual(self.callback(self.form(oid,amount,'1',tid))['error'],0)
        self.assertEqual(self.callback(self.form(oid,amount,'1',tid))['error'],-4)
        self.assertEqual(self.callback(self.form(oid,amount,'1',tid,error='-1'))['error'],-4)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM payment_events WHERE new_status='paid' AND payment_id IN (SELECT id FROM payments WHERE order_id=?)",(oid,)).fetchone()[0],1)
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(10,2))

    def test_click_03_cancel_and_expiry(self):
        oid,_,amount=self.pending();tid=self.callback(self.form(oid,amount))['merchant_prepare_id']
        cancel=self.form(oid,amount,'1',tid,error='-1')
        for _ in range(2):self.assertEqual(self.callback(cancel)['error'],-9)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone(),(10,0))
            self.assertEqual(db.execute('SELECT status FROM orders WHERE id=?',(oid,)).fetchone()[0],'cancelled')
        self.app.RATE_LIMIT.clear()
        oid,_,amount=self.pending()
        with database(self.app.DB) as db:db.execute('UPDATE orders SET reserve_expires_at=1 WHERE id=?',(oid,))
        # A unique provider transaction, correctly signed.
        f=self.form(oid,amount);f['click_trans_id']='5679'
        f['sign_string']=hashlib.md5(('5679'+'1234'+'synthetic-click-secret'+str(oid)+amount+'0'+f['sign_time']).encode()).hexdigest()
        self.assertEqual(self.callback(f)['error'],-9)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],0)


    def test_click_04_sweep_without_callback_and_disabled_scheduler(self):
        oid,_,amount=self.pending()
        with database(self.app.DB) as db:db.execute('UPDATE orders SET reserve_expires_at=1 WHERE id=?',(oid,))
        server=object.__new__(self.app.MarketServer)
        with patch.dict(os.environ,{'HAO_CLICK_ENABLED':'0'}):server.service_actions()
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT status FROM orders WHERE id=?',(oid,)).fetchone()[0],'new')
        with patch.dict(os.environ,{'HAO_CLICK_ENABLED':'1','HAO_CLICK_SERVICE_ID':'1234','HAO_CLICK_SECRET':'synthetic-click-secret'}):
            server.service_actions()
            server.next_expiry=0;server.service_actions()
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT status FROM orders WHERE id=?',(oid,)).fetchone()[0],'cancelled')
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM payment_events WHERE reference='click:expiry'").fetchone()[0],1)


if __name__=='__main__':
    suite=unittest.TestSuite(ClickTests(n) for n in unittest.defaultTestLoader.getTestCaseNames(ClickTests) if n.startswith('test_click_'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
