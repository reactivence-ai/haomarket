"""Click-only acceptance on copies with existing accounts; no provider traffic."""
import json
import sqlite3
import unittest
from unittest.mock import patch
import os
from test_panel_audit import PanelAudit
from test_delivery import DeliveryTests
from test_p0 import database


class ClickReview(PanelAudit):
    def test_review_malformed_signature(self):
        oid,_,amount=self.pending()
        for signature in ('\u0100'*32,'g'*32,'','a'*31):
            f={**self.form(oid,amount),'sign_string':signature}
            with database(self.app.DB) as db:
                db.row_factory=sqlite3.Row;db.execute('BEGIN IMMEDIATE')
                result=self.app.click_payments.callback(db,f,'0','1234','synthetic-click-secret',self.app.change_order_status)
                self.assertEqual(result['error'],-1)
                self.assertEqual(db.execute('SELECT count(*) FROM click_transactions').fetchone()[0],0)
            self.assertEqual(self.callback(f)['error'],-1)

    def test_review_only_complete_pays_and_shipping_is_separate(self):
        oid,number,amount=self.pending()
        tid=self.callback(self.form(oid,amount))['merchant_prepare_id']
        complete=self.form(oid,amount,'1',tid)
        for changes,expected in [({'sign_string':'0'*32},-1),({'amount':'1.00'},-1),({'error':'1'},-8)]:
            self.assertEqual(self.callback({**complete,**changes})['error'],expected)
        self.request('/buyurtma/'+number+'?paid=1&success=1&status=paid')
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'pending')
            self.assertEqual(db.execute('SELECT status FROM orders WHERE id=?',(oid,)).fetchone()[0],'new')
        self.assertEqual(self.callback(complete)['error'],0)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT status FROM orders WHERE id=?',(oid,)).fetchone()[0],'new')
            self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'paid')
        self.login('operator');self.assertEqual(self.post(f'/admin/orders/{oid}/status',status='warehouse')[0],303)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT status FROM payments WHERE order_id=?',(oid,)).fetchone()[0],'paid')

    def test_review_provider_cancel_then_success_rejected(self):
        oid,_,amount=self.pending();tid=self.callback(self.form(oid,amount))['merchant_prepare_id']
        self.assertEqual(self.callback(self.form(oid,amount,'1',tid,error='-5017'))['error'],-9)
        self.assertEqual(self.callback(self.form(oid,amount,'1',tid))['error'],-9)
        self.assertEqual(self.callback(self.form(oid,amount))['error'],-9)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM payment_events WHERE new_status='paid' AND payment_id IN (SELECT id FROM payments WHERE order_id=?)",(oid,)).fetchone()[0],0)

    def test_review_http_field_validation(self):
        oid,_,amount=self.pending();f=self.form(oid,amount)
        missing=dict(f);del missing['sign_time']
        self.assertEqual(self.callback(missing)['error'],-8)
        with patch.dict(os.environ,{'HAO_CLICK_ENABLED':'1','HAO_CLICK_SERVICE_ID':'1234','HAO_CLICK_SECRET':'synthetic-click-secret'}):
            status,body,_=self.request('/payments/click/complete',f)
        self.assertEqual(status,200);self.assertEqual(json.loads(body)['error'],-8)


if __name__=='__main__':
    names=[n for n in unittest.defaultTestLoader.getTestCaseNames(ClickReview) if n.startswith(('test_click_','test_review_','test_audit_08','test_audit_09'))]
    suite=unittest.TestSuite([*(ClickReview(n) for n in names),DeliveryTests('test_shipping_01_total_snapshot_operator_and_forgery'),DeliveryTests('test_shipping_05_click_final_amount_and_disabled')])
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
