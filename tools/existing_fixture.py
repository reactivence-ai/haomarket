"""Audit harness: copy existing review accounts, never INSERT or reset a user."""
import contextlib
import http.cookiejar
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sqlite3
import threading
import sys
import urllib.request
from unittest.mock import patch
from test_p0 import ROOT, NoRedirect, database

SOURCE=ROOT/'.audit/manual-20260930-144940-597a'


class ExistingFixture:
    @classmethod
    def setUpClass(cls):
        cls.root=ROOT/'.audit'/('actions-'+secrets.token_hex(6));cls.root.mkdir()
        for name in ('index.html','restored','assets','manifest.webmanifest','sw.js','offline.html'):
            src=ROOT/name
            if src.is_dir():shutil.copytree(src,cls.root/name)
            else:shutil.copy2(src,cls.root/name)
        for src in ROOT.glob('*.py'):shutil.copy2(src,cls.root/src.name)
        for name in ('ADMIN_LOGIN.txt','LOGIN.txt'):shutil.copy2(SOURCE/name,cls.root/name)
        cls.template=cls.root/'baseline.db'
        with contextlib.closing(sqlite3.connect((SOURCE/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as src,contextlib.closing(sqlite3.connect(cls.template)) as dst:src.backup(dst)
        cls.environment=patch.dict(os.environ,{'HAO_ENV_FILE':str(cls.root/'absent.env'),'HAO_DB_PATH':str(cls.root/'initial.db'),'HAO_CLICK_ENABLED':'0','HAO_PAYMENT_MODE':'disabled','HAO_MAIL_MODE':'disabled'})
        cls.environment.start()
        sys.path.insert(0,str(cls.root))
        spec=importlib.util.spec_from_file_location('hao_actions',cls.root/'server.py');cls.app=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.app)
        cls.app.COOKIE_SECURE=False;cls.accounts={};cls.passwords={}
        text=(SOURCE/'ADMIN_LOGIN.txt').read_text(encoding='utf-8')
        with database(cls.template) as db:
            for role in ('superadmin','product_admin','operator','warehouse','customer'):
                part=(SOURCE/'LOGIN.txt').read_text(encoding='utf-8') if role=='customer' else text.split('Role: '+role+'\n')[1]
                email=re.search(r'Email: (.+)',part)[1].strip();cls.passwords[role]=re.search(r'Password: (.+)',part)[1].strip()
                cls.accounts[role]=db.execute('SELECT id,email,phone FROM users WHERE email=?',(email,)).fetchone()
                assert cls.accounts[role], 'Existing account missing'
            cls.user_snapshot=db.execute('SELECT * FROM users ORDER BY id').fetchall()
        class Quiet(cls.app.Handler):
            def log_message(self,*args):pass
        cls.http=cls.app.ThreadingHTTPServer(('127.0.0.1',0),Quiet);cls.base='http://127.0.0.1:'+str(cls.http.server_port)
        cls.thread=threading.Thread(target=cls.http.serve_forever,daemon=True);cls.thread.start()

    def setUp(self):
        self.app.DB=self.root/(self._testMethodName+'.db')
        with contextlib.closing(sqlite3.connect(self.template)) as src,contextlib.closing(sqlite3.connect(self.app.DB)) as dst:src.backup(dst)
        self.app.setup_db();self.app.RATE_LIMIT.clear();self.app.SESSIONS.clear()
        with database(self.app.DB) as db:
            self.pid=db.execute("INSERT INTO catalog_products(name,slug,category,price,image,active,created_at,updated_at) VALUES(?,?,'Test',12300000,'/assets/photo-pending.svg',1,1,1)",('P1 Test Product','audit-'+secrets.token_hex(8))).lastrowid
            self.variant=db.execute("INSERT INTO product_variants(product_id,size,color,stock,reserved) VALUES(?,'M','Test',10,0)",(self.pid,)).lastrowid
            self.price=12300000;self.variants=[self.variant];self.app.sync_inventory(db,self.pid)
        self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
        self.csrf=json.loads(self.request('/sessiya-tokeni')[1])['csrf']

    def post(self, path, **fields):
        # Existing UI requires an explicit assignee when multiple warehouses exist.
        if fields.get('status')=='warehouse' and 'warehouse_id' not in fields:
            fields['warehouse_id']=str(self.accounts['warehouse'][0])
        return super().post(path, **fields)

    def login(self,role='customer'):
        self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
        self.csrf=json.loads(self.request('/sessiya-tokeni')[1])['csrf']
        self.assertEqual(self.request('/kirish',{'_token':self.csrf,'email':self.accounts[role][1],'password':self.passwords[role]})[0],303)
        self.csrf=json.loads(self.request('/sessiya-tokeni')[1])['csrf']

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown();cls.http.server_close();cls.thread.join();cls.environment.stop()
        # Keep ignored per-test DBs for independent evidence, never print their rows.
        print('Audit evidence:',str(cls.root.relative_to(ROOT)))
