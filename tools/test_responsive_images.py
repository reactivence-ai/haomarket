import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from PIL import Image
import responsive_images as ri
import commerce

class ResponsiveTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        (self.root/'assets/products/uploads').mkdir(parents=True)
    def tearDown(self):self.temp.cleanup()
    def source(self,size,mode='RGB',exif=None):
        image=Image.new(mode,size,(20,110,30,90) if mode=='RGBA' else (20,110,30))
        output=io.BytesIO();image.save(output,'JPEG' if exif else 'PNG',**({'exif':exif} if exif else {}));return output.getvalue()
    def prepare(self,raw):
        self.path=self.root/'assets/products/uploads/sample.png';self.path.write_bytes(raw)
        result=ri.prepare('/assets/products/uploads/sample.png',self.root)
        self.assertEqual(self.path.read_bytes(),raw)
        return result
    def test_shapes_widths_alpha_no_upscale(self):
        for size,mode in [((1800,2400),'RGBA'),((1800,1800),'RGB'),((2400,1600),'RGB'),((125,180),'RGBA')]:
            with self.subTest(size=size):
                data=self.prepare(self.source(size,mode))
                self.assertEqual([v['width'] for v in data['variants']],sorted({min(w,size[0]) for w in ri.WIDTHS}))
                for v in data['variants']:
                    with Image.open(self.root/v['path'].lstrip('/')) as im:
                        self.assertLessEqual(im.width,size[0]);self.assertAlmostEqual(im.height/im.width,size[1]/size[0],delta=.01)
                        if mode=='RGBA':self.assertEqual(im.getpixel((0,0))[3],90)
    def test_orientation(self):
        exif=Image.Exif();exif[274]=6
        raw=self.source((1200,600),exif=exif)
        data=self.prepare(raw)
        self.assertEqual((data['width'],data['height']),(600,1200))
        with Image.open(io.BytesIO(commerce.normalize_image(raw))) as normalized:self.assertEqual(normalized.size,(600,1200))
    def test_original_upload_preserved_and_new_url_after_replacement(self):
        raw=self.source((1800,2200),'RGBA');normalized=commerce.normalize_image(raw)
        target=self.root/'assets/products/uploads/a.webp'
        ri.store_upload(self.root,target,raw,normalized)
        self.assertEqual((self.root/'.media-originals'/(hashlib.sha256(raw).hexdigest()+'.png')).read_bytes(),raw)
        first=ri.prepare('/assets/products/uploads/a.webp',self.root)
        self.assertEqual((first['width'],first['height']),(1800,2200))
        with Image.open(io.BytesIO(normalized)) as im:self.assertEqual(im.mode,'RGBA')
        changed=self.source((1000,1400),'RGBA');ri.store_upload(self.root,target,changed,commerce.normalize_image(changed))
        second=ri.prepare('/assets/products/uploads/a.webp',self.root)
        self.assertNotEqual(first['variants'][0]['path'],second['variants'][0]['path'])
        self.assertTrue((self.root/first['variants'][0]['path'].lstrip('/')).exists())
    def test_external_and_traversal_not_read(self):
        self.assertIsNone(ri.prepare('https://example.invalid/a.png',self.root))
        self.assertIsNone(ri.prepare('/assets/products/../../secret.png',self.root))
    def test_corrupt_legacy_image_does_not_break_markup(self):
        (self.root/'assets/products/broken.png').write_bytes(b'not an image')
        self.assertEqual(ri.attributes('/assets/products/broken.png','320px',self.root),'')

if __name__=='__main__':unittest.main()
