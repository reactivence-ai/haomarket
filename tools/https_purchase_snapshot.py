"""Read only, deliberately limited output for isolated HTTPS acceptance orders."""
import json, sqlite3, sys
from pathlib import Path
fixture=Path(sys.argv[1]).resolve()
assert fixture.is_relative_to(Path(__file__).resolve().parents[1]/'.audit')
with sqlite3.connect((fixture/'haomarket.db').as_uri()+'?mode=ro',uri=True) as db:
    db.row_factory=sqlite3.Row
    orders=[]
    for row in db.execute("SELECT id,number,total,address_text FROM orders WHERE notes LIKE 'HTTPS browser acceptance %'"):
        order=dict(row)
        order['items']=[dict(i) for i in db.execute('SELECT variant_id,quantity,unit_price FROM order_items WHERE order_id=?',(row['id'],))]
        orders.append(order)
    print(json.dumps({'orders':orders}))
