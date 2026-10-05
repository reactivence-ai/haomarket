"""Disabled-by-default Click Shop callbacks. No outbound payment requests.

Protocol source: click-llc/click-integration-php, BasicPaymentsErrors.php.
Amounts are integer tiyin internally; signatures use the original form strings.
"""
from decimal import Decimal
import hashlib
import hmac
import os
import re
import sqlite3
import time
import ipaddress
from urllib.parse import urlsplit, urlencode


def hosted_config():
    """Fail closed; reserve lifetime is a deliberate business setting, no default."""
    if not enabled() or os.environ.get('HAO_CLICK_HOSTED_ENABLED') != '1':return None
    merchant=os.environ.get('HAO_CLICK_MERCHANT_ID','')
    ttl=os.environ.get('HAO_CLICK_RESERVE_SECONDS','')
    origin=os.environ.get('HAO_BASE_URL','').rstrip('/')
    try:
        url=urlsplit(origin)
        if (url.scheme!='https' or not url.hostname or url.username or url.password
                or url.path or url.query or url.fragment or url.port not in (None,443)
                or any(c.isspace() for c in origin)):return None
        if url.hostname=='localhost' or url.hostname.endswith(('.localhost','.local')):return None
        try:
            if not ipaddress.ip_address(url.hostname).is_global:return None
        except ValueError:
            if '.' not in url.hostname:return None
    except ValueError:return None
    if not re.fullmatch(r'[1-9][0-9]{0,17}',merchant):return None
    if not re.fullmatch(r'[1-9][0-9]{0,8}',ttl):return None
    return dict(merchant_id=merchant,service_id=os.environ['HAO_CLICK_SERVICE_ID'],origin=origin,ttl=int(ttl))


def hosted_url(db,order_id,user_id):
    config=hosted_config()
    if not config:raise ValueError('Click to‘lovi hozir sozlanmagan.')
    order=db.execute('SELECT * FROM orders WHERE id=? AND user_id=?',(order_id,user_id)).fetchone()
    if not order:raise ValueError('Buyurtma topilmadi.')
    payment=db.execute("SELECT * FROM payments WHERE order_id=? AND provider='click' ORDER BY id DESC LIMIT 1",(order_id,)).fetchone()
    if (not payment or payment['status']!='pending' or payment['amount']!=order['total']
            or order['status'] not in ('new','confirmed','warehouse')
            or not order['reserve_expires_at'] or order['reserve_expires_at']<=int(time.time())
            or db.execute("SELECT 1 FROM payments WHERE order_id=? AND status IN ('paid','refund_pending','refunded')",(order_id,)).fetchone()):
        raise ValueError('Bu buyurtma uchun Click to‘lovini boshlash mumkin emas. Buyurtma holatini tekshiring.')
    amount=order['total']
    return 'https://my.click.uz/services/pay?'+urlencode(dict(service_id=config['service_id'],merchant_id=config['merchant_id'],amount=f'{amount//100}.{amount%100:02d}',transaction_param=str(order_id),return_url=config['origin']+'/buyurtma/'+order['number']))


def enabled():
    return (os.environ.get('HAO_CLICK_ENABLED') == '1'
            and bool(re.fullmatch(r'[1-9][0-9]{0,17}', os.environ.get('HAO_CLICK_SERVICE_ID', '')))
            and bool(os.environ.get('HAO_CLICK_SECRET')))


def migrate(db):
    if 'reserve_expires_at' not in {r[1] for r in db.execute('PRAGMA table_info(orders)')}:
        db.execute('ALTER TABLE orders ADD COLUMN reserve_expires_at INTEGER')
    db.execute('''CREATE TABLE IF NOT EXISTS click_transactions(
        id INTEGER PRIMARY KEY, click_trans_id TEXT UNIQUE NOT NULL,
        payment_id INTEGER NOT NULL, amount INTEGER NOT NULL,
        status TEXT NOT NULL, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL)''')


