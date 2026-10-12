"""Restore a copied audit DB's existing presentation evidence, never DB approvals.

Usage: python tools/restore_presentation.py SOURCE_AUDIT_DIR TARGET_AUDIT_DIR
Both databases must already exist. No inference from names; no database writes.
"""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import time

ROOT=Path(__file__).resolve().parents[1]

def restore(source, target, publish=True):
    source=Path(source).resolve();target=Path(target).resolve()
    assert source!=target
    assert all(p.is_relative_to(ROOT/'.audit') for p in (source,target))
    config=json.loads((source/'presentation.json').read_text(encoding='utf-8'))
    assert Path(config['database']).resolve()==source/'haomarket.db'
    with closing(sqlite3.connect((source/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as src, closing(sqlite3.connect((target/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as dst:
        ids=set(config.get('media',{}))|set(config.get('test_products',{}))|{str(i) for i in config.get('demo_preview_ids',[])}
        for pid in ids:
            query='SELECT id,name,image,created_at FROM catalog_products WHERE id=?'
            assert src.execute(query,(pid,)).fetchone()==dst.execute(query,(pid,)).fetchone(), 'Product identity differs: '+pid
        for cid in config.get('test_categories',{}):
            query='SELECT id,name,parent_id FROM categories WHERE id=?'
            assert src.execute(query,(cid,)).fetchone()==dst.execute(query,(cid,)).fetchone(), 'Category identity differs'
        for pid,entry in config.get('media',{}).items():
            row=dst.execute('SELECT image FROM catalog_products WHERE id=?',(pid,)).fetchone()
            assert row and row[0]==entry['original_path']
            assert entry['path'].startswith('/assets/')
            photo=(ROOT/entry['path'].lstrip('/')).resolve()
            assert photo.is_relative_to(ROOT/'assets') and photo.is_file()
            if entry.get('sha256'):assert hashlib.sha256(photo.read_bytes()).hexdigest()==entry['sha256']
    file=target/'presentation.json'
    old=json.loads(file.read_text(encoding='utf-8')) if file.exists() else {}
    assert not old or Path(old['database']).resolve()==target/'haomarket.db'
    # Preserve target-only evidence and reject conflicting records rather than overwrite.
    for key,value in old.items():
        if key=='database':continue
        if isinstance(value,dict):
            for item,entry in value.items():
                assert item not in config.get(key,{}) or config[key][item]==entry, 'Conflicting evidence'
                config.setdefault(key,{})[item]=entry
        elif key in config:assert config[key]==value, 'Conflicting settings'
        else:config[key]=value
    config['database']=str(target/'haomarket.db')
    if not publish:return config
    if file.exists():shutil.copy2(file,target/('presentation.before-'+str(time.time_ns())+'.json'))
    temporary=target/'presentation.restoring.json'
    temporary.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
    temporary.replace(file)
    return {'media_restored':len(config.get('media',{})),'database_modified':False}

if __name__=='__main__':print(json.dumps(restore(*sys.argv[1:])))
