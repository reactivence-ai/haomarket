"""Readiness must fail closed without leaking private paths or creating databases."""
import io
import logging
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from service_health import check
from wsgi_app import Application

class HealthTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.db=Path(self.temp.name)/'private-shop.sqlite';self.state=Path(self.temp.name)/'private-session.sqlite'
        for p,table in ((self.db,'orders'),(self.state,'sessions')):
            with closing(sqlite3.connect(p)) as db:db.execute('CREATE TABLE '+table+'(id INTEGER)');db.commit()
    def call(self,method='GET',profile='lan',scheme='http',**extra):
        response=[]
        with patch('wsgi_app.server.DB',self.db),patch('wsgi_app.server.persistent_state',return_value=None),patch.dict(os.environ,HAO_STATE_PATH=str(self.state)):
            body=Application(profile,'https://example.test')({'PATH_INFO':'/healthz','REQUEST_METHOD':method,'HTTP_HOST':'example.test','wsgi.url_scheme':scheme,'wsgi.input':io.BytesIO(),**extra},lambda status,headers:response.append((status,dict(headers))))
        return response[0],b''.join(body)
    def test_readiness_and_head(self):
        response,body=self.call();self.assertEqual(response[0],'200 OK');self.assertEqual(body,b'{"status":"ok"}');self.assertEqual(response[1]['Cache-Control'],'no-store');self.assertEqual(self.call('HEAD')[1],b'')
    def test_missing_and_corrupt_database_no_leak(self):
        self.state.unlink();self.assertFalse(check(self.db,self.state));self.assertFalse(self.state.exists())
        response,body=self.call();self.assertTrue(response[0].startswith('503'));self.assertEqual(body,b'{"status":"unavailable"}');self.assertNotIn(b'private',body)
        self.state.write_bytes(b'not a sqlite database');self.assertTrue(self.call()[0][0].startswith('503'))
    def test_https_guard_applies_to_health(self):
        self.assertTrue(self.call(profile='https-staging')[0][0].startswith('400'))
        self.assertTrue(self.call(profile='https-staging',scheme='https')[0][0].startswith('200'))
    def test_trusted_http_redirect(self):
        response,body=self.call(profile='https-staging',HTTP_X_FORWARDED_PROTO='http',PATH_INFO='/katalog',QUERY_STRING='q=oq%20kiyim&page=2')
        self.assertEqual(response[0],'308 Permanent Redirect')
        self.assertEqual(response[1]['Location'],'https://example.test/katalog?q=oq%20kiyim&page=2')
        self.assertEqual(body,b'')
        self.assertTrue(self.call(method='POST',profile='https-staging',HTTP_X_FORWARDED_PROTO='http')[0][0].startswith('400'))
        self.assertTrue(self.call(profile='https-staging',HTTP_X_FORWARDED_PROTO='http',HTTP_HOST='other.test')[0][0].startswith('400'))

    def test_waitress_strips_untrusted_http_hint(self):
        from waitress.proxy_headers import proxy_headers_middleware
        app=proxy_headers_middleware(Application('https-staging','https://example.test'),trusted_proxy='127.0.0.1',trusted_proxy_headers={'x-forwarded-proto'},clear_untrusted=True)
        for peer,expected in [('127.0.0.1','308'),('192.0.2.1','400')]:
            response=[]
            with patch('wsgi_app.server.persistent_state',return_value=None):
                body=app({'REMOTE_ADDR':peer,'HTTP_HOST':'example.test','HTTP_X_FORWARDED_PROTO':'http','wsgi.url_scheme':'http','REQUEST_METHOD':'GET','PATH_INFO':'/katalog','QUERY_STRING':'q=a%2Fb'},lambda status,headers:response.append(status))
            self.assertTrue(response[0].startswith(expected))

    def test_diagnostics_keep_category_not_message(self):
        from run_service import RedactedDiagnostic
        events=[];handler=RedactedDiagnostic(lambda event,**fields:events.append((event,fields)))
        handler.handle(logging.LogRecord('waitress.queue',logging.WARNING,'private/path',1,'private-cookie=%s',('not-for-logs',),None))
        self.assertEqual(events,[('http_diagnostic',{'level':'WARNING','category':'queue'})])

if __name__=='__main__':unittest.main(verbosity=2)