def signature(form, secret):
    keys = ['click_trans_id', 'service_id']
    text = ''.join(form[k] for k in keys) + secret + form['merchant_trans_id']
    if form['action'] == '1': text += form['merchant_prepare_id']
    text += form['amount'] + form['action'] + form['sign_time']
    # MD5 is mandated by Click Shop API; it is not used for password storage.
    return hashlib.md5(text.encode()).hexdigest()


def reply(form, code, identifier=0):
    notes = {0:'Success', -1:'SIGN CHECK FAILED', -2:'Incorrect amount',
             -3:'Action not found', -4:'Already paid', -5:'Order not found',
             -6:'Transaction not found', -8:'Invalid request', -9:'Transaction cancelled'}
    return {'click_trans_id':form.get('click_trans_id',''),
            'merchant_trans_id':form.get('merchant_trans_id',''),
            'merchant_prepare_id':identifier, 'merchant_confirm_id':identifier,
            'error':code, 'error_note':notes[code]}


def expire(db, change_status, now=None):
    """Release only expired unpaid Click orders, in the caller's write transaction."""
    now = int(time.time()) if now is None else now
    orders = db.execute("""SELECT o.* FROM orders o WHERE o.reserve_expires_at<=?
        AND o.status IN ('new','confirmed','warehouse')
        AND EXISTS(SELECT 1 FROM payments p WHERE p.order_id=o.id AND p.provider='click' AND p.status='pending')
        AND NOT EXISTS(SELECT 1 FROM payments p WHERE p.order_id=o.id AND p.status IN ('paid','refunded','refund_pending'))""", (now,)).fetchall()
    for order in orders:
        payment = db.execute("SELECT id FROM payments WHERE order_id=? AND provider='click' AND status='pending'", (order['id'],)).fetchone()
        change_status(db, order, 'cancelled', None, 'Click reservation expired')
        db.execute("INSERT INTO payment_events(payment_id,old_status,new_status,amount,actor_id,reference,created_at) VALUES(?,'pending','cancelled',0,NULL,'click:expiry',?)", (payment['id'],now))
        db.execute("UPDATE click_transactions SET status='cancelled',updated_at=? WHERE payment_id=? AND status='prepared'", (now,payment['id']))
    return len(orders)


