import sys,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import banner_selection as b

class CompositionTests(unittest.TestCase):
    def test_type_and_crop_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'assets').mkdir()
            for name,size in [('portrait',(1200,1500)),('wide',(1600,800)),('small',(400,300))]:Image.new('RGB',size).save(root/'assets'/f'{name}.png')
            with patch.object(b.presentation,'ROOT',root):
                def check(name,photo='portrait',attrs='{}'):
                    return b.composition_eligible(None,dict(name=name,category='Aksessuarlar',attributes_json=attrs,image='/assets/'+photo+'.png'))
                self.assertFalse(check('Yumshoq paypoq','wide'))
                self.assertFalse(check('New item','wide','{"product_type":"socks"}'))
                self.assertFalse(check('Yumshoq qishki sharf'))
                for name in ['Paxtali beysbolka','Klassik charm kamar','Minimalistik bel sumkasi']:self.assertTrue(check(name))
                self.assertFalse(check('Yengil shamolposh'))
                self.assertTrue(check('Yengil shamolposh','wide'))
                self.assertFalse(check('Klassik charm kamar','small'))
    def test_filter_all_candidates_before_latest_five_and_do_not_fill(self):
        rows=[dict(id=i,created_at=i,updated_at=1000-i) for i in range(1,13)]
        with patch.object(b.presentation,'visible',side_effect=lambda db,rows:rows),patch.object(b,'eligible',return_value=True),patch.object(b.presentation,'banner_media',return_value={}):
            with patch.object(b,'composition_eligible',side_effect=lambda db,p:p['id']<=7):
                self.assertEqual([p['id'] for p in b.latest(None,rows)],[7,6,5,4,3])
                rows[0]['updated_at']=999999
                self.assertEqual([p['id'] for p in b.latest(None,rows)],[7,6,5,4,3])
            with patch.object(b,'composition_eligible',side_effect=lambda db,p:p['id']<=3):
                self.assertEqual([p['id'] for p in b.latest(None,rows)],[3,2,1])

if __name__=='__main__':unittest.main()
