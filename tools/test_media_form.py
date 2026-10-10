"""Media validation on disposable copies, with existing accounts only."""
import io
import unittest
from PIL import Image
from existing_fixture import ExistingFixture
from test_commerce import CommerceTests
from test_p0 import database


class MediaForms(ExistingFixture, CommerceTests):
    def test_invalid_replacement_preserves_form_without_mutation(self):
        self.login('operator')
        out = io.BytesIO()
        Image.new('RGBA', (32, 32), (0, 90, 0, 160)).save(out, 'PNG')
        self.assertEqual(self.image_upload(out.getvalue())[0], 303)
        with database(self.app.DB) as db:
            before = db.execute('SELECT * FROM product_images WHERE product_id=?', (self.pid,)).fetchall()
            iid = db.execute('SELECT id FROM product_images WHERE product_id=?', (self.pid,)).fetchone()[0]
        boundary = 'MediaFormBoundary'
        fields = {'_token': self.csrf, 'position': '7', 'evidence': '<unsaved source>', 'primary': '1'}
        body = ''.join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in fields.items()).encode()
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="image_file"; filename="broken.png"\r\nContent-Type: image/png\r\n\r\nnot an image\r\n--{boundary}--\r\n'.encode()
        status, page, *_ = self.request(f'/admin/products/{self.pid}/images/{iid}', raw=body, method='POST', content_type='multipart/form-data; boundary='+boundary)
        self.assertEqual(status, 422)
        self.assertIn('data-media-error', page)
        self.assertIn('&lt;unsaved source&gt;', page)
        self.assertIn('value="7"', page)
        self.assertIn(f'action="/admin/products/{self.pid}/images/{iid}"', page)
        with database(self.app.DB) as db:
            self.assertEqual(before, db.execute('SELECT * FROM product_images WHERE product_id=?', (self.pid,)).fetchall())
        self.login('warehouse')
        self.assertEqual(self.post(f'/admin/products/{self.pid}/images/{iid}', position='1')[0], 403)


if __name__ == '__main__':
    suite = unittest.TestSuite(MediaForms(name) for name in (
        'test_invalid_replacement_preserves_form_without_mutation',
        'test_commerce_03_safe_gallery_and_confirmation',
    ))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
