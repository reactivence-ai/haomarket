"""Presentation sidecar isolation; no application database or accounts are modified."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import presentation


class PresentationTests(unittest.TestCase):
    def test_exact_database_binding_and_original_exclusion(self):
        with tempfile.TemporaryDirectory(dir=presentation.ROOT/'.audit') as directory:
            root=Path(directory)
            (root/'.audit').mkdir()
            target=root/'.audit/review.db'
            data={'database':str(target.resolve()),'test_products':{'9':'audit evidence'}}
            (target.parent/'presentation.json').write_text(json.dumps(data))
            with patch.object(presentation,'ROOT',root):
                for name,expected in [(target,data),(target.parent/'copy.db',{}),(root/'haomarket.db',{})]:
                    db=sqlite3.connect(name)
                    try:self.assertEqual(presentation.settings(db),expected)
                    finally:db.close()

    def test_media_stale_path_and_collection_partition(self):
        products=[{'id':1,'image':'original'},{'id':9,'image':'test'}]
        config={'test_products':{'9':'audit evidence'},'media':{'1':{'original_path':'original','path':'/assets/same.webp'}}}
        with patch.object(presentation,'settings',return_value=config):
            self.assertEqual(presentation.visible(None,products),products[:1])
            self.assertEqual(presentation.visible(None,products,True),products[1:])
            self.assertEqual(presentation.media(None,products[0]),'/assets/same.webp')
            self.assertIsNone(presentation.media(None,{'id':1,'image':'changed'}))
        with patch.object(presentation,'settings',return_value={}):
            self.assertEqual(presentation.visible(None,products),products)
            self.assertIsNone(presentation.media(None,products[0]))


if __name__=='__main__':unittest.main(verbosity=2)
