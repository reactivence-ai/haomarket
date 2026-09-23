import sqlite3
from pathlib import Path

db = sqlite3.connect(Path(__file__).resolve().parent.parent / "haomarket.db")
checks = {
    "foreign_keys": not db.execute("PRAGMA foreign_key_check").fetchall(),
    "variant_stock_nonnegative": db.execute("SELECT COUNT(*) FROM product_variants WHERE stock < 0 OR reserved < 0 OR reserved > stock").fetchone()[0] == 0,
    "real_orders_have_items": db.execute("SELECT COUNT(*) FROM orders o WHERE user_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM order_items i WHERE i.order_id=o.id)").fetchone()[0] == 0,
    "orders_have_history": db.execute("SELECT COUNT(*) FROM orders o WHERE user_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM order_status_history h WHERE h.order_id=o.id)").fetchone()[0] == 0,
    "orders_have_payment": db.execute("SELECT COUNT(*) FROM orders o WHERE user_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM payments p WHERE p.order_id=o.id)").fetchone()[0] == 0,
    "inventory_is_audited": db.execute("SELECT COUNT(*) FROM inventory_movements").fetchone()[0] > 0,
}
for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} {name}")
raise SystemExit(0 if all(checks.values()) else 1)
