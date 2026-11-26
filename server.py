"""Local HAOMARKET preview server with a small, secure authentication layer."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlparse, unquote, urlencode
from email import policy
from email.parser import BytesParser
from pathlib import Path
import hashlib
import hmac
import html
import mimetypes
import os
import re
import secrets
import sqlite3
import time
import json
from admin_workflow import workflow, pagination, query as admin_query
import commerce
import admin_catalog
import storefront
import admin_reports
import click_payments
import admin_settings
import delivery
import mailer
from payment_labels import status_label, provider_label

ROOT = Path(__file__).resolve().parent


def load_env():
    env_file = Path(os.environ.get("HAO_ENV_FILE", str(ROOT / ".env")))
    if not env_file.exists():
        return
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


load_env()
DB = Path(os.environ.get("HAO_DB_PATH", str(ROOT / "haomarket.db"))).resolve()
SESSIONS = {}
RATE_LIMIT = {}
APP_SECRET = os.environ.get("HAO_APP_SECRET", secrets.token_hex(32)).encode()
COOKIE_SECURE = os.environ.get("HAO_COOKIE_SECURE", "0") == "1"
_STATE = None


def persistent_state():
    global _STATE
    path = os.environ.get('HAO_STATE_PATH')
    if not path:
        return None  # Legacy embedded test harness; managed startup requires state.
    if _STATE is None:
        from runtime_state import State
        _STATE = State(path)
    return _STATE


def signing_key():
    state = persistent_state()
    return os.environ['HAO_APP_SECRET'].encode() if os.environ.get('HAO_APP_SECRET') else state.key() if state else APP_SECRET

# Internal staff roles. Public registration never accepts a submitted role.
ROLE_PERMISSIONS = {
    "customer": frozenset(), "seller": frozenset(),
    "product_admin": frozenset({"categories.manage", "reports.read"}),
    "operator": frozenset({"products.manage", "orders.read", "orders.manage", "reports.read"}),
    "warehouse": frozenset({"orders.read", "warehouse.manage", "reports.read"}),
    "superadmin": frozenset({"categories.manage", "users.manage", "audit.read", "products.manage", "orders.read", "orders.manage", "warehouse.manage", "reports.read"}),
}
STAFF_ROLES = ("superadmin", "product_admin", "operator", "warehouse")
ORDER_TRANSITIONS = {"new":{"warehouse","cancelled"}, "confirmed":{"warehouse","cancelled"}, "warehouse":{"packing","cancelled"}, "packing":{"shipped"}, "shipped":{"delivered"}, "delivered":set(), "cancelled":set()}
# Legacy confirmed remains readable as new; existing history is never rewritten.
STATUS_LABELS = {"new":"Yangi", "confirmed":"Yangi", "warehouse":"Yig‘ilyapti", "packing":"Qadoqlandi", "shipped":"Jo‘natildi", "delivered":"Yetkazildi", "cancelled":"Bekor qilingan"}


def allowed_order_actions(role, status):
    permitted = {"packing", "shipped", "delivered"} if role == "warehouse" else {"warehouse","cancelled"} if role == "operator" else set(STATUS_LABELS) if role == "superadmin" else set()
    return sorted(ORDER_TRANSITIONS.get(status, set()) & permitted, key=lambda item: list(STATUS_LABELS).index(item))


def has_permission(user, permission):
    return bool(user and user["status"] == "active" and permission in ROLE_PERMISSIONS.get(user["role"], ()))


def require_permission(db, user, permission):
    # Re-read under the write transaction, so a concurrent revocation wins.
    db.row_factory = sqlite3.Row
    current = db.execute("SELECT role,status FROM users WHERE id=?", (user["id"],)).fetchone() if user else None
    if not has_permission(current, permission):
        raise PermissionError("Bu amal uchun vakolat yo'q")


def record_audit(db, actor_id, action, entity, entity_id, before, after, reason):
    db.execute("INSERT INTO admin_audit(actor_id,action,entity,entity_id,before_json,after_json,reason,created_at) VALUES(?,?,?,?,?,?,?,?)",
               (actor_id,action,entity,str(entity_id),json.dumps(before,ensure_ascii=False),json.dumps(after,ensure_ascii=False),reason,int(time.time())))


def send_email(recipient, subject, message):
    mode = os.environ.get("HAO_MAIL_MODE", "disabled")
    if mode == "log":
        with (ROOT / "mail-outbox.log").open("a", encoding="utf-8") as outbox:
            outbox.write(f"\n--- {time.strftime('%Y-%m-%d %H:%M:%S')} ---\nTo: {recipient}\nSubject: {subject}\n{message}\n")
        return True
    return mailer.send(recipient,subject,message)

PAGES = {
    "/": ROOT / "index.html",
    "/index.html": ROOT / "index.html",
    "/katalog": ROOT / "restored/katalog6.html",
    "/kirish": ROOT / "restored/kirish.html",
    "/registratsiya": ROOT / "restored/registratsiya10.html",
    "/savat": ROOT / "restored/savat8.html",
    "/rasmiylashtirish": ROOT / "restored/rasmiylashtirish.html",
    "/profil": ROOT / "restored/profil2.html",
}


def load_products():
    products = {}
    for file in (ROOT / "restored").glob("mahsulot_*.html"):
        text = file.read_text(encoding="utf-8")
        item = re.search(r'action="https://haomarket\.uz/savat/(\d+)"', text)
        title = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
        price = re.search(r'<span class="text-2xl font-black">([\d\s]+)', text)
        image = re.search(r'<img[^>]+src="([^"]+)"', text)
        if not (item and title and price):
            continue
        item_id = int(item.group(1))
        products[item_id] = {
            "id": item_id,
            "name": re.sub(r"<[^>]+>", "", title.group(1)).strip(),
            "price": int(re.sub(r"\D", "", price.group(1))) * 100,
            "image": image.group(1) if image else "",
            "slug": re.sub(r"^mahsulot_|-?\d+$", "", file.stem),
            "category": "HAOMARKET",
        }
    for catalog_file in (ROOT / "restored/katalog6.html", ROOT / "restored/katalog_sort-price_asc7.html"):
      if catalog_file.exists():
        catalog = catalog_file.read_text(encoding="utf-8")
        for article in re.findall(r'<article class="group h-full">(.*?)</article>', catalog, re.S):
            link = re.search(r'/mahsulot/([^"?]+)-(\d+)', article)
            name = re.search(r'<h3[^>]*>(.*?)</h3>', article, re.S)
            price = re.search(r'<span class="font-black">([\d\s]+)', article)
            image = re.search(r'<img[^>]+src="([^"]+)"', article)
            category = re.search(r'<p class="text-xs[^>]*>(.*?)</p>', article, re.S)
            if not (link and name and price):
                continue
            item_id = int(link.group(2))
            products.setdefault(item_id, {
                "id": item_id, "slug": link.group(1),
                "name": re.sub(r"<[^>]+>", "", name.group(1)).strip(),
                "price": int(re.sub(r"\D", "", price.group(1))) * 100,
                "image": image.group(1) if image else "",
                "category": re.sub(r"<[^>]+>", "", category.group(1)).strip() if category else "HAOMARKET",
            })
    return products


PRODUCTS = load_products()


def active_product(product_id, db=None):
    if db is None:
        with sqlite3.connect(DB) as connection:
            return active_product(product_id, connection)
    db.row_factory = sqlite3.Row
    row = db.execute("SELECT * FROM catalog_products WHERE id=? AND active=1 AND price>0", (product_id,)).fetchone()
    import presentation
    if row and not presentation.local_preview() and str(product_id) in presentation.test_ids(db):
        return None
    return commerce.public_product(db,row) if row else None


def cart_entries(session, db=None):
    if db is None:
        with sqlite3.connect(DB) as connection:
            return cart_entries(session, connection)
    db.row_factory = sqlite3.Row
    entries = []
    for key, quantity in list(session.get("cart", {}).items()):
        parts = str(key).split(":")
        if len(parts) != 2 or not all(p.isdigit() for p in parts):
            continue
        product_id, variant_id = map(int, parts)
        product = active_product(product_id, db)
        variant = db.execute("SELECT * FROM product_variants WHERE id=? AND product_id=? AND active=1", (variant_id, product_id)).fetchone()
        if product and variant:
            product['price']=commerce.price_for(product,variant)
            entries.append({"key": str(key), "product": product, "variant": variant, "quantity": int(quantity)})
    return entries


def resolve_variant(product_id, submitted=None):
    if not str(submitted or "").isdigit():
        return None
    with sqlite3.connect(DB) as db:
        db.row_factory = sqlite3.Row
        return db.execute("SELECT * FROM product_variants WHERE id=? AND product_id=? AND active=1", (int(submitted), product_id)).fetchone()


def invalidate_sessions(user_id):
    if persistent_state():
        persistent_state().revoke(user_id)
    for sid, session in list(SESSIONS.items()):
        if session.get("user_id") == user_id:
            session["user_id"] = None
            SESSIONS.pop(sid, None)


def auth_stamp(user):
    return hashlib.sha256(bytes(user["password_hash"]) + user["email"].encode() + user["role"].encode() + user["status"].encode()).hexdigest()


def sync_inventory(db, product_id):
    db.execute("INSERT INTO inventory(product_id,stock,updated_at) VALUES(?,(SELECT COALESCE(SUM(stock),0) FROM product_variants WHERE product_id=?),?) ON CONFLICT(product_id) DO UPDATE SET stock=excluded.stock,updated_at=excluded.updated_at", (product_id, product_id, int(time.time())))


def change_order_status(db, order, status, actor_id, note="", warehouse_id=None):
    if status in ('packing','shipped','delivered') and db.execute("SELECT 1 FROM payments WHERE order_id=? AND provider='click' AND status!='paid'",(order['id'],)).fetchone():
        raise ValueError('Click to‘lovi tasdiqlanmagan')
    if status not in ORDER_TRANSITIONS.get(order["status"], set()):
        raise ValueError("Statuslar ketma-ketligi noto‘g‘ri")
    items = db.execute("SELECT * FROM order_items WHERE order_id=?", (order["id"],)).fetchall()
    now = int(time.time())
    if status == 'warehouse':
        if warehouse_id is None:
            staff=db.execute("SELECT id FROM users WHERE role='warehouse' AND status='active' ORDER BY id").fetchall()
            if len(staff)!=1:raise ValueError('Masul omborchini tanlang.')
            warehouse_id=staff[0][0]
        if not db.execute("SELECT 1 FROM users WHERE id=? AND role='warehouse' AND status='active'",(warehouse_id,)).fetchone():raise ValueError('Faol omborchi topilmadi.')
        db.execute('INSERT INTO warehouse_tasks(order_id,assigned_by,assigned_to,created_at,updated_at) VALUES(?,?,?,?,?)',(order['id'],actor_id,warehouse_id,now,now))
        record_audit(db,actor_id,'warehouse.handoff','order',order['id'],None,{'queue':'warehouse','assigned_to':warehouse_id},note or 'Omborga yuborish')
    if status in ('packing','shipped','delivered'):
        task=db.execute('SELECT assigned_to FROM warehouse_tasks WHERE order_id=?',(order['id'],)).fetchone()
        if not task:raise ValueError('Ombor topshirig‘i topilmadi')
        actor=db.execute('SELECT role FROM users WHERE id=?',(actor_id,)).fetchone()
        if task[0]!=actor_id and (not actor or actor[0]!='superadmin'):
            raise PermissionError('Buyurtma boshqa omborchiga biriktirilgan')
        db.execute('UPDATE warehouse_tasks SET assigned_to=COALESCE(assigned_to,?),updated_at=? WHERE order_id=?',(actor_id,now,order['id']))
        if task[0] is None:record_audit(db,actor_id,'warehouse.claim','order',order['id'],{'assigned_to':None},{'assigned_to':actor_id},note or 'Yig‘ish va qadoqlash')
    for item in items:
        quantity = item["quantity"]
        if status in ("cancelled", "shipped"):
            sql = "UPDATE product_variants SET reserved=reserved-?" + (",stock=stock-?" if status == "shipped" else "")
            args = [quantity] + ([quantity] if status == "shipped" else [])
            sql += " WHERE id=? AND product_id=? AND reserved>=? AND stock>=?"
            args += [item["variant_id"], item["product_id"], quantity, quantity]
            if db.execute(sql, args).rowcount != 1:
                raise ValueError("Ombor rezervi mos emas. O‘zgarish bekor qilindi.")
            db.execute("INSERT INTO inventory_movements(product_id,variant_id,change_qty,reason,reference,actor_id,created_at,stock_delta,reserved_delta) VALUES(?,?,?,?,?,?,?,?,?)", (item["product_id"],item["variant_id"],quantity if status == "cancelled" else -quantity,"release" if status == "cancelled" else "shipment",order["number"],actor_id,now,0 if status=='cancelled' else -quantity,-quantity))
        sync_inventory(db, item["product_id"])
    if status == "cancelled":
        db.execute("UPDATE payments SET status=CASE WHEN status='paid' THEN 'refund_pending' ELSE 'cancelled' END,updated_at=? WHERE order_id=?", (now,order["id"]))
    # Delivery alone is not evidence of payment. Cash collection needs a separate confirmation.
    db.execute("UPDATE orders SET status=?,updated_at=? WHERE id=?", (status,now,order["id"]))
    db.execute("INSERT INTO order_status_history(order_id,old_status,new_status,actor_id,note,created_at) VALUES(?,?,?,?,?,?)", (order["id"],order["status"],status,actor_id,note,now))
    if actor_id is not None: record_audit(db,actor_id,"order.status","order",order["id"],{"status":order["status"]},{"status":status},note or "Order workflow")


def setup_db():
    with sqlite3.connect(DB) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL, password_hash BLOB NOT NULL, salt BLOB NOT NULL,
            created_at INTEGER NOT NULL)""")
        columns = {row[1] for row in db.execute("PRAGMA table_info(users)")}
        if "role" not in columns:
            db.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'")
        email_verification_migration = "email_verified_at" not in columns
        for column, definition in {
            "email_verified_at": "INTEGER", "status": "TEXT NOT NULL DEFAULT 'active'",
            "terms_accepted_at": "INTEGER", "terms_version": "TEXT", "registration_ip": "TEXT",
        }.items():
            if column not in columns:
                db.execute(f"ALTER TABLE users ADD COLUMN {column} {definition}")
        if email_verification_migration:
            db.execute("UPDATE users SET email_verified_at=created_at WHERE email_verified_at IS NULL")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS users_phone_unique ON users(phone)")
        db.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY, number TEXT UNIQUE NOT NULL, customer_name TEXT NOT NULL,
            phone TEXT NOT NULL, total INTEGER NOT NULL, status TEXT NOT NULL,
            created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS inventory (
            product_id INTEGER PRIMARY KEY, stock INTEGER NOT NULL DEFAULT 0,
            updated_at INTEGER NOT NULL)""")
        order_columns = {row[1] for row in db.execute("PRAGMA table_info(orders)")}
        for column, definition in {
            "user_id": "INTEGER REFERENCES users(id)", "address_text": "TEXT",
            "payment_method": "TEXT NOT NULL DEFAULT 'cash'", "notes": "TEXT",
        }.items():
            if column not in order_columns:
                db.execute(f"ALTER TABLE orders ADD COLUMN {column} {definition}")
        db.execute("""CREATE TABLE IF NOT EXISTS product_variants (
            id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL, size TEXT NOT NULL,
            color TEXT NOT NULL, stock INTEGER NOT NULL DEFAULT 0,
            reserved INTEGER NOT NULL DEFAULT 0, UNIQUE(product_id,size,color))""")
        db.execute("""CREATE TABLE IF NOT EXISTS addresses (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            label TEXT NOT NULL, recipient_name TEXT NOT NULL, phone TEXT NOT NULL,
            region TEXT NOT NULL, district TEXT NOT NULL, street TEXT NOT NULL,
            postal_code TEXT, landmark TEXT, is_default INTEGER NOT NULL DEFAULT 0,
            created_at INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
            product_id INTEGER NOT NULL, variant_id INTEGER REFERENCES product_variants(id),
            product_name TEXT NOT NULL, size TEXT, color TEXT,
            unit_price INTEGER NOT NULL, quantity INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS order_status_history (
            id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
            old_status TEXT, new_status TEXT NOT NULL, actor_id INTEGER REFERENCES users(id),
            note TEXT, created_at INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS inventory_movements (
            id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL, variant_id INTEGER,
            change_qty INTEGER NOT NULL, reason TEXT NOT NULL, reference TEXT,
            actor_id INTEGER REFERENCES users(id), created_at INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
            provider TEXT NOT NULL, amount INTEGER NOT NULL, status TEXT NOT NULL,
            external_id TEXT, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS password_reset_tokens (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token_hash TEXT NOT NULL, expires_at INTEGER NOT NULL, used_at INTEGER)""")
        db.execute("""CREATE TABLE IF NOT EXISTS email_verification_tokens (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            token_hash TEXT UNIQUE NOT NULL, expires_at INTEGER NOT NULL, used_at INTEGER,
            created_at INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS catalog_products (
            id INTEGER PRIMARY KEY, seller_id INTEGER REFERENCES users(id), name TEXT NOT NULL,
            slug TEXT UNIQUE NOT NULL, category TEXT NOT NULL, price INTEGER NOT NULL,
            image TEXT, active INTEGER NOT NULL DEFAULT 1, created_at INTEGER NOT NULL,
            updated_at INTEGER NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS favorites (
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            product_id INTEGER NOT NULL, created_at INTEGER NOT NULL,
            PRIMARY KEY(user_id,product_id))""")
        db.execute("""CREATE TABLE IF NOT EXISTS product_reviews (
            id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            product_id INTEGER NOT NULL, rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            body TEXT NOT NULL, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL,
            UNIQUE(user_id,product_id))""")
        product_columns = {row[1] for row in db.execute("PRAGMA table_info(catalog_products)")}
        for column in ("description", "source"):
            if column not in product_columns:
                db.execute(f"ALTER TABLE catalog_products ADD COLUMN {column} TEXT NOT NULL DEFAULT ''")
        db.execute("""CREATE TABLE IF NOT EXISTS admin_audit (
            id INTEGER PRIMARY KEY, actor_id INTEGER NOT NULL REFERENCES users(id),
            action TEXT NOT NULL, entity TEXT NOT NULL, entity_id TEXT NOT NULL,
            before_json TEXT NOT NULL, after_json TEXT NOT NULL, reason TEXT NOT NULL,
            created_at INTEGER NOT NULL)""")
        commerce.migrate(db)
        click_payments.migrate(db)
        admin_settings.migrate(db)
        delivery.migrate(db)


def seed_demo_users():
    demo_password = os.environ.get("HAO_DEMO_PASSWORD")
    if not demo_password:
        return
    accounts = (
        ("Xaridor", "xaridor@haomarket.test", "+998901111111", "customer"),
        ("Operator", "operator@haomarket.test", "+998902222222", "operator"),
        ("Omborchi", "ombor@haomarket.test", "+998903333333", "warehouse"),
        ("Sotuvchi", "sotuvchi@haomarket.test", "+998904444444", "seller"),
    )
    with sqlite3.connect(DB) as db:
        for name, email, phone, role in accounts:
            existing = db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
            if existing:
                db.execute("UPDATE users SET role=? WHERE id=?", (role, existing[0]))
                continue
            digest, salt = password_hash(demo_password)
            db.execute("INSERT INTO users(name,email,phone,password_hash,salt,created_at,role) VALUES(?,?,?,?,?,?,?)", (name,email,phone,digest,salt,int(time.time()),role))


def seed_operations():
    now = int(time.time())
    demo_orders = (
        ("HAO-1048", "Aziza Karimova", "+998901234567", 57800000, "new"),
        ("HAO-1047", "Javohir Aliyev", "+998935551122", 34900000, "confirmed"),
        ("HAO-1046", "Madina Sobirova", "+998977778899", 74800000, "warehouse"),
        ("HAO-1045", "Sardor Qodirov", "+998998887766", 29900000, "packing"),
    )
    with sqlite3.connect(DB) as db:
        seller = db.execute("SELECT id FROM users WHERE role='seller' ORDER BY id LIMIT 1").fetchone()
        seller_id = seller[0] if seller else None
        for number, customer, phone, total, status in demo_orders:
            db.execute("INSERT OR IGNORE INTO orders(number,customer_name,phone,total,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?)", (number,customer,phone,total,status,now,now))
        for product_id in PRODUCTS:
            db.execute("INSERT OR IGNORE INTO inventory(product_id,stock,updated_at) VALUES(?,?,?)", (product_id, 4 + (product_id * 3) % 23, now))
            product = PRODUCTS[product_id]
            db.execute("INSERT OR IGNORE INTO catalog_products(id,seller_id,name,slug,category,price,image,active,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (product_id,seller_id,product["name"],product["slug"],product.get("category","HAOMARKET"),product["price"],product.get("image",""),1,now,now))
            base_stock = 4 + (product_id * 3) % 23
            for size, color in (("S","Oq"),("M","Bej"),("L","Ko‘k")):
                db.execute("INSERT OR IGNORE INTO product_variants(product_id,size,color,stock,reserved) VALUES(?,?,?,?,0)", (product_id,size,color,base_stock))
            total_stock = db.execute("SELECT COALESCE(SUM(stock),0) FROM product_variants WHERE product_id=?", (product_id,)).fetchone()[0]
            db.execute("UPDATE inventory SET stock=?,updated_at=? WHERE product_id=?", (total_stock,now,product_id))


def sync_catalog_products():
    with sqlite3.connect(DB) as db:
        db.row_factory = sqlite3.Row
        PRODUCTS.clear()
        for row in db.execute("SELECT * FROM catalog_products WHERE active=1 AND price>0"):
            PRODUCTS[row["id"]] = {"id":row["id"],"name":row["name"],"slug":row["slug"],"category":row["category"],"price":row["price"],"image":row["image"] or "/assets/products/demo/hao-0001.webp"}


def seed_market_expansion():
    new_products = (
        (201,"Yog‘och konstruktor to‘plami","yogoch-konstruktor","O‘yinchoqlar",249000,"/assets/market/toys.png",24),
        (202,"Interaktiv robot do‘st","interaktiv-robot","O‘yinchoqlar",329000,"/assets/market/toys.png",15),
        (203,"Rangli rivojlantiruvchi pazl","rangli-pazl","O‘yinchoqlar",119000,"/assets/market/toys.png",32),
        (204,"Yumshoq ayiqcha Premium","yumshoq-oyiqcha","O‘yinchoqlar",159000,"/assets/market/toys.png",18),
        (205,"Amber Bloom Eau de Parfum","amber-bloom-parfum","Parfyumeriya",449000,"/assets/market/perfume.png",20),
        (206,"Rose Mist Eau de Parfum","rose-mist-parfum","Parfyumeriya",389000,"/assets/market/perfume.png",17),
        (207,"Cedar Noir erkaklar atiri","cedar-noir-parfum","Parfyumeriya",519000,"/assets/market/perfume.png",13),
        (208,"Fresh Citrus kundalik atir","fresh-citrus-parfum","Parfyumeriya",279000,"/assets/market/perfume.png",26),
        (209,"Simsiz quloqchin Pro","simsiz-quloqchin-pro","Elektronika",599000,"/assets/market/electronics.png",21),
        (210,"Smart soat Active","smart-soat-active","Elektronika",749000,"/assets/market/electronics.png",14),
        (211,"Mini Bluetooth karnay","mini-bluetooth-karnay","Elektronika",359000,"/assets/market/electronics.png",28),
        (212,"Powerbank 20 000 mAh","powerbank-20000","Elektronika",289000,"/assets/market/electronics.png",35),
        (213,"Aroma diffuzor Air","aroma-diffuzor-air","Uy va oshxona",329000,"/assets/market/home.png",19),
        (214,"Termo krujka Travel","termo-krujka-travel","Uy va oshxona",219000,"/assets/market/home.png",31),
        (215,"Minimal stol lampasi","minimal-stol-lampasi","Uy va oshxona",269000,"/assets/market/home.png",16),
        (216,"Keramika vaza Nordic","keramika-vaza-nordic","Uy va oshxona",189000,"/assets/market/home.png",22),
    )
    now = int(time.time())
    with sqlite3.connect(DB) as db:
        seller = db.execute("SELECT id FROM users WHERE role='seller' ORDER BY id LIMIT 1").fetchone()
        seller_id = seller[0] if seller else None
        for product_id,name,slug,category,price,image,stock in new_products:
            db.execute("INSERT OR IGNORE INTO catalog_products(id,seller_id,name,slug,category,price,image,active,created_at,updated_at) VALUES(?,?,?,?,?,?,?,1,?,?)", (product_id,seller_id,name,slug,category,price*100,image,now,now))
            variant = db.execute("SELECT id FROM product_variants WHERE product_id=? LIMIT 1", (product_id,)).fetchone()
            if not variant:
                cur = db.execute("INSERT INTO product_variants(product_id,size,color,stock,reserved) VALUES(?,?,?,?,0)", (product_id,"Standart","Asosiy",stock))
                db.execute("INSERT INTO inventory_movements(product_id,variant_id,change_qty,reason,reference,actor_id,created_at) VALUES(?,?,?,?,?,?,?)", (product_id,cur.lastrowid,stock,"initial_stock","catalog_expansion",seller_id,now))
            total = db.execute("SELECT COALESCE(SUM(stock),0) FROM product_variants WHERE product_id=?", (product_id,)).fetchone()[0]
            db.execute("INSERT INTO inventory(product_id,stock,updated_at) VALUES(?,?,?) ON CONFLICT(product_id) DO UPDATE SET stock=excluded.stock,updated_at=excluded.updated_at", (product_id,total,now))
        db.execute("UPDATE catalog_products SET slug='yumshoq-oyiqcha' WHERE id=204")
        category_map = {
            "Erkaklar kiyimi": (1,2,3), "Ustki kiyim": (4,16),
            "Ayollar kiyimi": (5,6,7,8), "Bolalar kiyimi": (9,10,11,12),
            "Sport kiyimlari": (13,14,15), "Aksessuarlar": (17,18,19,20,22),
        }
        for category_name, ids in category_map.items():
            placeholders = ",".join("?" for _ in ids)
            db.execute(f"UPDATE catalog_products SET category=? WHERE id IN ({placeholders})", (category_name,*ids))


def password_hash(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return digest, salt


def get_user(email):
    with sqlite3.connect(DB) as db:
        db.row_factory = sqlite3.Row
        return db.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()


def route_links(text):
    text = text.replace("https://haomarket.uz/storage/", "/assets/")
    text = text.replace("https://haomarket.uz/build/assets/app-DtaYTc38.css", "/assets/original/app.css")
    text = text.replace("https://haomarket.uz/build/assets/app-PdyVknpf.js", "/assets/original/app.js")
    replacements = {
        "https://haomarket.uz/katalog?sort=price_asc": "/katalog?sort=price_asc",
        "https://haomarket.uz/registratsiya": "/registratsiya",
        "https://haomarket.uz/rasmiylashtirish": "/rasmiylashtirish",
        "https://haomarket.uz/kirish": "/kirish",
        "https://haomarket.uz/profil": "/profil",
        "https://haomarket.uz/savat": "/savat",
        "https://haomarket.uz/chiqish": "/chiqish",
        "https://haomarket.uz/katalog": "/katalog",
        "https://haomarket.uz/": "/",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Some saved pages use the bare production origin for the home link.
    text = text.replace('href="https://haomarket.uz"', 'href="/"')
    text = text.replace('action="https://haomarket.uz"', 'action="/"')
    # Saved production pages contain Cloudflare-only helpers. They are not
    # needed locally and otherwise create noisy 404s and broken email labels.
    text = re.sub(r'<script[^>]+(?:cdn-cgi|static\.cloudflareinsights\.com)[^>]*>.*?</script>', '', text, flags=re.S)
    text = re.sub(r'<a[^>]+class="__cf_email__"[^>]*>\[email&#160;protected\]</a>', 'support@haomarket.uz', text)
    return text


class Handler(SimpleHTTPRequestHandler):
    server_version = "HAOMARKET"
    root_path = ROOT

    def end_headers(self):
        state = persistent_state()
        if state:
            if getattr(self,'state_session',None) is not None:
                state.save(self.state_sid,self.state_session)
            state.finish(True)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data: https://haomarket.uz; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self' data:; connect-src 'self'")
        super().end_headers()

    def session(self):
        state = persistent_state()
        if state:state.begin()
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        raw_cookie = cookie.get("hao_session")
        sid_value = None
        if raw_cookie and "." in raw_cookie.value:
            candidate, signature = raw_cookie.value.rsplit(".", 1)
            expected = hmac.new(signing_key(), candidate.encode(), hashlib.sha256).hexdigest()
            if hmac.compare_digest(signature, expected):
                sid_value = candidate
        session = (state.get(sid_value) if state else SESSIONS.get(sid_value)) if sid_value else None
        if not session or session["expires"] < time.time():
            token = secrets.token_urlsafe(32)
            sid_value = secrets.token_urlsafe(32)
            session = {"csrf": token, "user_id": None, "cart": {}, "expires": time.time() + 7200}
            if state:state.create(sid_value,session)
            else:SESSIONS[sid_value] = session
            self.new_session = sid_value
        else:
            session["expires"] = time.time() + 7200
            self.new_session = None
        if state:self.state_sid,self.state_session = sid_value,session
        return session

    def finish(self):
        try:
            super().finish()
        finally:
            if persistent_state():persistent_state().finish(False)

    def send_cookie(self):
        if getattr(self, "new_session", None):
            signature = hmac.new(signing_key(), self.new_session.encode(), hashlib.sha256).hexdigest()
            secure = "; Secure" if COOKIE_SECURE else ""
            self.send_header("Set-Cookie", f"hao_session={self.new_session}.{signature}; Path=/; HttpOnly; SameSite=Lax; Max-Age=7200{secure}")

    def rotate_session(self, session):
        state = persistent_state()
        if state:
            state.delete(self.state_sid)
            self.new_session = secrets.token_urlsafe(32)
            session['csrf'] = secrets.token_urlsafe(32)
            session['expires'] = time.time()+7200
            self.state_sid,self.state_session = self.new_session,session
            state.create(self.new_session,session)
            return
        old_sid = next((sid for sid, value in SESSIONS.items() if value is session), None)
        if old_sid:
            SESSIONS.pop(old_sid, None)
        self.new_session = secrets.token_urlsafe(32)
        session["csrf"] = secrets.token_urlsafe(32)
        session["expires"] = time.time() + 7200
        SESSIONS[self.new_session] = session

    def registration_page(self, session, message="", status=200, values=None):
        values = values or {}
        text = route_links(PAGES["/registratsiya"].read_text(encoding="utf-8"))
        text = re.sub(r'(<meta name="csrf-token" content=")[^"]+', r'\g<1>' + session["csrf"], text)
        text = re.sub(r'(name="_token" value=")[^"]+', r'\g<1>' + session["csrf"], text)
        text = text.replace("Hozircha alohida tasdiqlash kodi talab qilinmaydi.", "Profil yaratgach, emailingizga yuborilgan havola orqali manzilni tasdiqlang.")
        for field in ("name", "email", "phone"):
            safe = html.escape(values.get(field, "+998" if field == "phone" else ""), quote=True)
            text = re.sub(rf'(name="{field}" value=")[^"]*', rf'\g<1>{safe}', text, count=1)
        if message:
            alert = f'<div role="alert" class="mb-6 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm font-bold text-red-700">{html.escape(message)}</div>'
            text = text.replace('<form method="post"', alert + '<form method="post"', 1)
        return self.send_html(text, session, status)

    def verification_required_page(self, session, user):
        now = int(time.time())
        raw_token = secrets.token_urlsafe(32)
        with sqlite3.connect(DB) as db:
            db.execute("UPDATE email_verification_tokens SET used_at=? WHERE user_id=? AND used_at IS NULL", (now,user["id"]))
            db.execute("INSERT INTO email_verification_tokens(user_id,token_hash,expires_at,created_at) VALUES(?,?,?,?)", (user["id"],hashlib.sha256(raw_token.encode()).hexdigest(),now+86400,now))
        base_url = mailer.base_url()
        verify_url = f"{base_url}/emailni-tasdiqlash?token={raw_token}"
        sent = send_email(user["email"], "HAOMARKET emailingizni tasdiqlang", f"Profilni tasdiqlash (24 soat amal qiladi):\n{verify_url}")
        local_action = f'<a href="{html.escape(verify_url, quote=True)}" class="btn-primary mt-6 w-full">Emailni tasdiqlash</a>' if os.environ.get("HAO_MAIL_MODE") == "log" else ""
        delivery = "Lokal sinov rejimida quyidagi tugma tasdiqlash havolasini ochadi." if local_action else ("Yangi tasdiqlash havolasi emailingizga yuborildi." if sent else "Xat yuborilmadi. Administrator bilan bog‘laning.")
        content = f'''<main class="container-page py-16"><section class="mx-auto max-w-lg rounded-[2rem] border border-amber-200 bg-white p-8 text-center"><span class="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-amber-100 text-2xl">✉</span><p class="eyebrow mt-5">Hisob xavfsizligi</p><h1 class="mt-3 text-3xl font-black">Emailni tasdiqlang</h1><p class="mt-4 text-stone-600">{html.escape(user['email'])} manzili hali tasdiqlanmagan. {html.escape(delivery)}</p>{local_action}<a href="/kirish" class="mt-4 inline-block text-sm font-bold underline">Kirishga qaytish</a></section></main>'''
        return self.send_html(self.page_shell("Emailni tasdiqlash", content), session, 403)

    def redirect(self, location):
        self.send_response(303)
        self.send_cookie()
        self.send_header("Location", location)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def current_user(self, session):
        if not session.get("user_id"):
            return None
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            user = db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
        if not user or user["status"] != "active" or not user["email_verified_at"] or session.get("auth_stamp") != auth_stamp(user):
            session["user_id"] = None
            return None
        return user

    def send_error(self, code, message=None, explain=None):
        message = message or self.responses.get(code, ("So‘rov bajarilmadi",))[0]
        if "application/json" in self.headers.get("Accept", ""):
            return self.send_json(code, {"message": message})
        body = ('<!doctype html><html lang="uz"><meta charset="utf-8"><title>Xatolik</title><h1>' + str(code) + '</h1><p role="alert">' + html.escape(message) + '</p><a href="/">Bosh sahifa</a></html>').encode("utf-8")
        self.send_response(code)
        self.send_cookie()
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def serve_page(self, path, session):
        if path in ("/profil", "/rasmiylashtirish") and not self.current_user(session):
            return self.redirect("/kirish?next=" + path)
        if path == "/rasmiylashtirish":
            return self.checkout_page(session)
        if path in ("/", "/index.html"):
            import home_restore
            return self.send_html(home_restore.render(ROOT,DB,session,sum(e['quantity'] for e in cart_entries(session))), session)
        file = PAGES[path]
        if path == "/profil":
            profile_files = {"customer": "profil2.html", "operator": "profil3.html", "warehouse": "profil4.html"}
            file = ROOT / "restored" / profile_files.get(self.current_user(session)["role"], "profil2.html")
        text = route_links(file.read_text(encoding="utf-8"))
        text = re.sub(r'(<meta name="csrf-token" content=")[^"]+', r'\g<1>' + session["csrf"], text)
        text = re.sub(r'(name="_token" value=")[^"]+', r'\g<1>' + session["csrf"], text)
        user = self.current_user(session)
        if user and path in ("/profil", "/rasmiylashtirish"):
            text = re.sub(r"HAOMARKET test (xaridori|operatori|omborchisi)", html.escape(user["name"]), text)
            text = text.replace("xaridor@haomarket.test", html.escape(user["email"])).replace("operator@haomarket.test", html.escape(user["email"])).replace("ombor@haomarket.test", html.escape(user["email"]))
            text = text.replace("+998901111111", html.escape(user["phone"])).replace("+998902222222", html.escape(user["phone"])).replace("+998903333333", html.escape(user["phone"]))
        if user and path == "/profil":
            for field in ("name", "email", "phone"):
                text = text.replace("__USER_" + field.upper() + "__", html.escape(user[field], quote=True))
            orders_html, addresses_html = self.profile_sections(user, session)
            text = re.sub(r'<section id="buyurtmalar".*?(?=<section id="manzillar")', orders_html, text, flags=re.S)
            text = re.sub(r'<section id="manzillar".*?(?=<section id="xavfsizlik")', addresses_html, text, flags=re.S)
        if path == "/katalog":
            text = re.sub(r'<main class="min-h-\[65vh\]">.*?</main>', self.catalog_markup(session), text, flags=re.S)
        cart_count = sum(entry["quantity"] for entry in cart_entries(session))
        count_class = "inline-grid" if cart_count else "hidden"
        text = re.sub(
            r'(<span data-cart-count class=")[^"]*(">)\d+(</span>)',
            lambda match: match.group(1) + f"absolute -right-1.5 -top-1.5 min-w-5 place-items-center rounded-full bg-lime-400 px-1 text-[10px] font-black text-stone-950 ring-2 ring-white {count_class}" + match.group(2) + str(cart_count) + match.group(3),
            text,
        )
        if path == "/savat" and session.get("cart"):
            text = re.sub(r'<main class="min-h-\[65vh\]">.*?</main>', self.cart_markup(session), text, flags=re.S)
        text = text.replace("</head>", '<link rel="stylesheet" href="/assets/marketplace.css"></head>')
        text = text.replace("</body>", '<script src="/assets/cart-session-fix.js" defer></script></body>')
        return self.send_html(text, session)

    def catalog_markup(self, session):
        params = parse_qs(urlparse(self.path).query)
        query = params.get("q", [""])[-1].strip().lower()
        category = params.get("category", ["Barchasi"])[-1]
        sort = params.get("sort", ["new"])[-1]
        user = self.current_user(session)
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            import presentation
            demo_mode = presentation.local_preview()
            if not demo_mode:
                params.pop("collection", None)
            rows = [commerce.public_product(db,row) for row in db.execute("SELECT * FROM catalog_products WHERE active=1").fetchall()]
            rows, dynamic_categories, attribute_filters, category_title = storefront.catalog_selection(db,rows,params)
            favorite_ids = {row[0] for row in db.execute("SELECT product_id FROM favorites WHERE user_id=?", (user["id"],))} if user else set()
            ratings = {row[0]:(row[1],row[2]) for row in db.execute("SELECT product_id,ROUND(AVG(rating),1),COUNT(*) FROM product_reviews GROUP BY product_id")}
        products = [dict(row) for row in rows]
        if query:
            products = [p for p in products if query in p["name"].lower() or query in p["category"].lower() or query in p["brand"].lower()]
        if category != "Barchasi":
            products = [p for p in products if category.lower() in p["category"].lower()]
        if sort == "price_asc": products.sort(key=lambda p:p["price"])
        elif sort == "price_desc": products.sort(key=lambda p:p["price"], reverse=True)
        else: products.sort(key=lambda p:(p["created_at"],p["id"]), reverse=True)
        categories = ["Barchasi"]+sorted({p["category"] for p in rows if not p['category_id']})
        chips = dynamic_categories + "".join(f'<a class="btn-secondary" href="/katalog?{html.escape(urlencode({"q": query,"category": name,"sort": sort}),quote=True)}">{html.escape(name)}</a>' for name in categories if name!='Barchasi')
        catalog_count=len(products)
        offset,catalog_pager=pagination({k:v[-1] for k,v in params.items()},catalog_count,per_page=24)
        products=products[offset:offset+24]
        notice=admin_settings.public_text(DB,'catalog_notice')
        catalog_notice='<div class="catalog-notice">'+notice+'</div>' if notice else ''
        if demo_mode and params.get('collection',[''])[-1]=='tests':catalog_notice+='<p class="catalog-notice">Alohida sinov yozuvlari · <a href="/katalog">Asosiy assortiment</a></p>'
        cards = []
        for product in products:
            image = route_links(product["image"] or "/assets/products/demo/hao-0001.webp")
            rating, review_count = ratings.get(product["id"], (0, 0))
            favorite = "♥" if product["id"] in favorite_ids else "♡"
            favorite_action = f'''<form action="/sevimlilar/{product['id']}" method="post" class="absolute left-4 top-4 z-10"><input type="hidden" name="_token" value="{session['csrf']}"><input type="hidden" name="next" value="/katalog"><button class="grid h-10 w-10 place-items-center rounded-full bg-white/95 text-xl shadow" aria-label="Sevimlilarga qo‘shish">{favorite}</button></form>''' if user else '<a href="/kirish?next=/katalog" aria-label="Sevimlilarga qo‘shish uchun kirish" class="absolute left-4 top-4 z-10 grid h-10 w-10 place-items-center rounded-full bg-white/95 text-xl shadow">♡</a>'
            with sqlite3.connect(DB) as db:
                db.row_factory=sqlite3.Row
                variants=db.execute('SELECT * FROM product_variants WHERE product_id=? AND active=1 ORDER BY id',(product['id'],)).fetchall()
            cards.append(storefront.card(product,variants,favorite_action,session['csrf'],rating,review_count))
        empty = '<div class="col-span-full rounded-[2rem] border border-dashed border-stone-300 bg-white p-14 text-center"><h2 class="text-2xl font-black">Mahsulot topilmadi</h2><a href="/katalog" class="btn-primary mt-5">Filtrlarni tozalash</a></div>'
        return f'''<main class="min-h-[65vh]"><section class="container-page py-12"><div class="catalog-hero rounded-[2.5rem] bg-stone-950 px-7 py-10 text-white sm:px-10"><p class="eyebrow">HAOMARKET KATALOGI</p><h1 class="text-4xl font-black sm:text-6xl">Har bir ehtiyoj uchun.</h1><p class="mt-4 max-w-2xl text-stone-400">Kiyimlar, o‘yinchoqlar, atirlar, elektronika va uy uchun saralangan mahsulotlar.</p></div><form action="/katalog" method="get" role="search" aria-label="Katalog qidiruvi" class="catalog-search mt-8 grid gap-3 rounded-3xl bg-white p-4 md:grid-cols-[1fr_auto]">{attribute_filters}<input type="hidden" name="category" value="{html.escape(category, quote=True)}"><div class="catalog-query"><input aria-label="Mahsulot yoki kategoriya qidirish" name="q" value="{html.escape(query)}" class="form-input" placeholder="Mahsulot yoki kategoriya qidiring…"><button class="btn-primary">Qidirish</button></div><select aria-label="Mahsulotlarni saralash" name="sort" class="form-input" onchange="this.form.submit()"><option value="new" {'selected' if sort=='new' else ''}>Yangi mahsulotlar</option><option value="price_asc" {'selected' if sort=='price_asc' else ''}>Avval arzonlari</option><option value="price_desc" {'selected' if sort=='price_desc' else ''}>Avval qimmatlari</option></select></form>{catalog_notice}<nav aria-label="Kategoriyalar" class="catalog-categories mt-5 flex gap-2">{chips}</nav><div class="mt-8 flex items-end justify-between"><div><p class="eyebrow">SARALANGAN</p><h2 class="text-3xl font-black">{html.escape(category_title or category)}</h2></div><span class="text-sm text-stone-500">{catalog_count} ta mahsulot</span></div><div class="mt-6 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">{''.join(cards) if cards else empty}</div>{catalog_pager}</section></main>'''

    def profile_sections(self, user, session):
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            orders = db.execute("SELECT * FROM orders WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user["id"],)).fetchall()
            addresses = db.execute("SELECT * FROM addresses WHERE user_id=? ORDER BY is_default DESC,id DESC", (user["id"],)).fetchall()
        labels = STATUS_LABELS
        order_rows = "".join(f'<a href="/buyurtma/{html.escape(o["number"])}" class="flex flex-col justify-between gap-3 border-t border-stone-100 py-5 sm:flex-row"><span><b>#{html.escape(o["number"])}</b><small class="ml-3 text-stone-400">{time.strftime("%d.%m.%Y",time.localtime(o["created_at"]))}</small></span><span class="flex gap-4"><span class="rounded-full bg-lime-100 px-3 py-1 text-xs font-bold">{labels.get(o["status"],o["status"])}</span><b>{o["total"]//100:,} so‘m</b></span></a>' for o in orders) or '<div class="py-10 text-center text-stone-500">Hali buyurtma bermagansiz.</div>'
        orders_html = f'<section id="buyurtmalar" class="scroll-mt-28 rounded-[2rem] border border-stone-200 bg-white p-7 sm:p-8"><p class="eyebrow">Xaridlar tarixi</p><h2 class="text-2xl font-black">Buyurtmalarim</h2><div class="mt-5">{order_rows}</div></section>'
        address_parts = []
        for address_row in addresses:
            badge = '<span class="rounded-full bg-lime-400 px-3 py-1 text-xs font-bold">Asosiy</span>' if address_row["is_default"] else ""
            full_address = ", ".join((address_row["region"], address_row["district"], address_row["street"]))
            address_parts.append(f'''<article class="rounded-2xl border border-stone-200 p-5"><div class="flex justify-between"><b>{html.escape(address_row['label'])}</b>{badge}</div><p class="mt-2 text-sm text-stone-600">{html.escape(address_row['recipient_name'])} · {html.escape(address_row['phone'])}<br>{html.escape(full_address)}</p><form action="/profil/manzillar/{address_row['id']}" method="post" class="mt-3"><input type="hidden" name="_token" value="{session['csrf']}"><input type="hidden" name="_method" value="DELETE"><button class="text-sm font-bold text-red-600">O‘chirish</button></form></article>''')
        address_rows = "".join(address_parts)
        addresses_html = f'''<section id="manzillar" class="scroll-mt-28 rounded-[2rem] border border-stone-200 bg-white p-7 sm:p-8"><p class="eyebrow">Yetkazish</p><h2 class="text-2xl font-black">Manzillarim</h2><div class="mt-5 grid gap-4">{address_rows or '<p class="text-stone-500">Saqlangan manzil yo‘q.</p>'}</div><form action="/profil/manzillar" method="post" class="mt-7 grid gap-4 rounded-2xl bg-stone-50 p-5 sm:grid-cols-2"><input type="hidden" name="_token" value="{session['csrf']}"><input name="label" required class="form-input" placeholder="Manzil nomi"><input name="recipient_name" value="{html.escape(user['name'])}" required class="form-input" placeholder="Qabul qiluvchi"><input name="phone" value="{html.escape(user['phone'])}" required class="form-input"><input name="region" required class="form-input" placeholder="Viloyat/shahar"><input name="district" required class="form-input" placeholder="Tuman"><input name="street" required class="form-input" placeholder="Ko‘cha, uy, xonadon"><label><input type="checkbox" name="is_default" value="1"> Asosiy manzil</label><button class="btn-primary">Manzilni saqlash</button></form></section>'''
        return orders_html, addresses_html

    def cart_markup(self, session):
        valid_keys = {entry["key"] for entry in cart_entries(session)}
        session["cart"] = {key: value for key, value in session.get("cart", {}).items() if str(key) in valid_keys}
        rows, subtotal = [], 0
        for entry in cart_entries(session):
            product, variant, quantity = entry["product"], entry["variant"], entry["quantity"]
            item_id = product["id"]
            line_total = product["price"] * quantity
            subtotal += line_total
            image = route_links(product["image"])
            rows.append(f'''<article class="cart-item grid gap-4 rounded-[2rem] border border-stone-200 bg-white p-4 sm:p-5" data-cart-item data-unit-price-tiyin="{product['price']}">
                <img src="{html.escape(image)}" alt="{html.escape(product['name'])}" class="h-32 w-full rounded-2xl object-cover sm:h-28">
                <div><p class="text-xs font-bold uppercase tracking-wider text-stone-400">HAOMARKET</p><h2 class="mt-1 text-lg font-black">{html.escape(product['name'])}</h2><p class="mt-1 text-xs text-stone-500">{html.escape(commerce.variant_label(variant)) if variant else 'Standart'}</p><p class="mt-3 font-black" data-line-total>{line_total // 100:,} so‘m</p></div>
                <div class="cart-item-actions flex items-center gap-2"><form action="/savat/{item_id}" method="post" data-cart-quantity-form><input type="hidden" name="_token" value="{session['csrf']}"><input type="hidden" name="_method" value="PATCH"><input type="hidden" name="variant_id" value="{variant['id'] if variant else ''}"><button type="button" data-quantity-decrease class="icon-button">−</button><input type="number" class="form-input w-16 text-center" name="quantity" value="{quantity}" min="1" max="20" data-cart-quantity><button type="button" data-quantity-increase class="icon-button">+</button><span class="sr-only" data-quantity-status></span></form>
                <form action="/savat/{item_id}" method="post"><input type="hidden" name="_token" value="{session['csrf']}"><input type="hidden" name="_method" value="DELETE"><input type="hidden" name="variant_id" value="{variant['id'] if variant else ''}"><button class="ml-2 text-sm font-bold text-red-600">O‘chirish</button></form></div>
                <input type="checkbox" checked class="sr-only" data-cart-select></article>''')
        formatted = f"{subtotal // 100:,}".replace(",", " ") + " so‘m"
        return f'''<main class="min-h-[65vh]"><section class="container-page py-12"><p class="eyebrow">Xaridingiz</p><h1 class="mt-3 text-4xl font-black tracking-tight sm:text-6xl">Savat</h1>
            <div class="mt-10 grid gap-8 lg:grid-cols-[1fr_360px]"><div class="space-y-4">{''.join(rows)}</div>
            <aside class="h-fit rounded-[2rem] bg-stone-950 p-7 text-white"><p class="eyebrow">Buyurtma</p><div class="mt-6 flex justify-between"><span>Tanlanganlar <b data-selected-count>({len(rows)} ta)</b></span><b data-selected-subtotal>{formatted}</b></div><div class="mt-5 flex justify-between border-t border-white/15 pt-5 text-xl"><span>Jami</span><b data-selected-total>{formatted}</b></div><form action="/rasmiylashtirish" method="get" class="mt-6"><button class="btn-primary w-full" data-checkout-submit><span data-checkout-label>Tanlanganlarni buyurtma qilish ({len(rows)})</span></button></form><p class="mt-3 text-center text-xs text-stone-400">Narxlar server tomonidan hisoblandi</p></aside></div>
        </section></main>'''

    def checkout_page(self, session, message="", status=200, values=None):
        user = self.current_user(session)
        if not user:
            return self.redirect("/kirish?next=/rasmiylashtirish")
        entries = cart_entries(session)
        if not entries:
            return self.redirect("/savat")
        values = values or {}
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            addresses = db.execute("SELECT * FROM addresses WHERE user_id=? ORDER BY is_default DESC,id DESC", (user["id"],)).fetchall()
        choice = values.get("address_choice", f"saved:{addresses[0]['id']}" if addresses else "new")
        values={**values,'address_choice':choice}
        with sqlite3.connect(DB) as db:
            db.row_factory=sqlite3.Row
            delivery_fields,delivery_quote=delivery.checkout_fields(db,user['id'],values,entries,session)
        options = []
        for address in addresses:
            key = f"saved:{address['id']}"
            label = " · ".join((address["label"], address["recipient_name"], address["region"], address["district"], address["street"]))
            options.append(f'<option value="{key}" {"selected" if choice == key else ""}>{html.escape(label)}</option>')
        options.append(f'<option value="new" {"selected" if choice == "new" else ""}>Yangi manzil</option>')
        rows = "".join(f'<li class="flex justify-between gap-4 py-3"><span>{html.escape(e["product"]["name"])} × {e["quantity"]}</span><b>{e["product"]["price"] * e["quantity"] // 100:,} so‘m</b></li>' for e in entries)
        total = sum(e["product"]["price"] * e["quantity"] for e in entries)
        alert = f'<p role="alert" class="my-5 rounded-2xl bg-red-50 p-4 text-red-700">{html.escape(message)}</p>' if message else ""
        name = html.escape(values.get("customer_name", user["name"]), quote=True)
        phone = html.escape(values.get("customer_phone", user["phone"]), quote=True)
        address_text = html.escape(values.get("shipping_address", ""))
        notes = html.escape(values.get("notes", ""))
        delivery_notice=admin_settings.public_text(DB,'delivery_notice')
        click_ready=bool(click_payments.hosted_config())
        click_selected=click_ready and values.get('payment_method')=='click'
        click_option=('<label><input type="radio" name="payment_method" value="click" '+('checked' if click_selected else '')+'> Click orqali to‘lash</label>') if click_ready else ''
        content = f'''<main class="container-page py-12"><div class="delivery-notice">{delivery_notice}</div><h1 class="text-4xl font-black">Rasmiylashtirish</h1>{alert}
        <form action="/rasmiylashtirish" method="post" class="mt-8 grid gap-8 lg:grid-cols-2">
        <input type="hidden" name="_token" value="{session['csrf']}">
        <section class="space-y-5 rounded-3xl bg-white p-6">
        <label class="block">Yetkazib berish manzili<select name="address_choice" required class="form-input mt-2">{''.join(options)}</select></label>
        <p class="text-sm text-stone-500">Saqlangan manzil tanlansa, undagi qabul qiluvchi va telefon ishlatiladi. Yangi manzil uchun quyidagi maydonlarni to‘ldiring.</p>
        <label class="block">Yangi manzil uchun qabul qiluvchi<input name="customer_name" value="{name}" maxlength="150" class="form-input mt-2" autocomplete="name"></label>
        <label class="block">Yangi manzil uchun telefon<input name="customer_phone" value="{phone}" maxlength="20" class="form-input mt-2" autocomplete="tel"></label>
        <label class="block">Yangi to‘liq manzil<textarea name="shipping_address" maxlength="1000" class="form-input mt-2" placeholder="Shahar, tuman, ko‘cha, uy va xonadon">{address_text}</textarea></label>
        <a href="/profil#manzillar" class="underline">Saqlangan manzillarni boshqarish</a>
        {delivery_fields}
        <label class="block">Izoh<textarea name="notes" maxlength="1000" class="form-input mt-2">{notes}</textarea></label>
        <fieldset><legend class="font-bold">To‘lov usuli</legend><label><input type="radio" name="payment_method" value="cash" {'' if click_selected else 'checked'} required> Yetkazilganda naqd to‘lash</label>{click_option}</fieldset>
        </section><aside class="h-fit rounded-3xl bg-white p-6"><h2 class="text-2xl font-black">Buyurtmangiz</h2><ul>{rows}</ul>
        <p>Mahsulotlar: {total // 100:,} so‘m</p>
        <p>Yetkazish: {str(delivery_quote['fee']//100)+' so‘m' if delivery_quote else 'Usulni tanlab summani yangilang'}</p>
        <p class="mt-5 text-xl font-black">Jami: <span data-checkout-total>{str(delivery_quote['total']//100)+' so‘m' if delivery_quote else 'Hali hisoblanmagan'}</span></p>
        <button name="checkout_action" value="confirm" class="btn-primary mt-6 w-full" {'' if delivery_quote else 'disabled'}>Buyurtmani tasdiqlash</button></aside></form></main>'''
        return self.send_html(self.page_shell("Rasmiylashtirish", content), session, status)

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_cookie()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def serve_static(self, head_only=False):
        path = unquote(urlparse(self.path).path)
        parts = path.split("/")
        if not path.startswith("/assets/") or any(part in (".", "..") or part.startswith(".") for part in parts if part) or "\\" in path or ":" in path:
            return self.send_error(404)
        asset_root = (ROOT / "assets").resolve()
        target = (ROOT / path.lstrip("/")).resolve()
        relative = Path(*parts[2:])
        images = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".ico", ".avif"}
        permitted = (
            relative.as_posix() in {"product-cards.css", "home-restored.css", "home-restored.js", "product-hero.js", "customer-restored.css", "marketplace.css", "admin-catalog.js", "gallery.js", "cart-session-fix.js", "original/app.css", "original/app.js", "photo-pending.svg", "icon.svg", "icon-192.png", "icon-512.png", "pwa.js"}
            or (relative.parts and relative.parts[0] in {"products", "market"} and target.suffix.lower() in images)
        )
        if not permitted or asset_root not in target.parents or not target.is_file():
            return self.send_error(404)
        data = target.read_bytes()
        self.send_response(200)
        # Windows MIME registry may omit modern image formats.
        mime={'.webp':'image/webp','.avif':'image/avif'}.get(target.suffix.lower())
        self.send_header("Content-Type", mime or mimetypes.guess_type(target)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache" if relative.as_posix()=="home-restored.js" else "public, max-age=86400")
        self.end_headers()
        if not head_only:
            self.wfile.write(data)

    def do_HEAD(self):
        # Never delegate HEAD to SimpleHTTPRequestHandler's filesystem access.
        if unquote(urlparse(self.path).path).startswith("/assets/"):
            return self.serve_static(head_only=True)
        self.send_error(405)

    def do_GET(self):
        try:
            return self.handle_get()
        except (ValueError,TypeError):
            return self.send_error(422, "So‘rov ma’lumotlari noto‘g‘ri")
        except sqlite3.OperationalError:
            return self.send_error(503, "Baza vaqtincha band")

    def handle_get(self):
        parsed = urlparse(self.path)
        public_files = {"/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"), "/sw.js": ("sw.js", "application/javascript"), "/offline.html": ("offline.html", "text/html; charset=utf-8")}
        if parsed.path in public_files:
            name, mime = public_files[parsed.path]
            data = (ROOT / name).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            return self.wfile.write(data)
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            return
        if unquote(parsed.path).startswith("/assets/"):
            return self.serve_static()
        session = self.session()
        if parsed.path == "/surat-manbalari":
            import photo_sources
            with sqlite3.connect(DB) as db:
                db.row_factory=sqlite3.Row
                content=photo_sources.render(photo_sources.entries(db))
            return self.send_html(self.page_shell("Surat manbalari",content),session)
        if parsed.path == "/sessiya-tokeni":
            return self.send_json(200, {"csrf": session["csrf"]})
        if parsed.path == "/emailni-tasdiqlash":
            token = parse_qs(parsed.query).get("token", [""])[-1]
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            now = int(time.time())
            with sqlite3.connect(DB) as db:
                row = db.execute("SELECT id,user_id FROM email_verification_tokens WHERE token_hash=? AND used_at IS NULL AND expires_at>?", (token_hash,now)).fetchone()
                if not row:
                    content = '<main class="container-page py-16"><section class="mx-auto max-w-lg rounded-[2rem] bg-white p-8"><h1 class="text-3xl font-black">Havola yaroqsiz</h1><p class="mt-3 text-stone-500">Tasdiqlash havolasi eskirgan yoki avval ishlatilgan.</p></section></main>'
                    return self.send_html(self.page_shell("Tasdiqlash xatosi", content), session, 400)
                db.execute("UPDATE users SET email_verified_at=? WHERE id=?", (now,row[1]))
                db.execute("UPDATE email_verification_tokens SET used_at=? WHERE user_id=? AND used_at IS NULL", (now,row[1]))
            with sqlite3.connect(DB) as db:
                db.row_factory = sqlite3.Row
                verified_user = db.execute("SELECT * FROM users WHERE id=?", (row[1],)).fetchone()
            if verified_user["status"] != "active":
                return self.send_error(403, "Hisob bloklangan")
            session["user_id"] = row[1]
            session["auth_stamp"] = auth_stamp(verified_user)
            self.rotate_session(session)
            return self.redirect("/profil?verified=1")
        if parsed.path == "/katalog":
            session["catalog_params"] = parse_qs(parsed.query)
        if parsed.path == "/kirish":
            requested_next = parse_qs(parsed.query).get("next", [""])[-1]
            if requested_next.startswith("/") and not requested_next.startswith("//"):
                session["next"] = requested_next
        if parsed.path in ("/admin/products", "/admin/users", "/admin/audit", "/admin/categories", "/admin/import", "/admin/reports", "/admin/settings", "/admin/delivery"):
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish?next=" + parsed.path)
            permission = {"/admin/products":"products.manage", "/admin/users":"users.manage", "/admin/audit":"audit.read", "/admin/categories":"categories.manage", "/admin/import":"products.manage", "/admin/reports":"reports.read", "/admin/settings":"users.manage", "/admin/delivery":"users.manage"}[parsed.path]
            if not has_permission(user, permission):
                return self.send_error(403, "Bu bo'lim uchun vakolat yo'q")
            return self.serve_staff_page(session, user, parsed.path)
        if parsed.path in ('/shartlar','/maxfiylik','/qaytarish','/sotuvchi','/kafolat'):
            key={'/shartlar':'terms','/maxfiylik':'privacy','/qaytarish':'returns','/sotuvchi':'seller_details','/kafolat':'warranty'}[parsed.path]
            text=admin_settings.public_text(DB,key)
            if not text:return self.send_error(404)
            return self.send_html(self.page_shell(admin_settings.FIELDS[key],'<main class="container-page py-12"><h1>'+admin_settings.FIELDS[key]+'</h1><div class="policy-text">'+text+'</div></main>'),session)
        if parsed.path == "/admin":
            return self.serve_admin(session)
        if parsed.path == "/sevimlilar":
            return self.serve_favorites(session)
        if parsed.path in PAGES:
            return self.serve_page(parsed.path, session)
        if parsed.path.startswith("/mahsulot/"):
            slug = parsed.path.removeprefix("/mahsulot/")
            product_id = re.search(r"-(\d+)$", slug)
            product = active_product(int(product_id.group(1))) if product_id else None
            if product:
                return self.serve_generated_product(session, product)
            return self.send_error(404, "Mahsulot topilmadi")
        if parsed.path == "/parolni-tiklash":
            return self.serve_simple_form(session, "Parolni tiklash", "Ro‘yxatdan o‘tgan emailingizni kiriting", "email")
        if parsed.path == "/parolni-yangilash":
            token = parse_qs(parsed.query).get("token", [""])[-1]
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            with sqlite3.connect(DB) as db:
                valid = db.execute("SELECT id FROM password_reset_tokens WHERE token_hash=? AND used_at IS NULL AND expires_at>?", (token_hash,int(time.time()))).fetchone()
            if not valid:
                return self.send_error(400, "Tiklash havolasi yaroqsiz yoki eskirgan")
            content = f'''<main class="container-page py-16"><section class="mx-auto max-w-lg rounded-[2rem] bg-white p-8"><h1 class="text-3xl font-black">Yangi parol</h1><form action="/parolni-yangilash" method="post" class="mt-6 space-y-4"><input type="hidden" name="_token" value="{session['csrf']}"><input type="hidden" name="reset_token" value="{html.escape(token)}"><input type="password" name="password" required minlength="8" class="form-input" placeholder="Yangi parol"><input type="password" name="password_confirmation" required class="form-input" placeholder="Parolni takrorlang"><button class="btn-primary w-full">Parolni yangilash</button></form></section></main>'''
            return self.send_html(self.page_shell("Yangi parol", content), session)
        if parsed.path.startswith("/buyurtma/"):
            if not self.current_user(session):
                return self.redirect("/kirish")
            return self.serve_order(session, parsed.path.rsplit("/", 1)[-1])
        self.send_error(404)

    def prepare_page(self, content, session):
        if urlparse(self.path).path in ('/', '/index.html'):
            return content  # home_restore owns the sanitized archived home shell only.
        if urlparse(self.path).path.startswith("/admin") or getattr(self,'staff_page',False):
            return content  # These server-rendered pages already use the staff shell.
        # Retain the functional main content, discard archived headers/footers and marketing.
        main = re.search(r"<main\b[^>]*>.*?</main>", content, re.S)
        title = re.search(r"<title>(.*?)</title>", content, re.S)
        content = main.group(0) if main else content
        content = re.sub(r'<div class="mt-6 grid grid-cols-3.*?</div>', '', content, flags=re.S)
        content = content.replace("tekshirilgan sotuvchidan, qulay qaytarish va xavfsiz buyurtma bilan.", "mahsulot varianti va miqdorini tanlang.")
        # Archived profile extras can contain commercial claims; show no unapproved terms.
        content = re.sub(r'<(?:span|p)[^>]*>[^<]*(?:Click|Payme|14 kun|Bepul yetkaz|bepul yetkaz|1[?-]3 (?:ish )?kun)[^<]*</(?:span|p)>', '', content, flags=re.I)
        with sqlite3.connect(DB) as db:
            images = [route_links(row[0] or "") for row in db.execute("SELECT image FROM catalog_products")]
        import presentation
        with sqlite3.connect(DB) as media_db:
            preview_paths={entry["path"] for entry in presentation.settings(media_db).get("media",{}).values()}
        def image_tag(match):
            tag = match.group(0)
            source = re.search(r'src="([^"]+)"', tag)
            if not source:
                return tag
            src = html.unescape(source.group(1))
            if src in preview_paths:
                return tag
            if src == '/assets/photo-pending.svg':
                return tag
            if src not in images:
                return tag
            shared = images.count(src) > 1 or src.startswith("/assets/market/")
            if shared:
                tag = '<img src="/assets/photo-pending.svg" alt="Mahsulot surati tasdiqlanmagan" loading="lazy">'
            return tag
        if urlparse(self.path).path != '/surat-manbalari':
            content = re.sub(r'<img\b[^>]*>', image_tag, content)
        shell = self.page_shell(html.unescape(title.group(1)) if title else "HAO Market", content)
        count = sum(e["quantity"] for e in cart_entries(session))
        shell = shell.replace('data-cart-count>0', f'data-cart-count>{count}')
        import home_restore
        shell=re.sub(r'<header class="market-header">.*?</header>',lambda _:home_restore.navigation(ROOT,count,urlparse(self.path).path),shell,flags=re.S)
        shell=shell.replace('<body>','<body class="customer-original">').replace('</head>','<link rel="stylesheet" href="/assets/customer-restored.css"><link rel="stylesheet" href="/assets/product-cards.css?v=4"></head>')
        script_version=hashlib.sha256((ROOT/'assets/original/app.js').read_bytes()).hexdigest()[:12]
        shell=shell.replace('src="/assets/original/app.js"','src="/assets/original/app.js?v='+script_version+'"')
        for asset in ('gallery.js','customer-restored.css'):
            version=hashlib.sha256((ROOT/'assets'/asset).read_bytes()).hexdigest()[:12]
            shell=shell.replace('/assets/'+asset+'"','/assets/'+asset+'?v='+version+'"')
        return shell

    def send_html(self, content, session, status=200):
        body = self.prepare_page(content, session).encode("utf-8")
        self.send_response(status); self.send_cookie(); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)

    def home_markup(self, session):
        with sqlite3.connect(DB) as db:
            db.row_factory=sqlite3.Row
            featured=storefront.featured(db)
        catalog=self.catalog_markup(session)
        intro='<div class="home-intro"><p class="eyebrow">HAO MARKET</p><h1>Kerakli mahsulot, aniq tanlov.</h1></div>'+featured
        return re.sub(r'<div class="catalog-hero\b.*?</div>',lambda _:intro,catalog,count=1,flags=re.S)

    def page_shell(self, title, content):
        policy_links=''.join(f'<a href="{url}">{admin_settings.FIELDS[key]}</a>' for url,key in (('/shartlar','terms'),('/maxfiylik','privacy'),('/qaytarish','returns'),('/sotuvchi','seller_details'),('/kafolat','warranty')) if admin_settings.public_text(DB,key))
        catalog_page = urlparse(self.path).path in ("/", "/index.html", "/katalog")
        nav_class = "market-nav"
        header_search = '<form action="/katalog" class="market-search" role="search"><input name="q" aria-label="Mahsulot qidirish" placeholder="Mahsulot qidirish"><button>Qidirish</button></form>'
        return f'''<!doctype html><html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#17251c"><title>{html.escape(title)}</title><link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/original/app.css"><link rel="stylesheet" href="/assets/marketplace.css"><script type="module" src="/assets/original/app.js"></script><script src="/assets/cart-session-fix.js" defer></script><script src="/assets/pwa.js" defer></script><script src="/assets/gallery.js" defer></script></head><body><a class="skip-link" href="#main-content">Asosiy qismga o‘tish</a><header class="market-header"><div class="container-page"><div class="{nav_class}"><a href="/" class="market-logo"><span>HAO</span>Market</a>{header_search}<nav aria-label="Asosiy navigatsiya"><a href="/katalog">{storefront.icon("catalog")}Katalog</a><a href="/sevimlilar">{storefront.icon("favorite")}Sevimlilar</a><a href="/profil">{storefront.icon("profile")}Kabinet</a><a href="/savat" data-cart-link>{storefront.icon("cart")}Savat <span data-cart-count>0</span></a></nav></div></div></header><div id="main-content">{content}</div><footer class="site-footer container-page">HAO Market {policy_links}<a href="/surat-manbalari">Surat manbalari</a><a href="/katalog">Katalog</a><a href="/profil">Kabinet</a></footer><div role="status" aria-live="polite" data-cart-toast class="cart-toast opacity-0 pointer-events-none"><span data-cart-toast-message></span></div></body></html>'''

    def serve_favorites(self, session):
        user = self.current_user(session)
        if not user:
            return self.redirect("/kirish?next=/sevimlilar")
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            rows = [commerce.public_product(db,row) for row in db.execute("SELECT p.* FROM favorites f JOIN catalog_products p ON p.id=f.product_id WHERE f.user_id=? AND p.active=1 ORDER BY f.created_at DESC", (user["id"],)).fetchall()]
            import presentation
            rows = presentation.visible(db, rows)
        cards = "".join(f'''<article class="rounded-[2rem] bg-white p-4 shadow-sm"><a href="/mahsulot/{html.escape(p['slug'])}-{p['id']}"><img src="{html.escape(route_links(p['image'] or '/assets/products/demo/hao-0001.webp'))}" class="aspect-square w-full rounded-2xl object-cover"><h2 class="mt-4 text-lg font-black">{html.escape(p['name'])}</h2><p class="text-sm text-stone-500">{html.escape(p['category'])}</p><b class="mt-3 block">{p['price']//100:,} so‘m</b></a><form action="/sevimlilar/{p['id']}" method="post" class="mt-4"><input type="hidden" name="_token" value="{session['csrf']}"><input type="hidden" name="next" value="/sevimlilar"><button class="btn-secondary w-full">Olib tashlash</button></form></article>''' for p in rows)
        if not cards:
            cards = '<div class="col-span-full rounded-[2rem] border border-dashed border-stone-300 bg-white p-14 text-center"><h2 class="text-2xl font-black">Sevimlilar ro‘yxati bo‘sh</h2><p class="mt-2 text-stone-500">Yoqtirgan mahsulotlaringizni yurakcha orqali saqlang.</p><a href="/katalog" class="btn-primary mt-6">Katalogni ochish</a></div>'
        return self.send_html(self.page_shell("Sevimlilar", f'''<main class="container-page py-12"><p class="eyebrow">Shaxsiy tanlov</p><h1 class="text-4xl font-black sm:text-6xl">Sevimlilar</h1><div class="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">{cards}</div></main>'''), session)

    def serve_generated_product(self, session, product):
        import presentation
        image = route_links(product["image"])
        user = self.current_user(session)
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            reviews = db.execute("SELECT r.*,u.name FROM product_reviews r JOIN users u ON u.id=r.user_id WHERE r.product_id=? ORDER BY r.created_at DESC", (product["id"],)).fetchall()
            summary = db.execute("SELECT ROUND(AVG(rating),1),COUNT(*) FROM product_reviews WHERE product_id=?", (product["id"],)).fetchone()
            favorite = bool(user and db.execute("SELECT 1 FROM favorites WHERE user_id=? AND product_id=?", (user["id"],product["id"])).fetchone())
            purchased = bool(user and db.execute("SELECT 1 FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE o.user_id=? AND oi.product_id=? AND o.status='delivered'", (user["id"],product["id"])).fetchone())
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            variants = db.execute("SELECT * FROM product_variants WHERE product_id=? AND active=1 ORDER BY id", (product["id"],)).fetchall()
            gallery=db.execute('SELECT path FROM product_images WHERE product_id=? AND confirmed=1 ORDER BY position,id',(product['id'],)).fetchall()
            if product.get('demo_preview'):gallery=[(r['path'],) for r in presentation.preview_images(db,product['id'])]
        options = ''.join(f'<option value="{v["id"]}" {"disabled" if v["stock"] <= v["reserved"] else ""}>{html.escape(commerce.variant_label(v))} — {commerce.price_for(product,v)//100:,} so‘m · {max(0,v["stock"]-v["reserved"])} {html.escape(product.get("unit","dona"))}</option>' for v in variants)
        variant_picker = f'<label>Variant<select name="variant_id" required class="form-input"><option value="" selected disabled>Variantni tanlang</option>{options}</select></label>'
        review_list = "".join(f'<article class="rounded-2xl bg-stone-50 p-5"><div class="flex justify-between"><b>{html.escape(r["name"])}</b><span class="text-amber-500">{"★"*r["rating"]}</span></div><p class="mt-2 text-stone-600">{html.escape(r["body"])}</p></article>' for r in reviews) or '<p class="text-stone-500">Hozircha sharh yo‘q.</p>'
        review_form = f'<form action="/mahsulot/{product["id"]}/sharh" method="post" class="mt-6 grid gap-3 rounded-2xl bg-stone-50 p-5"><input type="hidden" name="_token" value="{session["csrf"]}"><select name="rating" class="form-input"><option value="5">5 — A’lo</option><option value="4">4 — Yaxshi</option><option value="3">3 — Qoniqarli</option><option value="2">2 — Yomon</option><option value="1">1 — Juda yomon</option></select><textarea name="body" minlength="10" maxlength="1000" required class="form-input" placeholder="Fikringiz"></textarea><button class="btn-primary">Sharhni saqlash</button></form>' if purchased else '<p class="mt-5 rounded-2xl bg-lime-50 p-4 text-sm">Sharh qoldirish uchun mahsulot yetkazilgan bo‘lishi kerak.</p>'
        favorite_control = f'<form action="/sevimlilar/{product["id"]}" method="post" class="mt-3"><input type="hidden" name="_token" value="{session["csrf"]}"><input type="hidden" name="next" value="/mahsulot/{html.escape(product["slug"])}-{product["id"]}"><button class="btn-secondary w-full">{"♥ Sevimlilardan olib tashlash" if favorite else "♡ Sevimlilarga qo‘shish"}</button></form>' if user else '<a href="/kirish" class="btn-secondary mt-3 w-full">♡ Sevimlilarga qo‘shish</a>'
        gallery_html=storefront.gallery([row[0] for row in gallery if presentation.image_exists(row[0])] or ([product['image']] if product.get('presentation_image') else []),product['name'])
        with sqlite3.connect(DB) as db:
            labels={f['key']:f['label']+(' ('+f['unit']+')' if f.get('unit') else '') for f in commerce.fields_for(db,product.get('category_id'),'product')}
        props=json.loads(product.get('attributes_json','{}'))
        basics={'Birlik':product.get('unit','dona')}
        if not any(k in props for k in ('brand','brend')):basics['Brend']=product.get('brand','')
        specs='<dl class="product-specs">'+''.join('<dt>'+html.escape(k)+'</dt><dd>'+html.escape(str(v))+'</dd>' for k,v in {**basics,**{labels.get(k,k):v for k,v in props.items()}}.items() if v)+'</dl>'
        rating_html=f'<p class="mt-3 text-amber-500">★ {summary[0]} · {summary[1]} ta sharh</p>' if summary[1] else ''
        content = f'''<main class="container-page py-12"><div class="mb-7 text-sm text-stone-500"><a href="/katalog">Katalog</a> / {html.escape(product['category'])}</div><section class="grid gap-10 lg:grid-cols-2">{gallery_html}<div class="py-3"><p class="eyebrow">{html.escape(product['category'])} · HAOMARKET</p><h1 class="mt-4 text-4xl font-black tracking-tight sm:text-6xl">{html.escape(product['name'])}</h1>{rating_html}<div class="mt-5 text-2xl font-black">{product['price']//100:,} so‘m</div><p class="mt-7 leading-7 text-stone-600">{html.escape(product.get("description") or "Mahsulot varianti va miqdorini tanlang.")}</p>{specs}<form action="/savat/{product['id']}" method="post" class="mt-8 space-y-5" data-cart-add-form><input type="hidden" name="_token" value="{session['csrf']}">{variant_picker}<label class="block text-sm font-bold">Miqdor<input type="number" name="quantity" value="1" min="1" max="20" class="form-input mt-2 w-24"></label><button class="btn-primary w-full" data-cart-add-submit><span data-button-label>Savatga qo‘shish</span></button><button type="submit" formaction="/tezkor-xarid/{product['id']}" class="btn-secondary w-full" data-buy-now>Hozir sotib olish</button></form>{favorite_control}</div></section><section class="mt-14 rounded-[2rem] bg-white p-7"><h2 class="text-3xl font-black">Xaridorlar sharhlari</h2><div class="mt-6 grid gap-4">{review_list}</div>{review_form}</section></main><div data-cart-toast class="pointer-events-none fixed bottom-7 left-1/2 z-[80] -translate-x-1/2 translate-y-5 rounded-full bg-stone-950 px-5 py-3 text-sm font-bold text-white opacity-0"><span data-cart-toast-message>Mahsulot savatga qo‘shildi</span></div>'''
        return self.send_html(self.page_shell(product["name"], content), session)

    def serve_simple_form(self, session, title, description, field):
        content = f'''<main class="container-page py-16"><section class="mx-auto max-w-lg rounded-[2rem] border border-stone-200 bg-white p-8"><p class="eyebrow">Hisob xavfsizligi</p><h1 class="text-3xl font-black">{html.escape(title)}</h1><p class="mt-3 text-stone-500">{html.escape(description)}</p><form action="/parolni-tiklash" method="post" class="mt-7 space-y-4"><input type="hidden" name="_token" value="{session['csrf']}"><input type="email" name="{field}" required class="form-input" placeholder="Email"><button class="btn-primary w-full">Tiklash havolasini yuborish</button></form></section></main>'''
        return self.send_html(self.page_shell(title, content), session)

    def serve_order(self, session, order_id):
        user = self.current_user(session)
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            order = db.execute("SELECT * FROM orders WHERE number=?", (order_id,)).fetchone()
            if not order or (not has_permission(user, "orders.read") and order["user_id"] != user["id"]):
                return self.send_error(404, "Buyurtma topilmadi")
            if user['role']=='warehouse' and not db.execute('SELECT 1 FROM warehouse_tasks WHERE order_id=? AND assigned_to=?',(order['id'],user['id'])).fetchone():
                return self.send_error(404, "Buyurtma topilmadi")
            items = db.execute("SELECT * FROM order_items WHERE order_id=?", (order["id"],)).fetchall()
            history = db.execute("SELECT * FROM order_status_history WHERE order_id=? ORDER BY created_at DESC,id DESC", (order["id"],)).fetchall()
            payment = db.execute("SELECT * FROM payments WHERE order_id=? ORDER BY id DESC LIMIT 1", (order["id"],)).fetchone()
            refunded_amount=db.execute("SELECT COALESCE(SUM(amount),0) FROM payment_events WHERE payment_id=? AND new_status='refunded'",(payment['id'],)).fetchone()[0] if payment else 0
        payment_display=status_label(payment['status'] if payment else 'pending')
        refund_summary=''
        if payment and refunded_amount:
            if 0<refunded_amount<payment['amount']:payment_display='Qisman pul qaytarilgan'
            refund_summary=f'<p data-refund-summary>Qaytarilgan pul: {refunded_amount//100:,} so‘m. Qaytarilmagan to‘lov: {(payment["amount"]-refunded_amount)//100:,} so‘m.</p>'
        item_html = "".join(f'<div class="flex justify-between border-t border-stone-100 py-4"><span><b>{html.escape(i["product_name"])}</b><small class="block text-stone-500">{html.escape(i['variant_label'] or ((i['size'] or '')+' / '+(i['color'] or '')))} · {i["quantity"]} dona</small></span><b>{i["unit_price"]*i["quantity"]//100:,} so‘m</b></div>' for i in items)
        history_html = "".join(f'<div class="border-l-2 border-lime-400 py-2 pl-5"><b>{html.escape(STATUS_LABELS.get(h["new_status"],h["new_status"]))}</b><p class="text-xs text-stone-500">{time.strftime("%d.%m.%Y %H:%M",time.localtime(h["created_at"]))}</p></div>' for h in history)
        payment_test = ""
        if payment and payment['provider']!='click' and payment["status"] == "pending" and os.environ.get("HAO_PAYMENT_MODE") == "test":
            payment_test = f'<form action="/tolov/{html.escape(order["number"])}/tasdiqlash" method="post" class="mt-4"><input type="hidden" name="_token" value="{session["csrf"]}"><button class="btn-primary w-full">Test to‘lovni tasdiqlash</button></form>'
        cancel_button = f'<form action="/buyurtma/{html.escape(order["number"])}/bekor-qilish" method="post" class="mt-3"><input type="hidden" name="_token" value="{session["csrf"]}"><button class="btn-secondary w-full" onclick="return confirm(\'Buyurtmani bekor qilasizmi?\')">Buyurtmani bekor qilish</button></form>' if user["role"] == "customer" and order["status"] in ("new", "confirmed") else ""
        if (payment and payment['provider']=='click' and payment['status']=='pending'
                and order['user_id']==user['id'] and click_payments.hosted_config()
                and order['reserve_expires_at'] and order['reserve_expires_at']>int(time.time())
                and order['status'] in ('new','confirmed','warehouse')):
            payment_test+=f'<form action="/tolov/{html.escape(order["number"])}/click" method="post"><input type="hidden" name="_token" value="{session["csrf"]}"><button class="btn-primary">Click to‘loviga o‘tish</button></form><p>To‘lov tasdig‘i Click javobidan keyin yangilanadi.</p>'
        content = f'''<main class="container-page py-14"><p class="eyebrow">Buyurtma tafsiloti</p><h1 class="text-4xl font-black">Buyurtma #{html.escape(order['number'])}</h1><section class="mt-8 grid gap-6 lg:grid-cols-[1fr_340px]"><div class="space-y-6"><div class="rounded-[2rem] border border-stone-200 bg-white p-7"><h2 class="text-xl font-black">Mahsulotlar</h2>{item_html}</div><div class="rounded-[2rem] border border-stone-200 bg-white p-7"><h2 class="text-xl font-black">Holat tarixi</h2><div class="mt-4 space-y-2">{history_html}</div></div></div><aside class="rounded-[2rem] bg-stone-950 p-7 text-white"><p class="text-sm text-stone-400">Jami</p><b class="text-3xl">{order['total']//100:,} so‘m</b><p class="mt-5 text-sm text-stone-400">To‘lov</p><p>{provider_label(payment['provider'] if payment else 'cash')} · {payment_display}</p>{refund_summary}<p>Fiskal chek: sozlash talab etiladi.</p>{payment_test}{cancel_button}<p class="mt-5 text-sm text-stone-400">Manzil</p><p>{html.escape(order['address_text'] or '')}</p><a href="/profil#buyurtmalar" class="btn-primary mt-6 w-full">Profilga qaytish</a></aside></section></main>'''
        controls=f'<p class="admin-card">Joriy holat: {html.escape(STATUS_LABELS.get(order["status"],order["status"]))}</p>'
        def payment_form(action,label):
            return f'<form class="admin-card admin-actions" action="{action}" method="post"><input type="hidden" name="_token" value="{session["csrf"]}"><input type="hidden" name="key" value="{secrets.token_urlsafe(24)}"><label>Pul qabul/qaytarish dalili<input name="reason" required maxlength="500" class="form-input"></label><button class="btn-primary">{label}</button></form>'
        if has_permission(user,'orders.manage') and payment and payment['provider']=='cash':
            if payment['status']=='cash_on_delivery' and order['status']=='delivered':
                controls+=payment_form(f'/admin/orders/{order["id"]}/cash','Naqd pul olinganini tasdiqlash')
            if payment['status']=='refund_pending' and order['status']=='cancelled':
                controls+=payment_form(f'/admin/payments/{payment["id"]}/refund','Bekor buyurtma puli qaytarilganini qayd etish')
        with sqlite3.connect(DB) as db:
            db.row_factory=sqlite3.Row
            for item in items:
                returned=db.execute('SELECT COALESCE(SUM(quantity),0) FROM returns WHERE order_item_id=?',(item['id'],)).fetchone()[0]
                controls+=f'<p>{html.escape(item["product_name"])}: qaytarilgan {returned} / {item["quantity"]}</p>'
                if has_permission(user,'warehouse.manage') and order['status'] in ('shipped','delivered') and returned<item['quantity']:
                    controls+=f'<form class="admin-card admin-actions" action="/admin/items/{item["id"]}/return" method="post"><input type="hidden" name="_token" value="{session["csrf"]}"><input type="hidden" name="key" value="{secrets.token_urlsafe(24)}"><label>Qaytarilgan dona<input type="number" name="quantity" min="1" max="{item["quantity"]-returned}" required class="form-input"></label><label>Sifat qarori<select name="restock" class="form-input"><option value="1">Sotuvga qaytarish</option><option value="0">Sotuvga yaroqsiz / karantin</option></select></label><label>Sabab<input name="reason" required maxlength="500" class="form-input"></label><button class="btn-primary">Qaytarishni qayd etish</button></form>'
                if has_permission(user,'orders.manage') and payment and payment['provider']=='cash' and payment['status']=='paid':
                    for r in db.execute("SELECT id,quantity FROM returns WHERE order_item_id=? AND NOT EXISTS(SELECT 1 FROM payment_events pe WHERE pe.payment_id=? AND pe.new_status='refunded' AND pe.reference='return:'||returns.id)",(item['id'],payment['id'])):
                        controls+=payment_form(f'/admin/returns/{r["id"]}/refund',f'{r["quantity"]} dona uchun naqd pul qaytarilganini qayd etish')
            controls+='<h2>To‘lov tarixi</h2>'
            for event in db.execute('SELECT pe.* FROM payment_events pe JOIN payments p ON p.id=pe.payment_id WHERE p.order_id=? ORDER BY pe.id',(order['id'],)):
                controls+=f'<p>{html.escape(status_label(event["new_status"]))} · {event["amount"]//100:,} so‘m · {time.strftime("%Y-%m-%d %H:%M",time.localtime(event["created_at"]))}</p>'
        if has_permission(user,'orders.read'):
                from admin_workflow import packing_list
                controls=packing_list(db,order)+controls
        content=content.replace('</main>',delivery.order_summary(order)+controls+'</main>')
        if has_permission(user,'orders.read'):
            content=content.replace('class="container-page py-14"','class="container-page admin-main"')
            return self.send_html(self.admin_shell('Buyurtma',content,user,session),session)
        return self.send_html(self.page_shell("Buyurtma", content), session)

    def serve_admin(self, session):
        user = self.current_user(session)
        if not user:
            return self.redirect("/kirish?next=/admin")
        if user["role"] == "seller":
            return self.serve_seller(session, user)
        if user["role"] == "product_admin":
            return self.redirect("/admin/categories")
        view = parse_qs(urlparse(self.path).query).get("view", [""])[-1]
        if user["role"] == "superadmin" and view not in ("operator", "warehouse"):
            return self.serve_staff_page(session, user, "/admin")
        if user["role"] not in ("operator", "warehouse", "superadmin"):
            return self.send_error(403, "Bu bo‘lim uchun ruxsat yo‘q")
        return workflow(self, session, user, DB, allowed_order_actions, STATUS_LABELS)
    def admin_shell(self, title, content, user, session):
        self.staff_page=True
        path=urlparse(self.path).path
        current=admin_query(self).get("view", "")
        links=[("/admin/delivery","Yetkazish","users.manage"),("/admin/settings","Tizim matnlari","users.manage"),("/admin/reports","Hisobotlar","reports.read"),("/admin/categories","Kategoriyalar","categories.manage"),("/admin/products","Mahsulotlar","products.manage"),("/admin/users","Hisoblar","users.manage"),("/admin/audit","Amallar tarixi","audit.read"),("/admin?view=operator","Buyurtmalar","orders.manage"),("/admin?view=warehouse","Ombor","warehouse.manage")]
        nav=''.join(f'<a href="{url}" {"aria-current=page" if (url==path or url.endswith("="+current) and current) else ""}>{label}</a>' for url,label,permission in links if has_permission(user,permission))
        role_name={'product_admin':'Admin · Kategoriyalar','operator':'Operator · Mahsulotlar va buyurtmalar','warehouse':'Omborchi','superadmin':'Superadmin · Nazorat'}.get(user['role'],'Boshqaruv')
        header=f'<header class="admin-header"><div class="container-page"><a class="market-logo" href="/admin">HAO Market · Boshqaruv</a><p>{role_name}</p><nav aria-label="Admin bo‘limlari">{nav}</nav><div class="admin-session"><a href="/">Katalogni ochish</a><form method="post" action="/chiqish"><input type="hidden" name="_token" value="{session["csrf"]}"><button class="btn-secondary">Chiqish</button></form></div></div></header>'
        page=self.page_shell(title,content)
        for asset in ('marketplace.css','admin-catalog.js'):
            version=hashlib.sha256((ROOT/'assets'/asset).read_bytes()).hexdigest()[:12]
            page=page.replace('/assets/'+asset+'"','/assets/'+asset+'?v='+version+'"')
        return re.sub(r'<header class="market-header">.*?</header>',lambda _:header,page,flags=re.S)

    def serve_staff_page(self, session, user, path):
        if path=="/admin/delivery":
            return delivery.page(self,session,user,DB)
        if path=="/admin/settings":
            return admin_settings.page(self,session,user,DB)
        if path=='/admin/reports':
            return admin_reports.page(self,session,user,DB,has_permission(user,'orders.manage'),STATUS_LABELS)
        if path in ("/admin/products","/admin/categories","/admin/import"):
            return admin_catalog.page(self,session,user,path,DB)
        links = [("/admin/products", "Mahsulotlar", "products.manage"), ("/admin/users", "Hisoblar va vakolatlar", "users.manage"),
                 ("/admin/audit", "Amallar tarixi", "audit.read"), ("/admin?view=operator", "Buyurtmalar", "orders.manage"),
                 ("/admin?view=warehouse", "Ombor", "warehouse.manage")]
        nav = ' · '.join(f'<a href="{url}">{label}</a>' for url,label,permission in links if has_permission(user, permission))
        token = f'<input type="hidden" name="_token" value="{session["csrf"]}">'
        def field(name, label, value="", kind="text", required=True):
            return f'<label>{label}<input class="form-input" name="{name}" type="{kind}" value="{html.escape(str(value),quote=True)}" {"required" if required else ""}></label>'
        content = '<main class="container-page admin-main"><h1>Boshqaruv paneli</h1>'
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            if path == "/admin/users":
                roles = ''.join(f'<option>{role}</option>' for role in STAFF_ROLES)
                content += f'<h2>Admin hisobini yaratish</h2><form action="/admin/users" method="post" class="grid gap-3">{token}'
                content += field("name", "Ism") + field("email", "Email", kind="email") + field("phone", "Telefon") + field("password", "Boshlang‘ich parol", kind="password")
                content += f'<label>Rol<select class="form-input" name="role">{roles}</select></label>' + field("reason", "Sabab") + '<button class="btn-primary">Hisob yaratish</button></form>'
                content += '<p>Ichki hisobni yaratishda administrator hisob egasining shaxsini va aloqa ma’lumotlarini tekshiradi. Oddiy registratsiya admin rolini bermaydi.</p><h2>Hisoblar</h2>'
                params=admin_query(self);q=params.get('q','')[:100];role_filter=params.get('role','')
                where=' WHERE (name LIKE ? OR email LIKE ?)';args=['%'+q+'%']*2
                if role_filter in ROLE_PERMISSIONS:where+=' AND role=?';args.append(role_filter)
                count=db.execute('SELECT COUNT(*) FROM users'+where,args).fetchone()[0];offset,pager=pagination(params,count)
                options='<option value="">Barchasi</option>'+''.join(f'<option {"selected" if r==role_filter else ""}>{r}</option>' for r in ROLE_PERMISSIONS)
                content+=f'<form class="admin-filters">{field("q","Qidirish",q,required=False)}<label>Rol<select class="form-input" name="role">{options}</select></label><button class="btn-primary">Qidirish</button></form>'+pager
                for account in db.execute("SELECT id,name,email,role,status FROM users"+where+" ORDER BY id LIMIT 20 OFFSET ?",[*args,offset]):
                    options = ''.join(f'<option value="{r}" {"selected" if r==account["role"] else ""}>{r}</option>' for r in ROLE_PERMISSIONS if r != "seller" or account["role"] == "seller")
                    statuses = ''.join(f'<option {"selected" if s==account["status"] else ""}>{s}</option>' for s in ("active", "blocked"))
                    content += f'<section class="mt-6"><h3>#{account["id"]} {html.escape(account["name"])}</h3><p>{html.escape(account["email"])}</p><form method="post" action="/admin/users/{account["id"]}" class="grid gap-3">{token}<label>Rol<select name="role" class="form-input">{options}</select></label><label>Holat<select name="status" class="form-input">{statuses}</select></label>{field("reason","Sabab")}<button class="btn-primary">Vakolatni saqlash</button></form></section>'
            elif path == "/admin/audit":
                params=admin_query(self);q=params.get('q','')[:100];actor=params.get('actor','')
                where=' WHERE (action LIKE ? OR entity LIKE ? OR entity_id=?)';args=['%'+q+'%','%'+q+'%',q]
                if actor.isdigit():where+=' AND actor_id=?';args.append(int(actor))
                count=db.execute('SELECT COUNT(*) FROM admin_audit'+where,args).fetchone()[0];offset,pager=pagination(params,count)
                content+='<h2>Amallar tarixi</h2>'+f'<form class="admin-filters">{field("q","Amal / obyekt / ID",q,required=False)}{field("actor","Masul ID",actor,"number",False)}<button class="btn-primary">Qidirish</button></form>'+pager
                if params.get('format')=='csv':
                    import csv,io
                    output=io.StringIO(newline='');writer=csv.writer(output)
                    writer.writerow(('id','actor_id','action','entity','entity_id','before_json','after_json','reason','created_at'))
                    for entry in db.execute("SELECT * FROM admin_audit"+where+" ORDER BY id DESC LIMIT 20 OFFSET ?",[*args,offset]):
                        values=[entry[key] for key in ('id','actor_id','action','entity','entity_id','before_json','after_json','reason','created_at')]
                        writer.writerow(["'"+str(value) if str(value).startswith(('=','+','-','@','\t','\r')) else value for value in values])
                    body=output.getvalue().encode('utf-8-sig')
                    self.send_response(200);self.send_cookie();self.send_header('Content-Type','text/csv; charset=utf-8');self.send_header('Content-Disposition','attachment; filename="audit-page.csv"');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
                    return
                content+='<a class="btn-secondary" href="?'+html.escape(urlencode({**params,'format':'csv'}),quote=True)+'">Shu sahifani CSV olish (20 yozuvgacha)</a>'
                if not count:content+='<p class="admin-empty">Yozuv topilmadi.</p>'
                for entry in db.execute("SELECT * FROM admin_audit"+where+" ORDER BY id DESC LIMIT 20 OFFSET ?",[*args,offset]):
                    content += f'<article class="mt-6"><h3>#{entry["id"]} {html.escape(entry["action"])}</h3><p>Mas’ul ID: {entry["actor_id"]}; {time.strftime("%Y-%m-%d %H:%M:%S",time.localtime(entry["created_at"]))}; {html.escape(entry["entity"])} #{html.escape(entry["entity_id"])}</p><p>{html.escape(entry["reason"])}</p><pre style="white-space:pre-wrap;overflow-wrap:anywhere">Oldin: {html.escape(entry["before_json"])}\nKeyin: {html.escape(entry["after_json"])}</pre></article>'
            else:
                content += '<p>Kerakli boshqaruv bo‘limini tanlang. To‘lov holati yetkazish holatidan alohida yuritiladi.</p>'
        return self.send_html(self.admin_shell("Boshqaruv paneli", content+'</main>',user,session), session)

    def save_staff_user(self, session, form, target_id=None):
        user = self.current_user(session)
        reason = form.get("reason", "").strip()
        with sqlite3.connect(DB) as db:
            db.execute("BEGIN IMMEDIATE")
            require_permission(db, user, "users.manage")
            if not reason or len(reason) > 500:
                return self.send_error(422, "Sabab majburiy (500 belgigacha)")
            role, status = form.get("role", ""), form.get("status", "active")
            if target_id is None:
                name,email,phone,password = (form.get(k, "").strip() if k!="password" else form.get(k, "") for k in ("name","email","phone","password"))
                if role not in STAFF_ROLES or not 2 <= len(name) <= 100 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email) or len(email)>254 or not re.fullmatch(r"\+998\d{9}",phone) or not 12<=len(password)<=128 or not re.search(r"[A-Za-z]",password) or not re.search(r"\d",password):
                    return self.send_error(422, "Hisob ma’lumotlari yoki parol noto‘g‘ri (kamida 12 belgi, harf va raqam)")
                digest,salt = password_hash(password)
                now = int(time.time())
                target_id = db.execute("INSERT INTO users(name,email,phone,password_hash,salt,created_at,email_verified_at,role) VALUES(?,?,?,?,?,?,?,?)",(name,email.lower(),phone,digest,salt,now,now,role)).lastrowid
                record_audit(db,user["id"],"user.create","user",target_id,None,{"role":role,"status":"active"},reason)
            else:
                before = db.execute("SELECT role,status,email_verified_at FROM users WHERE id=?",(target_id,)).fetchone()
                if not before:
                    return self.send_error(404, "Hisob topilmadi")
                if role not in ROLE_PERMISSIONS or (role=="seller" and before["role"]!="seller") or status not in ("active","blocked"):
                    return self.send_error(422, "Rol yoki holat noto‘g‘ri")
                if role in STAFF_ROLES and not before["email_verified_at"]:
                    return self.send_error(409, "Avval hisob emailini tasdiqlash kerak")
                if before["role"]=="superadmin" and before["status"]=="active" and (role!="superadmin" or status!="active"):
                    if db.execute("SELECT COUNT(*) FROM users WHERE role='superadmin' AND status='active' AND email_verified_at IS NOT NULL").fetchone()[0]<=1:
                        return self.send_error(409, "Oxirgi faol superadminni o‘zgartirib bo‘lmaydi")
                db.execute("UPDATE users SET role=?,status=? WHERE id=?",(role,status,target_id))
                record_audit(db,user["id"],"user.access","user",target_id,{k:before[k] for k in ("role","status")},{"role":role,"status":status},reason)
        invalidate_sessions(target_id)
        return self.redirect("/admin/users")

    def save_admin_product(self, session, form, product_id=None):
        user = self.current_user(session)
        if form.get('unified')=='1':
            import product_editor
            return product_editor.save(self,session,user,form,product_id,DB,require_permission,record_audit,sync_catalog_products)
        with sqlite3.connect(DB) as db:
            db.execute("BEGIN IMMEDIATE")
            require_permission(db, user, "products.manage")
            before = db.execute("SELECT * FROM catalog_products WHERE id=?",(product_id,)).fetchone() if product_id else None
            if product_id and not before:
                return self.send_error(404, "Mahsulot topilmadi")
            if form.get("_method", "POST") not in ("POST","PATCH") or any(k in form for k in ("stock","reserved","seller_id","image")):
                return self.send_error(422, "Qoldiq, surat yoki o‘chirish bu formada qo‘llanmaydi")
            fields = ("name","category","description","source","price","active")
            old = {k:before[k] for k in fields} if before else None
            values = {k:form.get(k, before[k] if before else "").strip() for k in fields[:4]}
            reason = form.get("reason", "").strip() or 'Mahsulot kartochkasini saqlash'
            cid=int(form['category_id']) if form.get('category_id','').isdigit() else (before['category_id'] if before else None)
            if not before and not cid:raise ValueError('Admin tayyorlagan faol kategoriyani tanlang')
            cat=db.execute('SELECT * FROM categories WHERE id=? AND active=1',(cid,)).fetchone() if cid else None
            if cid and not cat:raise ValueError('Faol kategoriya topilmadi')
            if cat:values['category']=cat['name']
            brand=form.get('brand',before['brand'] if before else '').strip()
            unit=form.get('unit',before['unit'] if before else 'dona').strip()
            if len(brand)>100 or not 1<=len(unit)<=40:raise ValueError('Brend yoki birlik noto‘g‘ri')
            commerce.ensure_category_change(db,before,cid)
            submitted={k[5:]:v for k,v in form.items() if k.startswith('attr:')}
            props=commerce.attributes(db,cid,'product',submitted if submitted or 'category_id' in form else json.loads(before['attributes_json']) if before else {})
            properties=json.loads(props)
            if 'brend' in properties or 'brand' in properties:brand=properties.get('brend',properties.get('brand',''))
            if form.get('publish')=='1':
                from catalog_wizard import readiness
                if not before:raise ValueError('Avval qoralamani saqlang')
                problems=readiness(db,before)
                if problems:raise ValueError(' '.join(problems))
            try:
                values["price"] = int(form.get("price", str(before["price"]//100) if before else "0"))*100
                values["active"] = int(form.get("active", str(before["active"]) if before else "1"))
            except ValueError:
                return self.send_error(422, "Narx yoki holat noto‘g‘ri")
            if not 3<=len(values["name"])<=200 or not 1<=len(values["category"])<=100 or len(values["description"])>5000 or len(values["source"])>300 or not 100<=values["price"]<=10**14 or values["active"] not in (0,1) or not 1<=len(reason)<=500:
                return self.send_error(422, "Mahsulot ma’lumotlari yoki sabab noto‘g‘ri")
            # Legacy clients can create a draft, never bypass the current publication gate.
            if not before:values['active']=0
            now = int(time.time())
            if before:
                db.execute("UPDATE catalog_products SET name=?,category=?,description=?,source=?,price=?,active=?,updated_at=? WHERE id=?", (*[values[k] for k in fields],now,product_id))
            else:
                slug = re.sub(r"[^a-z0-9]+", "-", values["name"].lower()).strip("-") or "mahsulot"
                product_id = db.execute("INSERT INTO catalog_products(name,category,description,source,price,active,slug,image,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)",(*[values[k] for k in fields],slug+'-'+secrets.token_hex(6),'/assets/photo-pending.svg',now,now)).lastrowid
                initial_active=0  # A newly created draft variant is not sellable until configured.
                db.execute("INSERT INTO product_variants(product_id,size,color,stock,reserved,active) VALUES(?,'Standart','Asosiy',0,0,?)",(product_id,initial_active))
                sync_inventory(db,product_id)
            action = "product.create" if not before else ("product.archive" if before["active"] and not values["active"] else "product.update")
            db.execute('UPDATE catalog_products SET category_id=?,brand=?,unit=?,attributes_json=? WHERE id=?',(cid,brand,unit,props,product_id))
            if before and before['revision']>0 and values['active']:
                from catalog_wizard import readiness
                problems=readiness(db,db.execute('SELECT * FROM catalog_products WHERE id=?',(product_id,)).fetchone())
                if problems:raise ValueError(' '.join(problems))
            db.execute('UPDATE catalog_products SET revision=revision+1 WHERE id=?',(product_id,))
            commerce.validate_live_attributes(db)
            values.update(category_id=cid,brand=brand,unit=unit,attributes=json.loads(props))
            if before:old.update(category_id=before['category_id'],brand=before['brand'],unit=before['unit'],attributes=json.loads(before['attributes_json']))
            record_audit(db,user["id"],action,"product",product_id,old,values,reason)
        sync_catalog_products()
        if form.get('wizard')=='1':return self.redirect('/admin/products?edit='+str(product_id)+'&step=3')
        if form.get('publish')=='1':return self.redirect('/admin/products?edit='+str(product_id)+'&step=5')
        return self.redirect("/admin/products")

    def serve_seller(self, session, user):
        with sqlite3.connect(DB) as db:
            db.row_factory = sqlite3.Row
            products = db.execute("SELECT p.*,COALESCE(i.stock,0) stock FROM catalog_products p LEFT JOIN inventory i ON i.product_id=p.id WHERE p.seller_id=? ORDER BY p.id DESC", (user["id"],)).fetchall()
            sales = db.execute("SELECT COALESCE(SUM(oi.quantity),0),COALESCE(SUM(oi.unit_price*oi.quantity),0) FROM order_items oi JOIN catalog_products p ON p.id=oi.product_id JOIN orders o ON o.id=oi.order_id WHERE p.seller_id=? AND o.status!='cancelled' AND EXISTS (SELECT 1 FROM payments pay WHERE pay.order_id=o.id AND pay.status='paid')", (user["id"],)).fetchone()
        rows = "".join(f'''<tr class="border-t border-stone-100"><td class="px-4 py-4"><b>{html.escape(p['name'])}</b><small class="block text-stone-500">#{p['id']} · {html.escape(p['category'])}</small></td><td class="px-4 py-4"><form action="/seller/products/{p['id']}" method="post" class="flex flex-wrap gap-2"><input type="hidden" name="_token" value="{session['csrf']}"><input type="hidden" name="_method" value="PATCH"><input type="number" name="price" value="{p['price']//100}" min="1" class="form-input w-32 py-2"><input type="number" name="stock" value="{p['stock']}" min="0" class="form-input w-24 py-2"><select name="active" class="form-input py-2"><option value="1" {'selected' if p['active'] else ''}>Faol</option><option value="0" {'selected' if not p['active'] else ''}>Yashirin</option></select><button class="btn-primary py-2">Saqlash</button></form></td><td class="px-4 py-4"><a href="/mahsulot/{html.escape(p['slug'])}-{p['id']}" class="font-bold underline">Ko‘rish</a></td></tr>''' for p in products)
        content = f'''<main class="container-page py-12"><p class="eyebrow">Sotuvchi kabineti</p><h1 class="text-5xl font-black">Salom, {html.escape(user['name'])}</h1><section class="mt-8 grid gap-5 sm:grid-cols-3"><article class="rounded-3xl bg-white p-6"><p class="text-stone-500">Mahsulotlar</p><b class="text-4xl">{len(products)}</b></article><article class="rounded-3xl bg-white p-6"><p class="text-stone-500">Sotilgan dona</p><b class="text-4xl">{sales[0]}</b></article><article class="rounded-3xl bg-white p-6"><p class="text-stone-500">Aylanma</p><b class="text-2xl">{sales[1]//100:,} so‘m</b></article></section><section class="mt-8 rounded-[2rem] border border-stone-200 bg-white p-7"><p class="eyebrow">Yangi mahsulot</p><form action="/seller/products" method="post" class="grid gap-3 md:grid-cols-5"><input type="hidden" name="_token" value="{session['csrf']}"><input name="name" required class="form-input" placeholder="Mahsulot nomi"><input name="category" required class="form-input" placeholder="Kategoriya"><input name="price" type="number" min="1" required class="form-input" placeholder="Narx (so‘m)"><input name="stock" type="number" min="0" required class="form-input" placeholder="Qoldiq"><button class="btn-primary">Qo‘shish</button></form></section><section class="mt-8 overflow-hidden rounded-[2rem] border border-stone-200 bg-white"><div class="p-7"><h2 class="text-2xl font-black">Mahsulotlarim</h2></div><div class="overflow-x-auto"><table class="w-full text-left text-sm"><thead class="bg-stone-50"><tr><th class="px-4 py-3">Mahsulot</th><th class="px-4 py-3">Narx · qoldiq · holat</th><th class="px-4 py-3">Sahifa</th></tr></thead><tbody>{rows}</tbody></table></div></section></main>'''
        # Preserve historical read-only sales information; seller onboarding/editing is deferred.
        content = re.sub(r'<form\b.*?</form>', '', content, flags=re.S)
        return self.send_html(self.page_shell("Sotuvchi tarixi (faqat ko‘rish)", content), session)

    def read_form(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("So‘rov hajmi noto‘g‘ri.")
        upload_route=bool(re.fullmatch(r'/admin/products/\d+/images(?:/\d+)?',urlparse(self.path).path))
        form_path=urlparse(self.path).path
        limit=8*1024*1024+10000 if upload_route else 310000 if form_path=='/admin/import/preview' else 650000 if form_path=='/admin/settings' else 64000
        if self.headers.get("Transfer-Encoding") or not 0 <= length <= limit:
            raise ValueError("So‘rov hajmi ruxsat etilgan chegaradan oshdi.")
        body = self.rfile.read(length)
        content_type = self.headers.get("Content-Type", "application/x-www-form-urlencoded")
        media_type = content_type.split(";", 1)[0].strip().lower()
        if media_type == "application/x-www-form-urlencoded":
            return {k: ", ".join(v) if k.startswith("attr:") else v[-1] for k, v in parse_qs(body.decode("utf-8"), keep_blank_values=True, max_num_fields=100).items()}
        if media_type != "multipart/form-data":
            raise ValueError("So‘rov formati qo‘llab-quvvatlanmaydi.")
        message = BytesParser(policy=policy.default).parsebytes(
            b"Content-Type: " + content_type.encode("ascii") + b"\r\nMIME-Version: 1.0\r\n\r\n" + body
        )
        if not message.is_multipart() or message.defects:
            raise ValueError("Forma noto‘g‘ri yuborildi.")
        fields = {}
        for index, part in enumerate(message.iter_parts()):
            name = part.get_param("name", header="content-disposition")
            if index >= 100 or part.is_multipart() or part.defects or part.get_content_disposition() != "form-data" or not name:
                raise ValueError("Forma maydonlari noto‘g‘ri.")
            if part.get_filename() is not None:
                if not upload_route or name!='image_file' or name in fields:raise ValueError('Fayl yuklashga ruxsat yo‘q')
                fields[name]=part.get_payload(decode=True) or b''
                continue
            fields[name] = (part.get_payload(decode=True) or b"").decode("utf-8")
        return fields

    def csrf_ok(self, form, session):
        return hmac.compare_digest(form.get("_token", ""), session["csrf"])

    def do_POST(self):
        try:
            return self.handle_post()
        except PermissionError as exc:
            return self.send_error(403, str(exc))
        except ValueError as exc:
            return self.send_error(409, str(exc))
        except sqlite3.IntegrityError:
            return self.send_error(409, "Ma’lumotlar ziddiyati. Qiymatlarni tekshiring.")
        except sqlite3.OperationalError:
            return self.send_error(503, "Baza vaqtincha band. Qayta urinib ko‘ring.")

    def handle_post(self):
        if urlparse(self.path).path in ('/payments/click/prepare','/payments/click/complete'):
            return click_payments.handle(self,urlparse(self.path).path,DB,change_order_status)
        try:
            form = self.read_form()
        except (ValueError, UnicodeError):
            self.close_connection = True
            return self.send_json(400, {"message": "Forma noto‘g‘ri yoki juda katta. Sahifani yangilab, qayta urinib ko‘ring."})
        session = self.session()
        path = urlparse(self.path).path
        # A server restart can leave an open anonymous product page with a stale
        # token. Only the first request of the newly issued session may recover;
        # all later state-changing requests remain CSRF protected.
        recoverable_cart_session = (
            getattr(self, "new_session", None)
            and not session.get("user_id")
            and re.fullmatch(r"/savat/\d+", path)
            and "application/json" in self.headers.get("Accept", "")
        )
        if not self.csrf_ok(form, session) and not recoverable_cart_session:
            if "application/json" in self.headers.get("Accept", ""):
                return self.send_json(403, {"message": "Sessiya yangilandi, so‘rov avtomatik takrorlanadi.", "code": "csrf_expired", "csrf": session["csrf"]})
            return self.send_error(403, "CSRF tekshiruvi muvaffaqiyatsiz")
        ip_key = (self.client_address[0], path)
        limit = 60 if path.startswith('/admin/products') and form.get('autosave')=='1' else 10
        state = persistent_state()
        if state:
            wait = state.attempt(json.dumps(ip_key),limit)
            if wait:return self.send_error(429, f"Urinishlar soni oshib ketdi. {wait} soniyadan keyin qayta urinib ko‘ring.")
        else:
            attempts = [t for t in RATE_LIMIT.get(ip_key, []) if time.time() - t < 60]
            if len(attempts)>=limit:return self.send_error(429, "Urinishlar soni oshib ketdi. 60 soniyadan keyin qayta urinib ko‘ring.")
            attempts.append(time.time()); RATE_LIMIT[ip_key] = attempts
        if path=='/admin/settings':
            return admin_settings.save(self,session,self.current_user(session),form,DB,require_permission,record_audit)
        if path in ('/admin/delivery/region','/admin/delivery/method'):
            return delivery.save(self,session,self.current_user(session),form,DB,path.rsplit('/',1)[1],require_permission,record_audit)
        cash_match=re.fullmatch(r'/admin/orders/(\d+)/cash',path)
        refund_match=re.fullmatch(r'/admin/(returns|payments)/(\d+)/refund',path)
        if cash_match or refund_match:
            user=self.current_user(session)
            with sqlite3.connect(DB) as db:
                db.execute('BEGIN IMMEDIATE');require_permission(db,user,'orders.manage')
                if cash_match:commerce.confirm_cash(db,user['id'],int(cash_match[1]),form.get('reason','').strip(),form.get('key',''),record_audit)
                else:commerce.confirm_refund(db,user['id'],'return' if refund_match[1]=='returns' else 'cancel',int(refund_match[2]),form.get('reason','').strip(),form.get('key',''),record_audit)
            return self.redirect('/admin?view=operator&saved=1')
        if path in ('/admin/products/bulk/preview','/admin/products/bulk/confirm'):
            import catalog_bulk
            return catalog_bulk.handle(self,session,self.current_user(session),path,form,DB,require_permission,record_audit,sync_catalog_products)
        stock_match=re.fullmatch(r'/admin/variants/(\d+)/stock',path)
        return_match=re.fullmatch(r'/admin/items/(\d+)/return',path)
        if stock_match or return_match:
            user=self.current_user(session)
            with sqlite3.connect(DB) as db:
                db.execute('BEGIN IMMEDIATE');require_permission(db,user,'warehouse.manage')
                if stock_match:
                    commerce.move_stock(db,user['id'],int(stock_match[1]),form.get('kind',''),int(form.get('quantity','0')),form.get('reason','').strip(),form.get('key',''),int(form.get('expected_stock','-1')),record_audit,sync_inventory)
                else:
                    if user['role']=='warehouse' and not db.execute('SELECT 1 FROM order_items i JOIN warehouse_tasks t ON t.order_id=i.order_id WHERE i.id=? AND t.assigned_to=?',(int(return_match[1]),user['id'])).fetchone():
                        raise PermissionError('Buyurtma sizga biriktirilmagan')
                    commerce.return_goods(db,user['id'],int(return_match[1]),int(form.get('quantity','0')),int(form.get('restock','0')),form.get('reason','').strip(),form.get('key',''),record_audit,sync_inventory)
            return self.redirect('/admin?view=warehouse&saved=1')
        if path.startswith('/admin/categories') or path.startswith('/admin/import/') or re.fullmatch(r'/admin/products/\d+/(variants|images)(/\d+)?',path):
            return admin_catalog.handle(self,session,self.current_user(session),path,form,DB,require_permission,record_audit,sync_inventory)
        favorite_match = re.fullmatch(r"/sevimlilar/(\d+)", path)
        if favorite_match:
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish?next=/sevimlilar")
            product_id = int(favorite_match.group(1))
            if product_id not in PRODUCTS:
                return self.send_error(404, "Mahsulot topilmadi")
            with sqlite3.connect(DB) as db:
                exists = db.execute("SELECT 1 FROM favorites WHERE user_id=? AND product_id=?", (user["id"],product_id)).fetchone()
                if exists:
                    db.execute("DELETE FROM favorites WHERE user_id=? AND product_id=?", (user["id"],product_id))
                else:
                    db.execute("INSERT INTO favorites(user_id,product_id,created_at) VALUES(?,?,?)", (user["id"],product_id,int(time.time())))
            destination = form.get("next", "/sevimlilar")
            return self.redirect(destination if destination.startswith("/") and not destination.startswith("//") else "/sevimlilar")
        review_match = re.fullmatch(r"/mahsulot/(\d+)/sharh", path)
        if review_match:
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish")
            product_id = int(review_match.group(1))
            try:
                rating = int(form.get("rating", "0"))
            except ValueError:
                rating = 0
            body = form.get("body", "").strip()
            if rating not in range(1,6) or len(body) < 10 or len(body) > 1000:
                return self.send_error(422, "Baho yoki sharh noto‘g‘ri")
            product = PRODUCTS.get(product_id)
            if not product:
                return self.send_error(404, "Mahsulot topilmadi")
            with sqlite3.connect(DB) as db:
                purchased = db.execute("SELECT 1 FROM order_items oi JOIN orders o ON o.id=oi.order_id WHERE o.user_id=? AND oi.product_id=? AND o.status='delivered'", (user["id"],product_id)).fetchone()
                if not purchased:
                    return self.send_error(403, "Faqat yetkazilgan mahsulotga sharh yozish mumkin")
                now = int(time.time())
                db.execute("INSERT INTO product_reviews(user_id,product_id,rating,body,created_at,updated_at) VALUES(?,?,?,?,?,?) ON CONFLICT(user_id,product_id) DO UPDATE SET rating=excluded.rating,body=excluded.body,updated_at=excluded.updated_at", (user["id"],product_id,rating,body,now,now))
            return self.redirect(f"/mahsulot/{product['slug']}-{product_id}")
        cancel_match = re.fullmatch(r"/buyurtma/([^/]+)/bekor-qilish", path)
        if cancel_match:
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish")
            with sqlite3.connect(DB) as db:
                db.row_factory = sqlite3.Row
                db.execute("BEGIN IMMEDIATE")
                order = db.execute("SELECT * FROM orders WHERE number=? AND user_id=?", (cancel_match.group(1),user["id"])).fetchone()
                if not order:
                    return self.send_error(404, "Buyurtma topilmadi")
                if order["status"] not in ("new","confirmed"):
                    return self.send_error(409, "Bu bosqichdagi buyurtmani bekor qilib bo‘lmaydi")
                change_order_status(db, order, "cancelled", user["id"], "Xaridor bekor qildi")
            return self.redirect("/buyurtma/" + cancel_match.group(1))
        hosted_match=re.fullmatch(r'/tolov/([^/]+)/click',path)
        if hosted_match:
            user=self.current_user(session)
            if not user:return self.redirect('/kirish')
            try:
                with sqlite3.connect(DB) as db:
                    db.row_factory=sqlite3.Row
                    order=db.execute('SELECT id FROM orders WHERE number=? AND user_id=?',(hosted_match[1],user['id'])).fetchone()
                    if not order:return self.send_error(404)
                    target=click_payments.hosted_url(db,order['id'],user['id'])
            except ValueError as exc:return self.send_html(self.page_shell('Click',html.escape(str(exc))),session,422)
            return self.redirect(target)
        payment_test_match = re.fullmatch(r"/tolov/([^/]+)/tasdiqlash", path)
        if payment_test_match:
            if os.environ.get("HAO_PAYMENT_MODE") != "test":
                return self.send_error(404)
            user = self.current_user(session)
            if not user: return self.redirect("/kirish")
            with sqlite3.connect(DB) as db:
                order = db.execute("SELECT id,user_id FROM orders WHERE number=?", (payment_test_match.group(1),)).fetchone()
                if not order or (not has_permission(user, "orders.manage") and order[1] != user["id"]): return self.send_error(404)
                db.execute("BEGIN IMMEDIATE")
                if db.execute("SELECT 1 FROM payments WHERE order_id=? AND provider='click'",(order[0],)).fetchone():return self.send_error(403)
                before = [dict(zip(("id","status"),row)) for row in db.execute("SELECT id,status FROM payments WHERE order_id=?",(order[0],))]
                db.execute("UPDATE payments SET status='paid',external_id=?,updated_at=? WHERE order_id=?", ("TEST-"+secrets.token_hex(4),int(time.time()),order[0]))
                record_audit(db,user["id"],"payment.test","order",order[0],before,{"status":"paid"},"Explicit test mode")
            return self.redirect("/buyurtma/" + payment_test_match.group(1))
        if path == "/admin/users":
            return self.save_staff_user(session, form)
        user_match = re.fullmatch(r"/admin/users/(\d+)", path)
        if user_match:
            return self.save_staff_user(session, form, int(user_match.group(1)))
        if path == "/admin/products":
            return self.save_admin_product(session, form)
        product_match = re.fullmatch(r"/admin/products/(\d+)", path)
        if product_match:
            return self.save_admin_product(session, form, int(product_match.group(1)))
        if path.startswith("/seller/products"):
            return self.send_error(403, "Mahsulotlarni administrator boshqaradi")
        order_status_match = re.fullmatch(r"/admin/orders/(\d+)/status", path)
        assign_match=re.fullmatch(r'/admin/orders/(\d+)/assign',path)
        if assign_match:
            user=self.current_user(session)
            with sqlite3.connect(DB) as db:
                db.execute('BEGIN IMMEDIATE');require_permission(db,user,'users.manage')
                oid=int(assign_match[1]);uid=int(form.get('warehouse_id','0'));reason=form.get('reason','').strip()
                if not 1<=len(reason)<=500:raise ValueError('Mas’ulni o‘zgartirish sababini kiriting.')
                task=db.execute('SELECT assigned_to FROM warehouse_tasks WHERE order_id=?',(oid,)).fetchone()
                if not task:raise ValueError('Avval buyurtmani omborga yuboring.')
                if not db.execute("SELECT 1 FROM users WHERE id=? AND role='warehouse' AND status='active'",(uid,)).fetchone():raise ValueError('Faol omborchini tanlang.')
                if task[0]!=uid:
                    db.execute('UPDATE warehouse_tasks SET assigned_to=?,updated_at=? WHERE order_id=?',(uid,int(time.time()),oid))
                    record_audit(db,user['id'],'warehouse.assign','order',oid,{'assigned_to':task[0]},{'assigned_to':uid},reason)
            return self.redirect('/admin?view=warehouse')
        claim_match = re.fullmatch(r"/admin/orders/(\d+)/claim",path)
        if claim_match:
            user=self.current_user(session)
            if not has_permission(user,'warehouse.manage'):return self.send_error(403,'Ruxsat yo‘q')
            with sqlite3.connect(DB) as db:
                db.row_factory=sqlite3.Row;db.execute('BEGIN IMMEDIATE');require_permission(db,user,'warehouse.manage')
                task=db.execute("SELECT t.* FROM warehouse_tasks t JOIN orders o ON o.id=t.order_id WHERE t.order_id=? AND o.status='warehouse'",(int(claim_match[1]),)).fetchone()
                if task and task['assigned_to']==user['id']:return self.redirect('/admin?view=warehouse')
                if user['role']=='warehouse':raise PermissionError('Buyurtma sizga biriktirilmagan')
                if not task or task['assigned_to'] is not None:return self.send_error(409,'Topshiriq band')
                db.execute('UPDATE warehouse_tasks SET assigned_to=?,updated_at=? WHERE order_id=?',(user['id'],int(time.time()),task['order_id']))
                record_audit(db,user['id'],'warehouse.claim','order',task['order_id'],{'assigned_to':None},{'assigned_to':user['id']},'Yig‘ishni boshlash')
            return self.redirect('/admin?view=warehouse')
        if order_status_match:
            user = self.current_user(session)
            if not (has_permission(user, "orders.manage") or has_permission(user, "warehouse.manage")):
                return self.send_error(403, "Ruxsat yo‘q")
            allowed = {"operator": {"warehouse", "cancelled"}, "warehouse": {"packing", "shipped", "delivered"}}
            allowed["superadmin"] = allowed["operator"] | allowed['warehouse']
            status = form.get("status", "")
            if status not in allowed[user["role"]]:
                return self.send_error(422, "Bu holatni tanlashga ruxsat yo‘q")
            order_id = int(order_status_match.group(1))
            with sqlite3.connect(DB) as db:
                db.row_factory = sqlite3.Row
                db.execute("BEGIN IMMEDIATE")
                require_permission(db, user, "warehouse.manage" if status in ('packing','shipped','delivered') else "orders.manage")
                order = db.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
                if not order:
                    return self.send_error(404, "Buyurtma topilmadi")
                if status not in allowed_order_actions(user["role"],order["status"]):
                    return self.send_error(409, "Bu bosqichda ushbu amal mavjud emas")
                if status=='cancelled' and not form.get('note','').strip():return self.send_error(422,'Buyurtmani bekor qilish sababini kiriting')
                change_order_status(db, order, status, user["id"], form.get("note", "")[:500],int(form["warehouse_id"]) if form.get("warehouse_id", "").isdigit() else None)
            return self.redirect("/admin")
        inventory_match = re.fullmatch(r"/admin/inventory/(\d+)", path)
        if inventory_match:
            user = self.current_user(session)
            if not has_permission(user, "warehouse.manage"):
                return self.send_error(403, "Faqat omborchi qoldiqni o‘zgartira oladi")
            return self.send_error(410, "Aniq variant/SKU ombor formasidan foydalaning")
        quick_match = re.fullmatch(r"/tezkor-xarid/(\d+)", path)
        if quick_match:
            item_id = int(quick_match.group(1))
            if not active_product(item_id):
                return self.send_error(404, "Mahsulot topilmadi")
            try:
                quantity = max(1, min(20, int(form.get("quantity", "1"))))
            except ValueError:
                quantity = 1
            variant = resolve_variant(item_id, form.get("variant_id"))
            if not variant:
                return self.send_error(422, "Mahsulot variantini tanlang")
            key = f"{item_id}:{variant['id']}" if variant else str(item_id)
            if quantity > variant["stock"] - variant["reserved"]:
                return self.send_error(409, "Tanlangan variant qoldig‘i yetarli emas")
            session.setdefault("cart", {})[key] = quantity
            return self.redirect("/rasmiylashtirish")
        cart_match = re.fullmatch(r"/savat/(\d+)", path)
        if cart_match:
            item_id = int(cart_match.group(1))
            product = active_product(item_id)
            if not product:
                return self.send_json(404, {"message": "Mahsulot topilmadi."})
            method = form.get("_method", "POST").upper()
            cart = session.setdefault("cart", {})
            variant = resolve_variant(item_id, form.get("variant_id"))
            if not variant:
                return self.send_error(422, "Mahsulot variantini tanlang")
            key = f"{item_id}:{variant['id']}" if variant else str(item_id)
            if method == "DELETE":
                cart.pop(key, None); cart.pop(item_id, None)
                return self.redirect("/savat")
            try:
                quantity = int(form.get("quantity", "1"))
            except ValueError:
                quantity = 0
            if quantity < 1 or quantity > 20:
                return self.send_json(422, {"message": "Miqdor 1 dan 20 gacha bo‘lishi kerak."})
            requested = quantity if method == "PATCH" else cart.get(key, 0) + quantity
            product['price']=commerce.price_for(product,variant)
            if requested > 20 or requested > variant["stock"] - variant["reserved"]:
                return self.send_error(409, "Tanlangan variant qoldig‘i yetarli emas yoki miqdor chegaradan oshdi")
            cart[key] = requested
            final_quantity = cart[key]
            return self.send_json(200, {"message": "Mahsulot savatga qo‘shildi.", "cart_count": sum(entry["quantity"] for entry in cart_entries(session)), "quantity": final_quantity, "line_total_formatted": f"{product['price'] * final_quantity // 100:,}".replace(",", " ")})
        if path == "/parolni-tiklash":
            email = form.get("email", "").strip().lower(); user = get_user(email)
            if user:
                raw_token = secrets.token_urlsafe(32); token_hash = hashlib.sha256(raw_token.encode()).hexdigest(); now = int(time.time())
                with sqlite3.connect(DB) as db:
                    db.execute("UPDATE password_reset_tokens SET used_at=? WHERE user_id=? AND used_at IS NULL", (now,user["id"]))
                    db.execute("INSERT INTO password_reset_tokens(user_id,token_hash,expires_at) VALUES(?,?,?)", (user["id"],token_hash,now+1800))
                send_email(email,"HAOMARKET parolni tiklash",f"Tiklash havolasi: {mailer.base_url()}/parolni-yangilash?token={raw_token}\nHavola 30 daqiqa amal qiladi.")
            return self.send_html(self.page_shell("Xabar yuborildi", '<main class="container-page py-20"><div class="mx-auto max-w-lg rounded-[2rem] bg-white p-9 text-center"><span class="text-4xl">✓</span><h1 class="mt-4 text-3xl font-black">So‘rov qabul qilindi</h1><p class="mt-3 text-stone-500">Agar bu email ro‘yxatdan o‘tgan bo‘lsa, tiklash havolasi yuboriladi.</p><a href="/kirish" class="btn-primary mt-6">Kirishga qaytish</a></div></main>'), session)
        if path == "/parolni-yangilash":
            raw_token, password = form.get("reset_token", ""), form.get("password", "")
            if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password) or password != form.get("password_confirmation"):
                return self.send_error(422, "Parollar mos emas yoki juda qisqa")
            token_hash = hashlib.sha256(raw_token.encode()).hexdigest(); now = int(time.time())
            with sqlite3.connect(DB) as db:
                db.execute("BEGIN IMMEDIATE")
                row = db.execute("SELECT * FROM password_reset_tokens WHERE token_hash=? AND used_at IS NULL AND expires_at>?", (token_hash,now)).fetchone()
                if not row: return self.send_error(400, "Tiklash tokeni yaroqsiz")
                digest,salt = password_hash(password)
                db.execute("UPDATE users SET password_hash=?,salt=? WHERE id=?", (digest,salt,row[1]))
                db.execute("UPDATE password_reset_tokens SET used_at=? WHERE user_id=?", (now,row[1]))
            invalidate_sessions(row[1])
            return self.redirect("/kirish")
        if path == "/rasmiylashtirish":
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish?next=/rasmiylashtirish")
            entries = cart_entries(session)
            if not entries:
                return self.redirect("/savat")
            if form.get('checkout_action')=='quote':
                return self.checkout_page(session,values=form)
            payment_method = form.get("payment_method", "cash")
            if payment_method not in ('cash','click') or (payment_method=='click' and not click_payments.hosted_config()):
                return self.checkout_page(session, "Hozir faqat yetkazilganda naqd to‘lash mumkin.", 422, form)
            choice = form.get("address_choice", "")
            customer_name = form.get("customer_name", user["name"]).strip()
            phone = form.get("customer_phone", user["phone"]).strip()
            if re.fullmatch(r"saved:\d+", choice):
                with sqlite3.connect(DB) as db:
                    db.row_factory = sqlite3.Row
                    selected = db.execute("SELECT * FROM addresses WHERE id=? AND user_id=?", (int(choice.split(":")[1]), user["id"])).fetchone()
                if not selected:
                    return self.checkout_page(session, "Tanlangan manzil topilmadi. O‘zingizga tegishli manzilni tanlang.", 422, form)
                address = ", ".join(str(selected[key]).strip() for key in ("region", "district", "street", "postal_code", "landmark") if selected[key] and str(selected[key]).strip())
                customer_name, phone = selected["recipient_name"], selected["phone"]
                if not all(str(selected[key] or "").strip() for key in ("region", "district", "street")):
                    address = ""
            elif choice == "new":
                address = form.get("shipping_address", "").strip()
            else:
                return self.checkout_page(session, "Yetkazib berish manzilini tanlang yoki yangi manzil kiriting.", 422, form)
            if not 5 <= len(address) <= 1000:
                return self.checkout_page(session, "To‘liq yetkazib berish manzilini kiriting. Buyurtma hali yaratilmagan.", 422, form)
            if not 2 <= len(customer_name) <= 150 or not re.fullmatch(r"\+998\d{9}", phone):
                return self.checkout_page(session, "Qabul qiluvchi ismi va +998 formatidagi telefonni tekshiring.", 422, form)
            total = sum(entry["product"]["price"] * entry["quantity"] for entry in entries)
            now = int(time.time()); number = "HAO-" + str(now)[-6:] + secrets.token_hex(2).upper()
            try:
                with sqlite3.connect(DB, timeout=10) as db:
                    db.row_factory = sqlite3.Row; db.execute("PRAGMA foreign_keys=ON"); db.execute("BEGIN IMMEDIATE")
                    entries = cart_entries(session, db)
                    if len(entries) != len(session.get("cart", {})) or not entries:
                        raise ValueError("Savatdagi mahsulot o‘chirilgan yoki varianti mavjud emas. Savatni yangilang.")
                    total = sum(e["product"]["price"] * e["quantity"] for e in entries)
                    shipping=delivery.validate_quote(db,user['id'],form,entries,session)
                    total=shipping['total']
                    address=shipping['address']
                    for entry in entries:
                        variant = db.execute("SELECT * FROM product_variants WHERE id=?", (entry["variant"]["id"],)).fetchone()
                        if not variant or variant["stock"] - variant["reserved"] < entry["quantity"]:
                            raise ValueError(f"{entry['product']['name']} uchun yetarli qoldiq yo‘q")
                    cur = db.execute("INSERT INTO orders(number,customer_name,phone,total,status,created_at,updated_at,user_id,address_text,payment_method,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?)", (number,customer_name,phone,total,"new",now,now,user["id"],address,payment_method,form.get("notes", "")[:1000]))
                    order_id = cur.lastrowid
                    db.execute('UPDATE orders SET delivery_snapshot=?,delivery_fee=?,items_total=?,delivery_quote_key=? WHERE id=?',(json.dumps(shipping,ensure_ascii=False),shipping['fee'],shipping['items_total'],delivery.quote_key(form),order_id))
                    for entry in entries:
                        variant = entry["variant"]; product = entry["product"]
                        db.execute("INSERT INTO order_items(order_id,product_id,variant_id,product_name,size,color,unit_price,quantity,sku,attributes_json,variant_label) VALUES(?,?,?,?,?,?,?,?,?,?,?)", (order_id,product["id"],variant["id"],product["name"],variant["size"],variant["color"],product["price"],entry["quantity"],variant['sku'],variant['attributes_json'],commerce.variant_label(variant)))
                        codes={k:product.get(k,'') for k in ('mxik','mxik_name','mxik_unit','mxik_status','tax_rate')};codes['barcode']=variant['barcode']
                        db.execute('UPDATE order_items SET codes_json=? WHERE order_id=? AND variant_id=?',(json.dumps(codes),order_id,variant['id']))
                        db.execute("UPDATE product_variants SET reserved=reserved+? WHERE id=?", (entry["quantity"],variant["id"]))
                        db.execute("INSERT INTO inventory_movements(product_id,variant_id,change_qty,reason,reference,actor_id,created_at,stock_delta,reserved_delta) VALUES(?,?,?,?,?,?,?,?,?)", (product["id"],variant["id"],-entry["quantity"],"reserve",number,user["id"],now,0,entry['quantity']))
                        sync_inventory(db, product["id"])
                    db.execute("INSERT INTO order_status_history(order_id,old_status,new_status,actor_id,note,created_at) VALUES(?,?,?,?,?,?)", (order_id,None,"new",user["id"],"Xaridor buyurtma yaratdi",now))
                    db.execute("INSERT INTO payments(order_id,provider,amount,status,created_at,updated_at) VALUES(?,?,?,?,?,?)", (order_id,payment_method,total,"pending" if payment_method != "cash" else "cash_on_delivery",now,now))
                    target='/buyurtma/'+number
                    if payment_method=='click':
                        config=click_payments.hosted_config()
                        if not config:raise ValueError('Click to‘lovi hozir sozlanmagan.')
                        db.execute('UPDATE orders SET reserve_expires_at=? WHERE id=?',(now+config['ttl'],order_id))
                        target=click_payments.hosted_url(db,order_id,user['id'])
                    db.commit()
            except ValueError as exc:
                return self.checkout_page(session, str(exc), 409, form)
            session["cart"] = {}
            return self.redirect(target)
        if path.startswith("/profil/manzillar"):
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish")
            delete_match = re.fullmatch(r"/profil/manzillar/(\d+)", path)
            with sqlite3.connect(DB) as db:
                if delete_match and form.get("_method") == "DELETE":
                    db.execute("DELETE FROM addresses WHERE id=? AND user_id=?", (int(delete_match.group(1)),user["id"]))
                elif path == "/profil/manzillar":
                    required = [form.get(k,"").strip() for k in ("label","recipient_name","phone","region","district","street")]
                    if not all(required):
                        return self.send_error(422, "Manzil maydonlarini to‘ldiring")
                    if form.get("is_default") == "1":
                        db.execute("UPDATE addresses SET is_default=0 WHERE user_id=?", (user["id"],))
                    db.execute("INSERT INTO addresses(user_id,label,recipient_name,phone,region,district,street,postal_code,landmark,is_default,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)", (user["id"],*required,form.get("postal_code",""),form.get("landmark",""),1 if form.get("is_default")=="1" else 0,int(time.time())))
            return self.redirect("/profil#manzillar")
        if path == "/registratsiya":
            name, email, phone, password = (form.get(x, "").strip() for x in ("name", "email", "phone", "password"))
            values = {"name": name, "email": email, "phone": phone}
            if len(name) < 2 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or not re.fullmatch(r"\+998\d{9}", phone) or len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
                return self.registration_page(session, "Ma'lumotlarni tekshiring: haqiqiy email, +998 telefon va kamida 8 belgili harf-raqamli parol kiriting.", 422, values)
            if password != form.get("password_confirmation") or form.get("terms") != "1":
                return self.registration_page(session, "Parollar bir xil bo‘lishi va shartlarga rozilik berilishi kerak.", 422, values)
            digest, salt = password_hash(password)
            now = int(time.time())
            try:
                with sqlite3.connect(DB) as db:
                    cur = db.execute("INSERT INTO users(name,email,phone,password_hash,salt,created_at,terms_accepted_at,terms_version,registration_ip) VALUES(?,?,?,?,?,?,?,?,?)", (name,email.lower(),phone,digest,salt,now,now,"2026-08-17",self.client_address[0]))
                    user_id = cur.lastrowid
                    raw_token = secrets.token_urlsafe(32)
                    db.execute("INSERT INTO email_verification_tokens(user_id,token_hash,expires_at,created_at) VALUES(?,?,?,?)", (user_id,hashlib.sha256(raw_token.encode()).hexdigest(),now+86400,now))
            except sqlite3.IntegrityError:
                return self.registration_page(session, "Bu email yoki telefon raqami avval ro‘yxatdan o‘tgan.", 409, values)
            base_url = mailer.base_url()
            sent = send_email(email.lower(), "HAOMARKET emailingizni tasdiqlang", f"Profilni tasdiqlash (24 soat amal qiladi):\n{base_url}/emailni-tasdiqlash?token={raw_token}")
            if not sent:
                return self.registration_page(session, "Profil yaratildi, ammo tasdiqlash xatini yuborib bo‘lmadi. Administrator bilan bog‘laning.", 503, values)
            content = '<main class="container-page py-16"><section class="mx-auto max-w-lg rounded-[2rem] border border-lime-200 bg-white p-8"><p class="eyebrow">Yakuniy qadam</p><h1 class="mt-3 text-3xl font-black">Emailingizni tekshiring</h1><p class="mt-4 text-stone-600">Tasdiqlash havolasi yuborildi. Havola 24 soat amal qiladi.</p><a href="/kirish" class="btn-primary mt-6">Kirish sahifasi</a></section></main>'
            return self.send_html(self.page_shell("Emailni tasdiqlash", content), session, 201)
        if path == "/kirish":
            user = get_user(form.get("email", ""))
            if not user:
                password_hash(form.get("password", ""), os.urandom(16))
                return self.send_error(401, "Email yoki parol noto'g'ri")
            digest, _ = password_hash(form.get("password", ""), user["salt"])
            if not hmac.compare_digest(digest, user["password_hash"]):
                return self.send_error(401, "Email yoki parol noto'g'ri")
            if user["status"] != "active":
                return self.send_error(403, "Hisob bloklangan")
            if not user["email_verified_at"]:
                return self.verification_required_page(session, user)
            session["user_id"] = user["id"]
            session["auth_stamp"] = auth_stamp(user)
            self.rotate_session(session)
            destination = session.pop("next", None) or ("/admin" if user["role"] in STAFF_ROLES or user["role"] == "seller" else "/profil")
            return self.redirect(destination)
        if path == "/chiqish":
            session["user_id"] = None
            self.rotate_session(session)
            return self.redirect("/")
        if path == "/profil" and form.get("_method") == "PATCH":
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish")
            name, email, phone = (form.get(x, "").strip() for x in ("name", "email", "phone"))
            if len(name) < 2 or "@" not in email or not re.fullmatch(r"\+998\d{9}", phone):
                return self.send_error(400, "Profil ma'lumotlari noto'g'ri")
            try:
                with sqlite3.connect(DB) as db:
                    email_changed = email.lower() != user["email"]
                    db.execute("UPDATE users SET name=?,email=?,phone=?,email_verified_at=? WHERE id=?", (name,email.lower(),phone,None if email_changed else user["email_verified_at"],user["id"]))
                    if email_changed:
                        db.execute("UPDATE email_verification_tokens SET used_at=? WHERE user_id=?", (int(time.time()),user["id"]))
                        db.execute("UPDATE password_reset_tokens SET used_at=? WHERE user_id=?", (int(time.time()),user["id"]))
            except sqlite3.IntegrityError:
                return self.send_error(409, "Bu email yoki telefon band")
            if email_changed:
                invalidate_sessions(user["id"])
                return self.verification_required_page(session, get_user(email))
            return self.redirect("/profil")
        if path == "/profil/parol" and form.get("_method") == "PUT":
            user = self.current_user(session)
            if not user:
                return self.redirect("/kirish")
            current, new = form.get("current_password", ""), form.get("password", "")
            full_user = get_user(user["email"])
            current_digest, _ = password_hash(current, full_user["salt"])
            if not hmac.compare_digest(current_digest, full_user["password_hash"]):
                return self.send_error(400, "Joriy parol noto'g'ri")
            if len(new) < 8 or not re.search(r"[A-Za-z]", new) or not re.search(r"\d", new) or new != form.get("password_confirmation"):
                return self.send_error(400, "Yangi parol talablarga mos emas")
            digest, salt = password_hash(new)
            with sqlite3.connect(DB) as db:
                db.execute("UPDATE users SET password_hash=?,salt=? WHERE id=?", (digest,salt,user["id"]))
                db.execute("UPDATE password_reset_tokens SET used_at=? WHERE user_id=?", (int(time.time()),user["id"]))
            invalidate_sessions(user["id"])
            return self.redirect("/kirish")
        self.send_error(404)


class MarketServer(ThreadingHTTPServer):
    def service_actions(self):
        if not click_payments.enabled() or time.monotonic()<getattr(self,'next_expiry',0):
            return
        self.next_expiry=time.monotonic()+30
        try:
            click_payments.sweep(DB,change_order_status)
        except (sqlite3.Error,ValueError):
            # No credentials or customer values in operational diagnostics.
            print('Click reservation sweep rolled back; inspect inventory consistency.')


if __name__ == "__main__":
    from presentation_bundle import validate
    validate(DB,ROOT)
    if not os.environ.get('HAO_STATE_PATH'):
        os.environ['HAO_STATE_PATH']=str(DB.with_suffix('.state.sqlite'))
    persistent_state()
    setup_db()
    if os.environ.get("HAO_SEED_DEMO") == "1":
        seed_demo_users()
        seed_operations()
        seed_market_expansion()
    sync_catalog_products()
    port = int(os.environ.get("HAO_PORT", "8081"))
    print(f"HAOMARKET: http://127.0.0.1:{port}")
    MarketServer(("127.0.0.1", port), Handler).serve_forever()
