"""Deterministic synthetic product changes, restricted to an isolated QA database."""
import json,sqlite3,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];folder=Path(sys.argv[1]).resolve();action=sys.argv[2]
assert folder.is_relative_to(root/'.audit') and folder.name=='action-browser-20261006-125947'
statefile=folder/'banner-auto-fixture.json'
with sqlite3.connect(folder/'haomarket.db') as db:
    db.row_factory=sqlite3.Row
    def add(n):
        p=dict(db.execute('SELECT * FROM catalog_products WHERE id=235').fetchone());p.pop('id');p.update(name='Local banner sample '+str(n),slug='local-banner-sample-'+str(n),source='Local banner QA copy',created_at=1800000000+n,updated_at=1800000000+n,active=1)
        pid=db.execute('INSERT INTO catalog_products('+','.join(p)+') VALUES('+','.join('?' for _ in p)+')',list(p.values())).lastrowid
        v=dict(db.execute('SELECT * FROM product_variants WHERE product_id=235 LIMIT 1').fetchone());v.pop('id');v.update(product_id=pid,sku='BANNER-QA-'+str(pid),stock=4,reserved=0)
        db.execute('INSERT INTO product_variants('+','.join(v)+') VALUES('+','.join('?' for _ in v)+')',list(v.values()))
        images=db.execute('SELECT * FROM product_images WHERE product_id=235 ORDER BY id').fetchall();im=dict(images[n%len(images)]);im.pop('id');im.update(product_id=pid,evidence='Local QA graphic, not real merchandise',confirmed=1)
        db.execute('INSERT INTO product_images('+','.join(im)+') VALUES('+','.join('?' for _ in im)+')',list(im.values()))
        return pid
    if action=='setup':
        assert not statefile.exists();state={'ids':[add(n) for n in range(5)]}
    else:
        state=json.loads(statefile.read_text())
        if action=='insert':
            if len(state['ids'])==5:state['ids'].append(add(5))
        elif action=='edit':db.execute('UPDATE catalog_products SET name=?,updated_at=? WHERE id=?',('Edited oldest local sample',1900000000,state['ids'][0]))
        elif action=='archive':db.execute('UPDATE catalog_products SET active=0 WHERE id=?',(state['ids'][-1],))
        elif action=='restore':db.execute('UPDATE catalog_products SET active=1 WHERE id=?',(state['ids'][-1],))
        else:raise ValueError('Unknown fixture action')
    statefile.write_text(json.dumps(state));print(json.dumps(state))
