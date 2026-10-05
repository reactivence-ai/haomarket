"""Local HTTPS cookie/CSRF prerequisites; no tunnel, DNS or provider traffic."""
import os
import urllib.request
import unittest
from unittest.mock import patch
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests


class TunnelPreparation(ExistingFixture,CommerceTests):
    def test_secure_cookie_over_local_proxy_hop(self):
        # Fresh request without cookie, modelling the tunnel's HTTP origin hop.
        with patch.object(self.app,'COOKIE_SECURE',True):
            with urllib.request.urlopen(self.base+'/sessiya-tokeni') as response:
                cookie=response.headers['Set-Cookie']
                for flag in ('Secure','HttpOnly','SameSite=Lax','Path=/'):self.assertIn(flag,cookie)
                self.assertNotIn('Domain=',cookie)

    def test_csrf_and_disabled_callbacks(self):
        self.assertEqual(self.request('/profil',{'_token':'incorrect'})[0],403)
        with patch.dict(os.environ,{'HAO_CLICK_ENABLED':'0','HAO_CLICK_HOSTED_ENABLED':'0'}):
            for route in ('prepare','complete'):
                self.assertEqual(self.request('/payments/click/'+route,{'action':'0'})[0],404)
        self.login('operator') # Existing CSRF-protected login still works.

    def test_configured_https_origin(self):
        with patch.dict(os.environ,{'HAO_BASE_URL':'https://shop.example.test'}):
            self.assertEqual(self.app.mailer.base_url(),'https://shop.example.test')
        with patch.dict(os.environ,{'HAO_BASE_URL':'http://shop.example.test'}):
            with self.assertRaises(ValueError):self.app.mailer.base_url()


if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(TunnelPreparation(n) for n in TunnelPreparation.__dict__ if n.startswith('test_')))
    raise SystemExit(not result.wasSuccessful())
