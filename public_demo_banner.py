"""Explicit temporary HTTPS demo-banner consent; never photo or trade approval."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import time

ROOT=Path(__file__).resolve().parent
ORIGIN='https://haomarket.uz'
IDS={'17','18','19'}
FILE='banner-demo-permission.json'


def load(database,root=ROOT):
    database=Path(database).resolve();root=Path(root).resolve()
    if not database.is_relative_to(root/'.audit'):return None
    file=database.parent/FILE
    if not file.is_file():return None
    policy=json.loads(file.read_text(encoding='utf-8'))
    if policy.get('enabled') is not True:return None
    if (policy.get('schema')!=1 or policy.get('mode')!='temporary_demo_only'
            or policy.get('not_photo_or_license_approval') is not True
            or policy.get('database')!=str(database) or policy.get('origin')!=ORIGIN
            or not policy.get('authorization') or not policy.get('authorized_by')):
        raise ValueError('Invalid demo-banner consent scope')
    start=policy.get('authorized_at');end=policy.get('expires_at');now=time.time()
    if type(start) is not int or start>now:
        raise ValueError('Invalid demo-banner authorization date')
    # No invented trial deadline. An explicit source/user deadline still applies.
    if end is not None:
        if type(end) is not int or end<=start:
            raise ValueError('Invalid demo-banner expiry')
        if end<=now:return None
    products=policy.get('products')
    if not isinstance(products,dict) or not products or not set(products)<=IDS:
        raise ValueError('Invalid demo-banner product allowlist')
    sidecar=json.loads((database.parent/'presentation.json').read_text(encoding='utf-8'))
    if sidecar.get('database')!=str(database):raise ValueError('Demo presentation DB mismatch')
    with closing(sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)) as db:
        for pid,entry in products.items():
            row=db.execute('SELECT name,image,created_at FROM catalog_products WHERE id=?',(pid,)).fetchone()
            if not isinstance(entry,dict) or row!=(entry.get('name'),entry.get('original_path'),entry.get('created_at')):
                raise ValueError('Demo product identity mismatch: '+pid)
            media=sidecar.get('media',{}).get(pid,{})
            for key in ('original_path','path','sha256'):
                if not entry.get(key) or media.get(key)!=entry[key]:raise ValueError('Demo media binding mismatch: '+pid)
            path=entry['path']
            if not path.startswith('/assets/products/demo/'):raise ValueError('Invalid archive demo path')
            file=(root/path.lstrip('/')).resolve()
            if not file.is_relative_to(root/'assets/products/demo') or not file.is_file():raise ValueError('Missing demo media')
            if hashlib.sha256(file.read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('Demo media hash mismatch')
    return policy


def allowed(db,product):
    # An external opt-in affects only this banner branch, never gallery/readiness.
    if (os.environ.get('HAO_BASE_URL','').rstrip('/')!=ORIGIN
            or os.environ.get('HAO_COOKIE_SECURE')!='1'
            or any(os.environ.get(k)!='0' for k in ('HAO_CLICK_ENABLED','HAO_CLICK_HOSTED_ENABLED','HAO_SEED_DEMO'))
            or not product.get('presentation_image')):return False
    try:
        filename=db.execute('PRAGMA database_list').fetchone()[2]
        if not filename:return False
        policy=load(filename,ROOT)
        entry=policy.get('products',{}).get(str(product['id'])) if policy else None
        return bool(entry and entry['path']==product['image'])
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error):return False


def validate(database,root=ROOT):
    policy=load(database,root)
    return {'banner_demo':'temporary_enabled' if policy else 'disabled',
            'banner_demo_ids':sorted(int(pid) for pid in policy['products']) if policy else []}
