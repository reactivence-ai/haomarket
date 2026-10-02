"""P0 regression tests. Only synthetic data under project/.audit is modified."""
import contextlib
import gc
import http.cookiejar
import importlib.util
import json
import re
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent

@contextlib.contextmanager
def database(path):
    with contextlib.closing(sqlite3.connect(path)) as db:
        with db:
            yield db

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

class P0Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT / ".audit").mkdir(exist_ok=True)
        cls.temp = tempfile.TemporaryDirectory(prefix="p0-", dir=ROOT / ".audit")
        cls.root = pathlib.Path(cls.temp.name)
        for name in ("server.py", "catalog_wizard.py", "mailer.py", "delivery.py", "admin_workflow.py", "admin_catalog.py", "admin_reports.py", "commerce.py", "click_payments.py", "admin_settings.py", "storefront.py", "index.html", "restored", "assets", "tools", "manifest.webmanifest", "sw.js", "offline.html"):
            source = ROOT / name
            if source.is_dir():
                shutil.copytree(source, cls.root / name, ignore=shutil.ignore_patterns("__pycache__"))
            else:
                shutil.copy2(source, cls.root / name)
        sys.path.insert(0, str(cls.root))
        spec = importlib.util.spec_from_file_location("hao_p0_fixture", cls.root / "server.py")
        cls.app = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.app)
        cls.app.COOKIE_SECURE = False
        cls.app.setup_db()
        cls.app.seed_operations()
        cls.app.seed_market_expansion()
        cls.app.sync_catalog_products()
        with database(cls.app.DB) as db:
            digest, salt = cls.app.password_hash("SyntheticTest123")
            for user_id in (1, 2):
                db.execute("INSERT INTO users(id,name,email,phone,password_hash,salt,created_at,email_verified_at) VALUES(?,?,?,?,?,?,1,1)",
                           (user_id, "Test Buyer", f"buyer{user_id}@example.test", f"+99890000000{user_id}", digest, salt))
                db.execute("INSERT INTO addresses(id,user_id,label,recipient_name,phone,region,district,street,landmark,is_default,created_at) VALUES(?,?,?,?,?,?,?,?,?,1,1)",
                           (user_id,user_id,"Test Home","Test Recipient",f"+99890000000{user_id}","Test Region","Test District",f"Test Street {user_id}","Test Landmark"))
            cls.pid, cls.price = db.execute("SELECT id,price FROM catalog_products ORDER BY id LIMIT 1").fetchone()
            cls.variant = db.execute("SELECT id FROM product_variants WHERE product_id=? ORDER BY id LIMIT 1", (cls.pid,)).fetchone()[0]
        # Files used to prove blocking are synthetic, never actual secrets.
        for name in (".env", "private.db", "private.db-wal", "private.db-shm", "private.log", "private.py", "tools/private_test.py", "assets/products/private.db", "assets/products/private.py"):
            target = cls.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("synthetic-private-marker", encoding="utf-8")
        class QuietHandler(cls.app.Handler):
            def log_message(self, *args):
                pass
        cls.http = cls.app.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
        cls.base = "http://127.0.0.1:" + str(cls.http.server_port)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()
        gc.collect()
        # Verify the recursive cleanup target remains inside the fixture directory.
        if not cls.root.resolve().is_relative_to((ROOT / ".audit").resolve()):
            raise RuntimeError("Unexpected cleanup target")
        cls.temp.cleanup()

    def setUp(self):
        self.app.RATE_LIMIT.clear()
        self.client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), NoRedirect())
        self.csrf = json.loads(self.request("/sessiya-tokeni")[1])["csrf"]

    def request(self, path, fields=None, multipart=False, method=None, raw=None, content_type=None):
        headers = {}
        body = raw
        if fields is not None:
            if multipart:
                boundary = "----BrowserFormBoundaryP0"
                body = ("".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k,v in fields.items()) + f"--{boundary}--\r\n").encode("utf-8")
                headers["Content-Type"] = "multipart/form-data; boundary=" + boundary
            else:
                body = urllib.parse.urlencode(fields).encode()
                headers["Content-Type"] = "application/x-www-form-urlencoded"
            headers["Accept"] = "application/json"
        if content_type:
            headers["Content-Type"] = content_type
        request = urllib.request.Request(self.base + path, data=body, headers=headers, method=method)
        try:
            response = self.client.open(request, timeout=5)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, response.read().decode("utf-8", errors="replace"), response.headers

    def login(self):
        status, _, _ = self.request("/kirish", {"_token":self.csrf,"email":"buyer1@example.test","password":"SyntheticTest123"})
        self.assertEqual(status,303)
        self.csrf = json.loads(self.request("/sessiya-tokeni")[1])["csrf"]

    def add(self, quantity=1):
        status, body, _ = self.request(f"/savat/{self.pid}", {"_token":self.csrf,"quantity":str(quantity),"variant_id":str(self.variant)}, multipart=True)
        self.assertEqual(status,200)
        return json.loads(body)

    def order_count(self):
        with database(self.app.DB) as db:
            return db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]

    def test_static_allowlist_and_private_paths(self):
        for path in ("/assets/original/app.css", "/assets/original/app.js", "/assets/marketplace.css", "/assets/cart-session-fix.js", "/assets/products/demo/hao-0001.webp"):
            for method in ("GET", "HEAD"):
                with self.subTest(path=path,method=method):
                    self.assertEqual(self.request(path,method=method)[0],200)
        names = (".env","haomarket.db","haomarket.db-wal","haomarket.db-shm","private.log","server.py","tools/test_p0.py","backups/code.zip")
        for name in names:
            for path in ("/"+name, "/assets/../"+name, "/assets/%2e%2e/"+name, "/assets/%2e%2e%5c"+name):
                for method in ("GET","HEAD"):
                    with self.subTest(path=path,method=method):
                        status,body,_=self.request(path,method=method)
                        self.assertIn(status,(404,405))
                        self.assertNotIn("synthetic-private-marker",body)
        for path in ("/assets/products/private.db","/assets/products/private.py"):
            self.assertEqual(self.request(path)[0],404)

    def test_browser_multipart_add_and_quantity(self):
        self.assertEqual(self.add(1)["quantity"],1)
        status,body,_ = self.request(f"/savat/{self.pid}", {"_token":self.csrf,"_method":"PATCH","quantity":"3","variant_id":str(self.variant)},multipart=True)
        self.assertEqual(status,200)
        self.assertEqual(json.loads(body)["quantity"],3)
        self.assertEqual(json.loads(body)["cart_count"],3)
        self.assertEqual(self.request("/savat")[0],200)
        status,_,_=self.request(f"/savat/{self.pid}",{"_token":"invalid","quantity":"1"},multipart=True)
        self.assertEqual(status,403)

    def delivery_data(self,fields):
        """Legacy regression fixtures deliberately use a configured zero test fee."""
        assert pathlib.Path(self.app.DB).resolve().is_relative_to((ROOT/'.audit').resolve())
        with database(self.app.DB) as db:
            row=db.execute("SELECT id FROM delivery_regions WHERE name='Test Region' ORDER BY id LIMIT 1").fetchone()
            cid=row[0] if row else db.execute("INSERT INTO delivery_regions(name) VALUES('Test Region')").lastrowid
            mid=db.execute("INSERT INTO delivery_methods(region_id,name,fee,eta) VALUES(?,'Synthetic free delivery',0,'Test duration')",(cid,)).lastrowid
        data={'_token':self.csrf,'delivery_region':'Test Region','delivery_method':str(mid),**fields}
        status,page,_=self.request('/rasmiylashtirish',{**data,'checkout_action':'quote'})
        self.assertEqual(status,200)
        token=re.search(r'name="delivery_quote" value="([^"]+)"',page)
        self.assertIsNotNone(token)
        return {**data,'delivery_quote':token[1]}

    def test_bad_form_does_not_crash(self):
        status,_,_=self.request(f"/savat/{self.pid}",raw=b"broken",content_type="multipart/form-data")
        self.assertEqual(status,400)
        status,_,_=self.request(f"/savat/{self.pid}",raw=b"x"*64001,content_type="application/x-www-form-urlencoded")
        self.assertEqual(status,400)
        self.assertEqual(self.request("/")[0],200)

    def test_checkout_total_and_cash_only(self):
        self.login();self.add(2)
        status,body,_=self.request("/rasmiylashtirish")
        self.assertEqual(status,200)
        self.assertIn(f'{self.price*2//100:,} so‘m</p>',body)
        self.assertIn('value="saved:1"',body)
        self.assertNotIn('value="saved:2"',body)
        self.assertIn('value="cash"',body)
        self.assertNotIn('value="click"',body)
        self.assertNotIn('value="payme"',body)
        before=self.order_count()
        for payment in ("click","payme"):
            status,body,_=self.request("/rasmiylashtirish",{"_token":self.csrf,"address_choice":"saved:1","payment_method":payment})
            self.assertEqual(status,422)
            self.assertIn('role="alert"',body)
        self.assertEqual(self.order_count(),before)

    def test_missing_and_foreign_address_rejected(self):
        self.login();self.add()
        before=self.order_count()
        for fields in ({},{"address_choice":"new","shipping_address":" "},{"address_choice":"saved:2"},{"address_choice":"saved:99999"}):
            status,body,_=self.request("/rasmiylashtirish",{"_token":self.csrf,"payment_method":"cash",**fields})
            self.assertEqual(status,422)
            self.assertIn('role="alert"',body)
        self.assertEqual(self.order_count(),before)

    def test_saved_address_and_server_total_persist(self):
        self.login();self.add(2)
        status,_,headers=self.request("/rasmiylashtirish",self.delivery_data({"_token":self.csrf,"address_choice":"saved:1","shipping_address":"Tampered Address","customer_name":"Tampered Name","customer_phone":"invalid","payment_method":"cash","total":"1"}))
        self.assertEqual(status,303)
        number=headers["Location"].rsplit("/",1)[-1]
        with database(self.app.DB) as db:
            row=db.execute("SELECT address_text,customer_name,phone,total,payment_method FROM orders WHERE number=?",(number,)).fetchone()
        self.assertEqual(row,("Test Region, Test District, Test Street 1, Test Landmark","Test Recipient","+998900000001",self.price*2,"cash"))
        self.assertEqual(self.request(headers["Location"])[0],200)

    def test_new_address_persists(self):
        self.login();self.add()
        status,_,headers=self.request("/rasmiylashtirish",self.delivery_data({"_token":self.csrf,"address_choice":"new","shipping_address":"New Test Street 42","customer_name":"New Recipient","customer_phone":"+998900000003","payment_method":"cash"}),multipart=True)
        self.assertEqual(status,303)
        with database(self.app.DB) as db:
            row=db.execute("SELECT address_text,customer_name FROM orders WHERE number=?",(headers["Location"].rsplit("/",1)[-1],)).fetchone()
        self.assertEqual(row,("Test Region, New Test Street 42","New Recipient"))

    def test_existing_regression_tools(self):
        for tool in ("check_cart_flows.py","check_integrity.py"):
            result=subprocess.run([sys.executable,"-B",str(self.root/"tools"/tool),self.base],cwd=self.root,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    unittest.main(verbosity=2)
