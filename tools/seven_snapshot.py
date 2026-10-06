"""Read-only browser checkpoints; no product creation, private values omitted."""
import json,sqlite3,sys,re
from pathlib import Path
root=Path(__file__).resolve().parents[1];folder=Path(sys.argv[1]).resolve()
assert folder.is_relative_to(root/'.audit')
with sqlite3.connect((folder/'haomarket.db').as_uri()+'?mode=ro',uri=True) as db:
    db.row_factory=sqlite3.Row
    if len(sys.argv)<3:
        text=(folder/'ADMIN_LOGIN.txt').read_text(encoding='utf-8').split('Role: warehouse\n')[1]
        email=re.search(r'Email: (.+)',text)[1].strip()
        print(json.dumps({'warehouse_id':db.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone()[0]}))
    else:
        pid=int(sys.argv[2]);p=dict(db.execute('SELECT id,name,active,category_id,created_at,mxik,mxik_status,trade_state,attributes_json FROM catalog_products WHERE id=?',(pid,)).fetchone())
        p['variants']=[dict(r) for r in db.execute('SELECT id,sku,barcode,price,stock,reserved,attributes_json FROM product_variants WHERE product_id=? ORDER BY id',(pid,))]
        p['images']=[dict(r) for r in db.execute('SELECT id,path,position,confirmed,confirmed_by,confirmed_at,evidence FROM product_images WHERE product_id=? ORDER BY position,id',(pid,))]
        o=db.execute('SELECT o.id,o.number,o.status,o.total,o.delivery_fee FROM orders o JOIN order_items i ON i.order_id=o.id WHERE i.product_id=? ORDER BY o.id DESC LIMIT 1',(pid,)).fetchone();p['order']=dict(o) if o else None
        if o:
            p['order']['tasks']=[dict(r) for r in db.execute('SELECT assigned_to FROM warehouse_tasks WHERE order_id=?',(o['id'],))]
            p['order']['history']=[dict(r) for r in db.execute('SELECT new_status,actor_id,created_at FROM order_status_history WHERE order_id=? ORDER BY id',(o['id'],))]
            p['order']['payments']=[dict(r) for r in db.execute('SELECT status,amount FROM payments WHERE order_id=?',(o['id'],))]
            p['order']['items']=[dict(r) for r in db.execute('SELECT variant_id,quantity,unit_price FROM order_items WHERE order_id=?',(o['id'],))]
        p['movements']=[dict(r) for r in db.execute('SELECT reason,stock_delta,reserved_delta,actor_id,created_at FROM inventory_movements WHERE product_id=? ORDER BY id',(pid,))]
        image_ids=[str(i['id']) for i in p['images']];variant_ids=[str(v['id']) for v in p['variants']]
        audit=[dict(r) for r in db.execute('SELECT a.id,a.action,a.entity,a.entity_id,a.actor_id,a.created_at,u.role FROM admin_audit a LEFT JOIN users u ON u.id=a.actor_id ORDER BY a.id')]
        p['audit']=[a for a in audit if (a['entity']=='product' and a['entity_id']==str(pid)) or (a['entity']=='image' and a['entity_id'] in image_ids) or (a['entity']=='variant' and a['entity_id'] in variant_ids) or (a['entity']=='category' and a['entity_id']==str(p['category_id'])) or (o and a['entity']=='order' and a['entity_id']==str(o['id']))]
        print(json.dumps(p))
