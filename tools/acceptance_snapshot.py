"""Read-only, PII-free database checkpoints for the real browser acceptance."""
import contextlib
import json
from pathlib import Path
import sqlite3
import sys

root=Path(__file__).resolve().parent.parent
fixture=Path(sys.argv[1]).resolve()
assert fixture.is_relative_to(root/'.audit')
pid=int(sys.argv[2])
with contextlib.closing(sqlite3.connect((fixture/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as db:
    db.row_factory=sqlite3.Row
    p=dict(db.execute('SELECT id,category_id,active,revision,mxik,mxik_status,attributes_json FROM catalog_products WHERE id=?',(pid,)).fetchone())
    p['schema']=[dict(r) for r in db.execute('SELECT key,label,scope,required FROM category_attributes WHERE category_id=? ORDER BY id',(p['category_id'],))]
    p['variants']=[dict(r) for r in db.execute('SELECT id,sku,barcode,price,stock,reserved,active,attributes_json FROM product_variants WHERE product_id=? ORDER BY id',(pid,))]
    p['images']=[dict(r) for r in db.execute("SELECT id,path,position,confirmed,(length(evidence)>0) has_evidence FROM product_images WHERE product_id=? ORDER BY position,id",(pid,))]
    p['order']=None
    order=db.execute('SELECT o.id,o.status,o.total,o.delivery_fee FROM orders o JOIN order_items i ON i.order_id=o.id WHERE i.product_id=? ORDER BY o.id DESC LIMIT 1',(pid,)).fetchone()
    if order:
        p['order']=dict(order);oid=order['id']
        p['order']['items']=[dict(r) for r in db.execute('SELECT variant_id,quantity,unit_price,sku FROM order_items WHERE order_id=?',(oid,))]
        p['order']['payments']=[dict(r) for r in db.execute('SELECT status,amount FROM payments WHERE order_id=?',(oid,))]
        p['order']['history']=[r[0] for r in db.execute('SELECT new_status FROM order_status_history WHERE order_id=? ORDER BY id',(oid,))]
        p['order']['tasks']=[dict(r) for r in db.execute('SELECT assigned_to FROM warehouse_tasks WHERE order_id=?',(oid,))]
    p['movements']=[dict(r) for r in db.execute('SELECT reason,stock_delta,reserved_delta FROM inventory_movements WHERE product_id=? ORDER BY id',(pid,))]
print(json.dumps(p))
