"""Shared UI / PWA / full purchase HTTP checks on a temporary DB copy."""
import json
import re
import unittest
from test_p1 import P1Tests
from test_p0 import database

class ReleaseTests(P1Tests):
    def test_release_01_full_customer_path(self):
        self.login()
        status,catalog,_=self.request('/katalog')
        self.assertEqual(status,200);self.assertIn('P1 Test Product',catalog)
        status,product,_=self.request(f'/mahsulot/test-{self.pid}')
        self.assertEqual(status,200);self.assertIn('name="variant_id"',product)
        self.add(1)
        status,body,_=self.request(f'/savat/{self.pid}',{'_token':self.csrf,'_method':'PATCH','quantity':'3','variant_id':str(self.variant)},multipart=True)
        self.assertEqual(status,200);self.assertEqual(json.loads(body)['cart_count'],3)
        for path in ['/katalog',f'/mahsulot/test-{self.pid}','/savat','/rasmiylashtirish','/profil']:
            status,body,headers=self.request(path)
            self.assertEqual(status,200)
            self.assertIn('data-cart-count>3</span>',body)
            self.assertEqual(body.count('class="market-header"'),1)
            self.assertIn('width=device-width',body)
            self.assertIn('/assets/marketplace.css',body)
            self.assertIn('/manifest.webmanifest',body)
            self.assertEqual(headers.get('Cache-Control'),'no-store')
        status,body,_=self.request('/rasmiylashtirish',{'_token':self.csrf,'address_choice':'new','shipping_address':'','payment_method':'cash'})
        self.assertEqual(status,422);self.assertIn('role="alert"',body)
        uid,email,phone=self.accounts['customer']
        with database(self.app.DB) as db:
            aid=db.execute('INSERT INTO addresses(user_id,label,recipient_name,phone,region,district,street,is_default,created_at) VALUES(?,?,?,?,?,?,?,1,1)',(uid,'Test','Test Buyer',phone,'Test Region','Test District','Test Street 17')).lastrowid
        status,body,headers=self.request('/rasmiylashtirish',self.delivery_data({'_token':self.csrf,'address_choice':f'saved:{aid}','payment_method':'cash'}))
        self.assertEqual(status,303)
        status,body,_=self.request(headers['Location'])
        self.assertEqual(status,200);self.assertIn('Test Street 17',body);self.assertIn('369,000',body)
        with database(self.app.DB) as db:
            order=db.execute('SELECT id,total,address_text FROM orders WHERE number=?',(headers['Location'].rsplit('/',1)[-1],)).fetchone()
            self.assertEqual(order[1],self.price*3)
            self.assertEqual(db.execute('SELECT variant_id,quantity FROM order_items WHERE order_id=?',(order[0],)).fetchone(),(self.variant,3))

    def test_release_02_shared_images_and_claims(self):
        for path in ['/','/katalog','/mahsulot/test-201']:
            status,body,_=self.request(path);self.assertEqual(status,200)
            self.assertIn('/assets/photo-pending.svg',body)
            self.assertNotIn('src="/assets/market/toys.png"',body)
            self.assertIn('tasdiqlanmagan',body)
            for claim in ['14 kun','Bepul yetkazib','Click orqali','1?3 ish kuni','tekshirilgan sotuvchidan']:
                self.assertNotIn(claim,body)
        self.assertEqual(self.request('/assets/market/toys.png')[0],200)  # file preserved

    def test_release_03_pwa_public_assets(self):
        status,body,headers=self.request('/manifest.webmanifest');self.assertEqual(status,200)
        manifest=json.loads(body);self.assertEqual(manifest['scope'],'/');self.assertEqual(manifest['display'],'standalone')
        for icon in manifest['icons']:self.assertEqual(self.request(icon['src'])[0],200)
        status,worker,headers=self.request('/sw.js');self.assertEqual(status,200)
        self.assertEqual(headers['Cache-Control'],'no-cache')
        public=worker.split('const PUBLIC = ',1)[1].split(';',1)[0]
        urls=re.findall(r"'([^']+)'",public)
        for url in urls:
            self.assertTrue(url=='/offline.html' or url.startswith('/assets/'))
            self.assertEqual(self.request(url)[0],200)
        for private in ['/savat','/profil','/rasmiylashtirish','/buyurtma','/sessiya-tokeni']:
            self.assertNotIn(private,urls)
        self.assertIn("request.method !== 'GET'",worker)
        self.assertIn("request.mode === 'navigate'",worker)
        self.assertIn("url.search || !PUBLIC.includes(url.pathname)",worker)
        self.assertNotIn('cache.put(request,response.clone())',worker.split("if (request.mode === 'navigate')")[1].split('return;')[0])
        status,offline,_=self.request('/offline.html');self.assertEqual(status,200)
        self.assertNotIn('csrf',offline);self.assertNotIn('Test Buyer',offline)

    def test_release_04_catalog_filter_state(self):
        import html
        from urllib.parse import parse_qs, urlparse
        status,body,_=self.request('/katalog?q=P1&category=Test&sort=price_desc')
        self.assertEqual(status,200)
        self.assertTrue('name="category" value="Test"' in body, 'Category missing from search/sort form')
        self.assertIn('value="price_desc" selected',body)
        self.assertIn('value="p1"',body)
        links=re.findall(r'href="(/katalog\?[^"]+)"',body)
        categories=[parse_qs(urlparse(html.unescape(link)).query) for link in links if 'category=' in link]
        self.assertTrue(categories)
        for params in categories:
            self.assertEqual(params.get('q'),['p1'])
            self.assertEqual(params.get('sort'),['price_desc'])
        self.assertIn('P1 Test Product',body)
        self.assertNotIn('name="category" value="Test"',self.request('/')[1])

    def test_release_05_single_search_and_combined_results(self):
        from html.parser import HTMLParser
        class Inputs(HTMLParser):
            def __init__(self):
                super().__init__(); self.queries = 0
            def handle_starttag(self, tag, attrs):
                if tag == 'input' and dict(attrs).get('name') == 'q': self.queries += 1
        for path in ['/', '/index.html', '/katalog', '/katalog?q=P1&category=Test&sort=price_asc', f'/mahsulot/test-{self.pid}']:
            status, body, _ = self.request(path)
            self.assertEqual(status, 200)
            parser = Inputs(); parser.feed(body)
            self.assertEqual(parser.queries, 1, path)
        with database(self.app.DB) as db:
            for name, category, price, active in [('SearchProbe Cheap','Erkaklar',10000,1),('SearchProbe Dear','Erkaklar',90000,1),('SearchProbe Other','Ayollar',20000,1),('SearchProbe Hidden','Erkaklar',30000,0),('Unmatched','Erkaklar',40000,1)]:
                db.execute("INSERT INTO catalog_products(name,slug,category,price,image,active,created_at,updated_at) VALUES(?,?,?,?,?,?,1,1)",(name,name.lower().replace(' ','-'),category,price,'/assets/photo-pending.svg',active))
        for sort, first, second in [('price_asc','Cheap','Dear'),('price_desc','Dear','Cheap')]:
            status, body, _ = self.request('/katalog?q=SearchProbe&category=Erkaklar&sort='+sort)
            self.assertEqual(status, 200)
            self.assertIn('2 ta mahsulot', body)
            self.assertLess(body.index('SearchProbe '+first), body.index('SearchProbe '+second))
            for excluded in ['SearchProbe Other','SearchProbe Hidden','Unmatched']:
                self.assertNotIn(excluded, body)
            self.assertIn('name="category" value="Erkaklar"',body)
            self.assertIn('value="'+sort+'" selected',body)
        body = self.request('/katalog?q=NoSuchSearchProbe&category=Erkaklar&sort=price_asc')[1]
        self.assertIn('0 ta mahsulot',body)

if __name__=='__main__':
    import sys
    sys.dont_write_bytecode=True
    suite=unittest.TestSuite(ReleaseTests(n) for n in sorted(dir(ReleaseTests)) if n.startswith('test_release_'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
