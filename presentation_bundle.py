"""Copy and validate DB-bound presentation dependencies without approving photos."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3


def asset(root, url):
    if not isinstance(url,str) or not url.startswith('/assets/') or '?' in url or '#' in url:
        raise ValueError('Invalid local media path: '+str(url))
    path=(root/url.lstrip('/')).resolve()
    if not path.is_relative_to(root/'assets') or not path.is_file():
        raise ValueError('Missing media: '+url)
    return path


def dependencies(database, root, config):
    root=Path(root).resolve();database=Path(database).resolve();files=set()
    if config.get('database')!=str(database):raise ValueError('Presentation database binding mismatch')
    with closing(sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)) as db:
        for pid, entry in config.get('media',{}).items():
            row=db.execute('SELECT image FROM catalog_products WHERE id=?',(pid,)).fetchone()
            if not row or row[0]!=entry['original_path']:raise ValueError('Media product binding mismatch: '+pid)
            photo=asset(root,entry['path']);files.add(photo)
            if entry.get('sha256') and hashlib.sha256(photo.read_bytes()).hexdigest()!=entry['sha256']:
                raise ValueError('Media hash mismatch: '+pid)
        for pid in set(config.get('test_products',{}))|{str(i) for i in config.get('demo_preview_ids',[])}:
            if not db.execute('SELECT 1 FROM catalog_products WHERE id=?',(pid,)).fetchone():raise ValueError('Missing presentation product: '+pid)
        for cid in config.get('test_categories',{}):
            if not db.execute('SELECT 1 FROM categories WHERE id=?',(cid,)).fetchone():raise ValueError('Missing presentation category: '+cid)
        tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if 'product_images' in tables:
            for (url,) in db.execute('SELECT path FROM product_images'):
                if url.startswith('/assets/products/uploads/'):files.add(asset(root,url))
        for (url,) in db.execute('SELECT image FROM catalog_products'):
            if url.startswith('/assets/products/uploads/'):files.add(asset(root,url))
    for entry in config.get('banner_images',{}).values():
        for key in ('source','desktop','mobile'):
            if entry.get(key):files.add(asset(root,entry[key]))
    # Match responsive_images.prepare's content address, including private originals.
    for photo in list(files):
        if not photo.is_relative_to(root/'assets/products') or photo.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):continue
        data=photo.read_bytes();reference=root/'.media-originals'/('ref-'+photo.stem+'.json')
        if reference.exists():
            ref=json.loads(reference.read_text());original=(root/'.media-originals'/ref['file']).resolve()
            if ref['normalized_sha256']==hashlib.sha256(data).hexdigest():
                if original.parent!=root/'.media-originals' or not original.is_file():raise ValueError('Missing private original: '+photo.name)
                files.update((reference,original));data=original.read_bytes()
        digest=hashlib.sha256(b'hao-responsive-v1'+data).hexdigest()
        manifest=root/'assets/products/responsive'/digest/'manifest.json'
        if not manifest.is_file():raise ValueError('Missing responsive manifest: '+photo.name)
        files.add(manifest);variants=json.loads(manifest.read_text())['variants']
        if not variants:raise ValueError('Empty responsive manifest: '+photo.name)
        for variant in variants:
            path=asset(root,variant['path'])
            if path.parent!=manifest.parent:raise ValueError('Responsive binding mismatch: '+photo.name)
            files.add(path)
    return files


def validate(database, root):
    database=Path(database).resolve();root=Path(root).resolve()
    if not database.is_relative_to(root/'.audit'):return {'presentation':'not-a-preview'}
    sidecar=database.parent/'presentation.json'
    if not sidecar.is_file():raise ValueError('Isolated copy requires presentation.json; copy from its exact source')
    files=dependencies(database,root,json.loads(sidecar.read_text(encoding='utf-8')))
    import public_demo_banner
    return {'presentation':'valid','media_files':len(files),**public_demo_banner.validate(database,root)}


def copy_bundle(source, target, source_root, target_root=None):
    source=Path(source).resolve();target=Path(target).resolve()
    source_root=Path(source_root).resolve();target_root=Path(target_root or source_root).resolve()
    from tools.restore_presentation import restore
    source_config=json.loads((source/'presentation.json').read_text(encoding='utf-8'))
    dependencies(source/'haomarket.db',source_root,source_config)
    config=restore(source,target,publish=False)  # Validate before publishing.
    files=dependencies(target/'haomarket.db',source_root,config)
    for file in files:
        dest=target_root/file.relative_to(source_root)
        if dest!=file and dest.exists() and dest.read_bytes()!=file.read_bytes():
            raise ValueError('Conflicting target media: '+str(file.relative_to(source_root)))
    for file in files:
        dest=target_root/file.relative_to(source_root)
        if dest==file or dest.exists():continue
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,dest)
    # Publish provenance only after all linked files are present.
    dependencies(target/'haomarket.db',target_root,config)
    restore(source,target)
    return validate(target/'haomarket.db',target_root)
