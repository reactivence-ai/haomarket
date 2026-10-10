"""Existing route regressions over a real Waitress socket and private copies."""
import concurrent.futures
import importlib.util
import os
import sys
import threading
import time
import unittest
from types import SimpleNamespace
from waitress import create_server, wasyncore
from test_role_workflow import RoleWorkflow
from test_p0 import database


class WaitressTests(RoleWorkflow):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.http.shutdown();cls.http.server_close();cls.thread.join()
        cls.previous=sys.modules.get('server');sys.modules['server']=cls.app
        spec=importlib.util.spec_from_file_location('hao_wsgi_test',cls.root/'wsgi_app.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        cls.application=module.Application('lan','http://127.0.0.1')
        class ResetTestAttempts:
            def clear(self):
                # Existing role test deliberately resets attempts between actors.
                # Apply that fixture operation to its private durable state too.
                state=cls.app.persistent_state()
                if state:
                    state.begin().execute('DELETE FROM attempts');state.finish(True)
        cls.app.RATE_LIMIT=ResetTestAttempts()
        cls.transport=create_server(cls.application,host='127.0.0.1',port=0,threads=4,asyncore_loop_timeout=.1)
        cls.base='http://127.0.0.1:'+str(cls.transport.effective_port)
        cls.thread=threading.Thread(target=cls.transport.run);cls.thread.start()
        def stop():
            cls.application.drain();cls.transport.task_dispatcher.shutdown(timeout=20)
            cls.transport.close();wasyncore.close_all(cls.transport._map,ignore_all=True)
        cls.http=SimpleNamespace(shutdown=stop,server_close=lambda:None)

    def setUp(self):
        os.environ['HAO_STATE_PATH']=str(self.root/(self._testMethodName+'.sqlite'))
        self.app._STATE=None
        super().setUp()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        if cls.previous:sys.modules['server']=cls.previous
        else:sys.modules.pop('server',None)

    def test_static_pwa_csrf_and_private_paths(self):
        for route in ['/assets/photo-pending.svg','/assets/original/app.js','/sw.js','/manifest.webmanifest','/offline.html']:
            status,body,headers=self.request(route)
            self.assertEqual(status,200);self.assertTrue(body);self.assertEqual(headers['X-Content-Type-Options'],'nosniff')
        for route in ['/.env','/runtime_state.py','/assets/../server.py','/.audit/haomarket.db']:
            self.assertEqual(self.request(route)[0],404)
        self.assertEqual(self.request('/kirish',{'_token':'wrong'})[0],403)

    def test_parallel_checkout_once(self):
        self.login();self.add(1)
        fields=self.delivery_data({'_token':self.csrf,'address_choice':'new','shipping_address':'Synthetic Street 12','customer_name':'Test Customer','customer_phone':self.accounts['customer'][2],'payment_method':'cash'})
        with database(self.app.DB) as db:before=db.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
        with concurrent.futures.ThreadPoolExecutor(2) as pool:codes=list(pool.map(lambda _:self.request('/rasmiylashtirish',fields)[0],range(2)))
        self.assertTrue(all(c in (303,409) for c in codes),codes)
        with database(self.app.DB) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0],before+1)
            self.assertEqual(db.execute('SELECT reserved FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],1)

    def test_sqlite_writer_contention(self):
        self.login('warehouse')
        with database(self.app.DB) as locked:
            locked.execute('BEGIN IMMEDIATE')
            with concurrent.futures.ThreadPoolExecutor(1) as pool:
                started=time.monotonic()
                future=pool.submit(self.post,f'/admin/variants/{self.variant}/stock',quantity='1',kind='receipt',expected_stock='10',key='waitress-contention',reason='Isolated contention test')
                time.sleep(.4);self.assertFalse(future.done());locked.commit()
                self.assertEqual(future.result()[0],303)
                self.assertGreater(time.monotonic()-started,.4)
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT stock FROM product_variants WHERE id=?',(self.variant,)).fetchone()[0],11)


if __name__=='__main__':
    names=['test_static_pwa_csrf_and_private_paths','test_parallel_checkout_once','test_sqlite_writer_contention',
           'test_roles_endpoint_matrix','test_handoff_statuses_replay_and_payment_separation',
           'test_commerce_03_safe_gallery_and_confirmation']
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(WaitressTests(n) for n in names))
    raise SystemExit(not result.wasSuccessful())
