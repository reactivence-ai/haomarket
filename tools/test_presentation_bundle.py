from contextlib import closing
from pathlib import Path
import hashlib,json,sqlite3,tempfile,unittest,sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import presentation_bundle as bundle
from tools import restore_presentation
import responsive_images
from PIL import Image

class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve();self.src=self.root/'.audit/source';self.dst=self.root/'.audit/deployment/.audit/target';self.target_root=self.dst.parents[1]
        for folder in (self.src,self.dst):
            folder.mkdir(parents=True)
            with closing(sqlite3.connect(folder/'haomarket.db')) as db,db:
                db.execute('CREATE TABLE catalog_products(id INTEGER PRIMARY KEY,name,image,created_at)')
                db.execute("INSERT INTO catalog_products VALUES(1,'Product','archived-path','2026-01-01')")
        self.photo=self.root/'assets/products/a.webp';self.photo.parent.mkdir(parents=True);Image.new('RGB',(1000,700),'blue').save(self.photo)
        responsive_images.prepare('/assets/products/a.webp',self.root)
        self.config={'database':str(self.src/'haomarket.db'),'media':{'1':{'original_path':'archived-path','path':'/assets/products/a.webp','sha256':hashlib.sha256(self.photo.read_bytes()).hexdigest(),'evidence':'archive; rights unapproved'}}}
        (self.src/'presentation.json').write_text(json.dumps(self.config))
        self.p=patch.object(restore_presentation,'ROOT',self.root);self.p.start();self.addCleanup(self.p.stop)
    def test_copy_files_and_evidence_idempotent_db_unchanged(self):
        before=(self.dst/'haomarket.db').read_bytes()
        first=bundle.copy_bundle(self.src,self.dst,self.root,self.target_root)
        second=bundle.copy_bundle(self.src,self.dst,self.root,self.target_root)
        self.assertEqual(first,second);self.assertGreater(first['media_files'],2)
        self.assertEqual(before,(self.dst/'haomarket.db').read_bytes())
        self.assertEqual(json.loads((self.dst/'presentation.json').read_text())['media'],self.config['media'])
    def test_missing_sidecar_wrong_database_and_hash_rejected(self):
        with self.assertRaisesRegex(ValueError,'requires presentation'):bundle.validate(self.dst/'haomarket.db',self.target_root)
        config={**self.config,'database':'wrong'};(self.src/'presentation.json').write_text(json.dumps(config))
        with self.assertRaisesRegex(ValueError,'binding'):bundle.validate(self.src/'haomarket.db',self.root)
        (self.src/'presentation.json').write_text(json.dumps(self.config));self.photo.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'hash'):bundle.validate(self.src/'haomarket.db',self.root)
    def test_missing_responsive_rejected_before_target_sidecar_write(self):
        next((self.root/'assets/products/responsive').rglob('640.webp')).unlink()
        with self.assertRaisesRegex(ValueError,'Missing media'):bundle.copy_bundle(self.src,self.dst,self.root,self.target_root)
        self.assertFalse((self.dst/'presentation.json').exists())
    def test_conflicting_target_file_rejected(self):
        file=self.target_root/'assets/products/a.webp';file.parent.mkdir(parents=True);file.write_bytes(b'other')
        with self.assertRaisesRegex(ValueError,'Conflicting target media'):bundle.copy_bundle(self.src,self.dst,self.root,self.target_root)
if __name__=='__main__':unittest.main(verbosity=2)
