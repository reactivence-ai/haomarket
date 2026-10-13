from contextlib import closing
from pathlib import Path
import hashlib,json,os,sqlite3,sys,tempfile,time,unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import public_demo_banner as demo
import banner_selection

class DemoConsentTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve();self.folder=self.root/'.audit/review';self.folder.mkdir(parents=True)
        self.dbpath=self.folder/'haomarket.db';self.db=sqlite3.connect(self.dbpath);self.addCleanup(self.db.close)
        self.db.execute('CREATE TABLE catalog_products(id INTEGER PRIMARY KEY,name,image,created_at)');self.db.execute("INSERT INTO catalog_products VALUES(17,'Bag','archived-bag',100)")
        self.db.execute('CREATE TABLE product_images(product_id,path,confirmed,evidence,confirmed_by,position,id)');self.db.commit()
        path='/assets/products/demo/bag.webp';photo=self.root/path.lstrip('/');photo.parent.mkdir(parents=True);photo.write_bytes(b'unchanged demo bytes');self.photo=photo
        self.entry={'name':'Bag','created_at':100,'original_path':'archived-bag','path':path,'sha256':hashlib.sha256(photo.read_bytes()).hexdigest()}
        self.config={'database':str(self.dbpath),'media':{'17':{**self.entry,'evidence':'archive, rights unapproved'}}};(self.folder/'presentation.json').write_text(json.dumps(self.config))
        now=int(time.time());self.policy={'schema':1,'enabled':True,'mode':'temporary_demo_only','not_photo_or_license_approval':True,'database':str(self.dbpath),'origin':demo.ORIGIN,'authorization':'Explicit user demo permission','authorized_by':'User','authorized_at':now-1,'expires_at':now+3600,'products':{'17':self.entry.copy()}};self.write()
        self.product={'id':17,'name':'Bag','created_at':100,'active':1,'presentation_image':True,'image':path}
        self.addCleanup(patch.stopall);patch.object(demo,'ROOT',self.root).start()
        patch.dict(os.environ,HAO_BASE_URL=demo.ORIGIN,HAO_COOKIE_SECURE='1',HAO_CLICK_ENABLED='0',HAO_CLICK_HOSTED_ENABLED='0',HAO_SEED_DEMO='0').start()
    def write(self):
        (self.folder/demo.FILE).write_text(json.dumps(self.policy))
    def test_explicit_demo_allowed_without_database_photo_approval(self):
        before=self.dbpath.read_bytes();sidecar=(self.folder/'presentation.json').read_bytes()
        self.assertTrue(demo.allowed(self.db,self.product))
        with patch.object(banner_selection.presentation,'test_ids',return_value=set()),patch.object(banner_selection.presentation,'local_preview',return_value=False):
            self.assertTrue(banner_selection.eligible(self.db,self.product))
            self.assertFalse(banner_selection.eligible(self.db,{**self.product,'active':0}))
        self.assertEqual(self.dbpath.read_bytes(),before);self.assertEqual((self.folder/'presentation.json').read_bytes(),sidecar)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM product_images').fetchone()[0],0)
    def test_user_permission_without_artificial_deadline(self):
        self.policy.pop('expires_at');self.write()
        with patch.object(demo.time,'time',return_value=time.time()+365*86400):
            self.assertTrue(demo.allowed(self.db,self.product))
        self.policy['enabled']=False;self.write()
        self.assertFalse(demo.allowed(self.db,self.product))
    def test_context_guards_remain(self):
        for key,value in [('HAO_BASE_URL','https://other.example'),('HAO_BASE_URL','http://haomarket.uz'),('HAO_COOKIE_SECURE','0'),('HAO_CLICK_ENABLED','1'),('HAO_CLICK_HOSTED_ENABLED','1'),('HAO_SEED_DEMO','1')]:
            with self.subTest(key=key,value=value),patch.dict(os.environ,{key:value}):self.assertFalse(demo.allowed(self.db,self.product))
        self.assertFalse(demo.allowed(self.db,{**self.product,'presentation_image':False}))
        self.assertFalse(demo.allowed(self.db,{**self.product,'id':18}))
    def test_missing_expired_and_revoked_permission_rejected(self):
        (self.folder/demo.FILE).unlink();self.assertFalse(demo.allowed(self.db,self.product))
        self.policy['enabled']=False;self.write();self.assertFalse(demo.allowed(self.db,self.product))
        self.policy['enabled']=True;self.policy.update(authorized_at=int(time.time())-100,expires_at=int(time.time())-1);self.write();self.assertFalse(demo.allowed(self.db,self.product))
    def test_scope_and_identity_changes_rejected(self):
        original=json.dumps(self.policy)
        changes=[('database','other'),('origin','https://other.example'),('not_photo_or_license_approval',False),('expires_at','invalid')]
        for key,value in changes:
            self.policy=json.loads(original);self.policy[key]=value;self.write();self.assertFalse(demo.allowed(self.db,self.product))
        self.policy=json.loads(original);self.policy['products']['20']=self.entry.copy();self.write();self.assertFalse(demo.allowed(self.db,self.product))
        self.policy=json.loads(original);self.policy['products']['17']['name']='Other';self.write();self.assertFalse(demo.allowed(self.db,self.product))
    def test_changed_media_or_presentation_and_test_product_rejected(self):
        self.photo.write_bytes(b'changed');self.assertFalse(demo.allowed(self.db,self.product));self.photo.write_bytes(b'unchanged demo bytes')
        self.config['media']['17']['path']='/assets/products/demo/other.webp';(self.folder/'presentation.json').write_text(json.dumps(self.config));self.assertFalse(demo.allowed(self.db,self.product))
        with patch.object(banner_selection.presentation,'test_ids',return_value={'17'}):self.assertFalse(banner_selection.eligible(self.db,self.product))
if __name__=='__main__':unittest.main(verbosity=2)
