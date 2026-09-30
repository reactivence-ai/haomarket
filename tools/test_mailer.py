"""Local mocked SMTP and HTTP link checks; no provider contact or new users."""
import os
from pathlib import Path
import smtplib
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import mailer
from existing_fixture import ExistingFixture
from test_p0 import P0Tests, database


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'HAO_MAIL_MODE':'smtp','HAO_SMTP_HOST':'smtp.example.test','HAO_SMTP_FROM':'sender@example.test','HAO_SMTP_USER':'test','HAO_SMTP_PASSWORD':'synthetic','HAO_SMTP_SECURITY':'starttls'},clear=True)
        self.env.start();self.addCleanup(self.env.stop)

    def test_starttls_before_login_and_send(self):
        with patch.object(mailer.smtplib,'SMTP') as transport:
            client=transport.return_value.__enter__.return_value;client.send_message.return_value={}
            self.assertTrue(mailer.send('recipient@example.test','Test','Synthetic body'))
            self.assertEqual([x[0] for x in client.method_calls],['ehlo','starttls','ehlo','login','send_message'])
            self.assertTrue(client.starttls.call_args.kwargs['context'].check_hostname)

    def test_implicit_tls_and_refused_recipient(self):
        os.environ['HAO_SMTP_SECURITY']='ssl'
        with patch.object(mailer.smtplib,'SMTP_SSL') as transport:
            client=transport.return_value.__enter__.return_value;client.send_message.return_value={}
            self.assertTrue(mailer.send('recipient@example.test','Test','Body'))
            self.assertEqual(transport.call_args.args,('smtp.example.test',465))
            self.assertTrue(transport.call_args.kwargs['context'].check_hostname)
            client.starttls.assert_not_called()
            client.send_message.return_value={'recipient@example.test':(550,b'Refused')}
            self.assertFalse(mailer.send('recipient@example.test','Test','Body'))

    def test_disabled_invalid_and_header_injection_do_not_connect(self):
        for changes in ({'HAO_MAIL_MODE':'disabled'},{'HAO_SMTP_SECURITY':'plain'},{'HAO_SMTP_PORT':'invalid'},{'HAO_SMTP_PASSWORD':''},{'HAO_SMTP_FROM':'sender@example.test\r\nBcc: attacker@example.test'}):
            with self.subTest(changes=list(changes)),patch.dict(os.environ,changes),patch.object(mailer.smtplib,'SMTP') as transport:
                self.assertFalse(mailer.send('recipient@example.test','Test','Body'));transport.assert_not_called()

    def test_provider_failure_is_not_exposed(self):
        with patch.object(mailer.smtplib,'SMTP',side_effect=smtplib.SMTPAuthenticationError(535,b'Private provider diagnostic')):
            self.assertFalse(mailer.send('recipient@example.test','Test','Body'))

    def test_public_link_origin(self):
        for origin in ('https://shop.example.test','http://127.0.0.1:60236'):
            with patch.dict(os.environ,{'HAO_BASE_URL':origin+'/'}):self.assertEqual(mailer.base_url(),origin)
        for origin in ('http://shop.example.test','https://user:pass@shop.example.test','https://shop.example.test/reset','https://shop.example.test?x=1'):
            with patch.dict(os.environ,{'HAO_BASE_URL':origin}),self.assertRaises(ValueError):mailer.base_url()


class LinkTests(ExistingFixture,P0Tests):
    def test_existing_user_reset_link_uses_configured_origin(self):
        with patch.dict(os.environ,{'HAO_BASE_URL':'https://shop.example.test'}),patch.object(self.app,'send_email',return_value=True) as send:
            status=self.request('/parolni-tiklash',{'_token':self.csrf,'email':self.accounts['customer'][1]})[0]
            self.assertEqual(status,200)
            self.assertIn('https://shop.example.test/parolni-yangilash?token=',send.call_args.args[2])
        with database(self.app.DB) as db:self.assertEqual(db.execute('SELECT * FROM users ORDER BY id').fetchall(),self.user_snapshot)


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(TransportTests)
    suite.addTest(LinkTests('test_existing_user_reset_link_uses_configured_origin'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