def callback(db, form, action, service_id, secret, change_status):
    """Caller must BEGIN IMMEDIATE. Authentication precedes ALL mutations."""
    fields = {'click_trans_id','service_id','merchant_trans_id','amount','action',
              'error','error_note','sign_time','sign_string','click_paydoc_id'}
    if action == '1': fields.add('merchant_prepare_id')
    if not fields <= form.keys() or any(not isinstance(form[k],str) or len(form[k])>200 for k in fields):
        return reply(form,-8)
    if form['action'] != action: return reply(form,-3)
    for key in ('click_trans_id','service_id','merchant_trans_id','click_paydoc_id'):
        if not re.fullmatch(r'[1-9][0-9]{0,17}',form[key]): return reply(form,-8)
    if action == '1' and not re.fullmatch(r'[1-9][0-9]{0,17}',form['merchant_prepare_id']): return reply(form,-6)
    if not re.fullmatch(r'-?[0-9]{1,8}',form['error']): return reply(form,-8)
    if (not re.fullmatch(r'[a-fA-F0-9]{32}',form['sign_string'])
            or form['service_id'] != service_id
            or not hmac.compare_digest(signature(form,secret),form['sign_string'].lower())):
        return reply(form,-1)
    if not re.fullmatch(r'[0-9]{1,12}(\.[0-9]{1,2})?',form['amount']): return reply(form,-2)
    amount = int(Decimal(form['amount'])*100)
    payment = db.execute("SELECT * FROM payments WHERE order_id=? AND provider='click' ORDER BY id DESC LIMIT 1", (int(form['merchant_trans_id']),)).fetchone()
    if not payment: return reply(form,-5)
    order = db.execute('SELECT * FROM orders WHERE id=?',(payment['order_id'],)).fetchone()
    if amount != payment['amount'] or amount != order['total']: return reply(form,-2)
    transaction = db.execute('SELECT * FROM click_transactions WHERE click_trans_id=?',(form['click_trans_id'],)).fetchone()
    if transaction and (transaction['payment_id'] != payment['id'] or transaction['amount'] != amount): return reply(form,-6)
    if action == '1' and (not transaction or transaction['id'] != int(form['merchant_prepare_id'])): return reply(form,-6)
    identifier = transaction['id'] if transaction else 0
    if db.execute("SELECT 1 FROM payments WHERE order_id=? AND status IN ('paid','refunded','refund_pending')",(order['id'],)).fetchone():
        return reply(form,-4,identifier)
    if payment['status'] != 'pending' or order['status']=='cancelled': return reply(form,-9,identifier)
    # A deadline must be deliberately assigned when the future checkout adapter creates an order.
    if not order['reserve_expires_at']: return reply(form,-8,identifier)
    now = int(time.time())
    if order['reserve_expires_at'] <= now:
        expire(db,change_status,now)
        return reply(form,-9,identifier)
    if action == '0':
        if int(form['error']) != 0: return reply(form,-9,identifier)
        if not transaction:
            identifier = db.execute("INSERT INTO click_transactions(click_trans_id,payment_id,amount,status,created_at,updated_at) VALUES(?,?,?,'prepared',?,?)", (form['click_trans_id'],payment['id'],amount,now,now)).lastrowid
        return reply(form,0,identifier)
    if int(form['error']) < 0:
        if order['status'] not in ('new','confirmed','warehouse'): return reply(form,-8,identifier)
        change_status(db,order,'cancelled',None,'Click provider cancellation')
        db.execute("UPDATE click_transactions SET status='cancelled',updated_at=? WHERE payment_id=?",(now,payment['id']))
        db.execute("INSERT INTO payment_events(payment_id,old_status,new_status,amount,actor_id,reference,created_at) VALUES(?,'pending','cancelled',0,NULL,?,?)",(payment['id'],'click:'+form['click_trans_id'],now))
        return reply(form,-9,identifier)
    if int(form['error']) != 0: return reply(form,-8,identifier)
    db.execute("UPDATE payments SET status='paid',paid_at=?,updated_at=?,external_id=? WHERE id=?",(now,now,form['click_trans_id'],payment['id']))
    db.execute("UPDATE click_transactions SET status='paid',updated_at=? WHERE id=?",(now,identifier))
    db.execute("INSERT INTO payment_events(payment_id,old_status,new_status,amount,actor_id,reference,created_at) VALUES(?,'pending','paid',?,NULL,?,?)",(payment['id'],amount,'click:'+form['click_trans_id'],now))
    return reply(form,0,identifier)


def sweep(db_path, change_status):
    """Expiry without callbacks; the server invokes this only when Click is enabled."""
    with sqlite3.connect(db_path) as db:
        db.row_factory=sqlite3.Row
        db.execute('BEGIN IMMEDIATE')
        return expire(db,change_status)


def handle(handler, path, db_path, change_status):
    if not enabled(): return handler.send_error(404)
    if handler.headers.get('Content-Type','').split(';')[0] != 'application/x-www-form-urlencoded':
        return handler.send_json(400,{'error':-8,'error_note':'Invalid request'})
    from urllib.parse import parse_qs
    try:
        length = int(handler.headers.get('Content-Length','0'))
        if not 0 < length <= 8192: raise ValueError()
        values = parse_qs(handler.rfile.read(length).decode('utf-8'),keep_blank_values=True,strict_parsing=True)
        if any(len(v)!=1 for v in values.values()): raise ValueError()
        form = {k:v[0] for k,v in values.items()}
    except (ValueError,UnicodeError):
        handler.close_connection = True
        return handler.send_json(400,{'error':-8,'error_note':'Invalid request'})
    with sqlite3.connect(db_path) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN IMMEDIATE')
        result = callback(db,form,'0' if path.endswith('/prepare') else '1',os.environ['HAO_CLICK_SERVICE_ID'],os.environ['HAO_CLICK_SECRET'],change_status)
    return handler.send_json(200,result)
