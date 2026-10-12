"""Prepare an isolated SQLite review copy and its exact presentation/media bundle."""
from contextlib import closing
from pathlib import Path
import argparse
import sqlite3
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from presentation_bundle import copy_bundle, validate


def prepare(source,target,target_root=ROOT):
    source=Path(source).resolve();target=Path(target).resolve()
    if source==target or not all(p.is_relative_to(ROOT/'.audit') for p in (source,target)):
        raise ValueError('Distinct isolated .audit directories required')
    validate(source/'haomarket.db',ROOT)
    target.mkdir(parents=True,exist_ok=True)
    if not (target/'haomarket.db').exists():
        with closing(sqlite3.connect((source/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as src, closing(sqlite3.connect(target/'haomarket.db')) as dst:
            src.backup(dst)
    # Existing target databases are never overwritten; exact identities must match.
    return copy_bundle(source,target,ROOT,target_root)

if __name__=='__main__':
    import json
    parser=argparse.ArgumentParser();parser.add_argument('source');parser.add_argument('target');parser.add_argument('--target-root',type=Path,default=ROOT)
    args=parser.parse_args();print(json.dumps(prepare(args.source,args.target,args.target_root)))
