"""Cross-process atomic counters and stale-session safety on disposable state."""
import concurrent.futures
from pathlib import Path
import multiprocessing
import sys
import tempfile
import time
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from runtime_state import State


def attempt(path):
    s=State(path)
    try:return s.attempt('same-origin-login',10)
    finally:s.finish(True)


class StoreTests(unittest.TestCase):
    def test_parallel_process_counter(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/'state.sqlite')
            with concurrent.futures.ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('spawn')) as pool:
                result=list(pool.map(attempt,[path]*18))
            self.assertEqual(result.count(0),10)
            self.assertEqual(sum(v>0 for v in result),8)

    def test_stable_key_revoke_expiry_cleanup_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/'state.sqlite');s=State(path)
            key=s.key();data={'user_id':2,'expires':time.time()+500,'cart':{}}
            s.create('opaque-test',data);s.finish(True)
            other=State(path);self.assertEqual(key,other.key());other.finish(True)
            s.revoke(2);other.save('opaque-test',data);other.finish(True)
            self.assertIsNone(s.get('opaque-test'));s.finish(True)
            s.create('expired',{**data,'expires':time.time()-1});s.finish(True)
            self.assertIsNone(s.get('expired'))
            s.begin().execute('INSERT INTO attempts VALUES(?,?)',('old',time.time()-61));s.finish(True)
            self.assertEqual(s.begin().execute('SELECT COUNT(*) FROM attempts').fetchone()[0],0)
            s.create('rollback',data);s.finish(False)
            self.assertIsNone(s.get('rollback'));s.finish(True)


if __name__=='__main__':unittest.main()
