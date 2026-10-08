"""Read-only, non-personal evidence for browser cash/refund acceptance."""
import json
from pathlib import Path
import sqlite3
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import admin_reports
root=Path(__file__).resolve().parent.parent
fixture=Path(sys.argv[1]).resolve();assert fixture.is_relative_to(root/'.audit')
pid=int(sys.argv[2])
with sqlite3.connect((fixture/'haomarket.db').as_uri()+'?mode=ro',uri=True) as db:
    db.row_factory=sqlite3.Row
    result={'product':dict(db.execute('SELECT id,slug,name,category_id FROM catalog_products WHERE id=?',(pid,)).fetchone()),'variants':[dict(r) for r in db.execute('SELECT id,stock,reserved,price FROM product_variants WHERE product_id=?',(pid,))]}
    order=db.execute('SELECT o.id,o.number,o.status,o.total,o.delivery_fee FROM orders o JOIN order_items i ON i.order_id=o.id WHERE i.product_id=? ORDER BY o.id DESC LIMIT 1',(pid,)).fetchone()
    if order:
        oid=order['id'];result['order']=dict(order)
        for key,sql in {
            'payments':'SELECT id,status,amount,paid_at FROM payments WHERE order_id=?',
            'items':'SELECT id,quantity,unit_price FROM order_items WHERE order_id=?',
            'events':'SELECT pe.id,pe.new_status,pe.amount,pe.actor_id,pe.reference FROM payment_events pe JOIN payments p ON p.id=pe.payment_id WHERE p.order_id=? ORDER BY pe.id',
            'returns':'SELECT r.id,r.quantity,r.restock,r.actor_id FROM returns r JOIN order_items i ON i.id=r.order_item_id WHERE i.order_id=? ORDER BY r.id',
            'history':'SELECT new_status,actor_id FROM order_status_history WHERE order_id=? ORDER BY id',
        }.items():result[key]=[dict(r) for r in db.execute(sql,(oid,))]
        payment=result['payments'][-1]['id']
        result['audit']=[dict(r) for r in db.execute("SELECT action,actor_id,created_at FROM admin_audit WHERE entity='payment' AND entity_id=? ORDER BY id",(str(payment),))]
    result['report']=admin_reports.order_summary(db,0,int(time.time())+1,product_id=pid)
    result['rows']=admin_reports.rows(db,0,int(time.time())+1,product_id=pid)
print(json.dumps(result))
