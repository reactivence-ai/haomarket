from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import restore_presentation as module

class RestoreTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.src=self.root/'.audit/source';self.dst=self.root/'.audit/target'
        self.src.mkdir(parents=True);self.dst.mkdir(parents=True)
        (self.root/'assets').mkdir();(self.root/'assets/photo.webp').write_bytes(b'original')
        for folder in (self.src,self.dst):
            with closing(sqlite3.connect(folder/'haomarket.db')) as db, db:
                db.execute('CREATE TABLE catalog_products(id INTEGER PRIMARY KEY,name,image,created_at)')
                db.execute("INSERT INTO catalog_products VALUES(1,'Product','old-path','2026-01-01')")
        self.config={'database':str(self.src/'haomarket.db'),'media':{'1':{'original_path':'old-path','path':'/assets/photo.webp','sha256':hashlib.sha256(b'original').hexdigest()}},'test_products':{'1':'exact fixture provenance'}}
        (self.src/'presentation.json').write_text(json.dumps(self.config))
        (self.dst/'presentation.json').write_text(json.dumps({'database':str(self.dst/'haomarket.db')}))
        self.patch=patch.object(module,'ROOT',self.root);self.patch.start();self.addCleanup(self.patch.stop)
    def test_restore_idempotent_no_db_changes(self):
        before=(self.dst/'haomarket.db').read_bytes()
        module.restore(self.src,self.dst);first=(self.dst/'presentation.json').read_bytes()
        module.restore(self.src,self.dst)
        self.assertEqual(first,(self.dst/'presentation.json').read_bytes())
        self.assertEqual(before,(self.dst/'haomarket.db').read_bytes())
        self.assertEqual(json.loads(first)['media'],self.config['media'])
    def test_mismatched_product_rejected(self):
        with closing(sqlite3.connect(self.dst/'haomarket.db')) as db, db:db.execute("UPDATE catalog_products SET image='another-photo'")
        with self.assertRaises(AssertionError):module.restore(self.src,self.dst)
    def test_changed_file_rejected(self):
        (self.root/'assets/photo.webp').write_bytes(b'changed')
        with self.assertRaises(AssertionError):module.restore(self.src,self.dst)

if __name__=='__main__':unittest.main(verbosity=2)
