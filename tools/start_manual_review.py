"""Start localhost review with a database COPY. Credentials stay under ignored .audit/."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parent.parent

def fingerprint(db):
    return {name:hashlib.sha256(repr(db.execute('SELECT * FROM "'+name+'" ORDER BY rowid').fetchall()).encode()).hexdigest() for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=0)
    parser.add_argument('--staff',action='store_true',help='Create synthetic internal staff accounts only in the new copied DB')
    args=parser.parse_args()
    fixture=ROOT/'.audit'/('manual-'+time.strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2))
    fixture.mkdir(parents=True)
    with contextlib.closing(sqlite3.connect((ROOT/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as src, contextlib.closing(sqlite3.connect(fixture/'haomarket.db')) as dst:
        src.backup(dst)
        (fixture/'original-fingerprint.json').write_text(json.dumps(fingerprint(src)))
    # Original DB has no preview provenance; record that explicitly for startup.
    (fixture/'presentation.json').write_text(json.dumps({'database':str((fixture/'haomarket.db').resolve())}),encoding='utf-8')
    password=secrets.token_urlsafe(20)
    email='ui-'+secrets.token_hex(6)+'@example.test'
    salt=secrets.token_bytes(16)
    staff_logins=[]
    with contextlib.closing(sqlite3.connect(fixture/'haomarket.db')) as db:
        phone='+99899'+str(secrets.randbelow(10_000_000)).zfill(7)
        while db.execute('SELECT 1 FROM users WHERE phone=?',(phone,)).fetchone():
            phone='+99899'+str(secrets.randbelow(10_000_000)).zfill(7)
        uid=db.execute('INSERT INTO users(name,email,phone,password_hash,salt,created_at,email_verified_at) VALUES(?,?,?,?,?,?,?)',('UI Sinov',email,phone,hashlib.pbkdf2_hmac('sha256',password.encode(),salt,310000),salt,int(time.time()),int(time.time()))).lastrowid
        if args.staff:
            for role in ('superadmin','product_admin','operator','warehouse'):
                staff_email=role+'-'+secrets.token_hex(6)+'@example.test'
                staff_password='Test9-'+secrets.token_urlsafe(24)
                staff_salt=secrets.token_bytes(16)
                while True:
                    staff_phone='+99899'+str(secrets.randbelow(10_000_000)).zfill(7)
                    if not db.execute('SELECT 1 FROM users WHERE phone=?',(staff_phone,)).fetchone():break
                db.execute('INSERT INTO users(name,email,phone,password_hash,salt,created_at,email_verified_at,role) VALUES(?,?,?,?,?,?,?,?)',
                           ('UI '+role,staff_email,staff_phone,hashlib.pbkdf2_hmac('sha256',staff_password.encode(),staff_salt,310000),staff_salt,int(time.time()),int(time.time()),role))
                staff_logins.append('Role: '+role+'\nEmail: '+staff_email+'\nPassword: '+staff_password+'\n')
        for label,street,default in [('Sinov uy','Sinov kochasi 100',1),('Sinov ish','Sinov kochasi 200',0)]:
            db.execute('INSERT INTO addresses(user_id,label,recipient_name,phone,region,district,street,is_default,created_at) VALUES(?,?,?,?,?,?,?,?,?)',(uid,label,'UI Sinov',phone,'Sinov shahar','Sinov tuman',street,default,int(time.time())))
        products=[]
        for name,slug,category,price in [('UITEST Basic','uitest-basic','Erkaklar kiyimi',100000),('UITEST Plus','uitest-plus','Ayollar kiyimi',150000)]:
            slug+='-'+secrets.token_hex(3)
            pid=db.execute('INSERT INTO catalog_products(name,slug,category,price,image,active,created_at,updated_at) VALUES(?,?,?,?,?,1,?,?)',(name,slug,category,price*100,'/assets/products/demo/hao-0001.webp',int(time.time()),int(time.time()))).lastrowid
            for size,color in [('M','Oq'),('L','Kok')]:
                db.execute('INSERT INTO product_variants(product_id,size,color,stock,reserved) VALUES(?,?,?,?,0)',(pid,size,color,50))
            db.execute('INSERT INTO inventory(product_id,stock,updated_at) VALUES(?,100,?)',(pid,int(time.time())))
            products.append({'id':pid,'name':name,'path':f'/mahsulot/{slug}-{pid}'})
        db.commit()
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',args.port));port=sock.getsockname()[1]
    base=f'http://127.0.0.1:{port}'
    env=os.environ.copy()
    env.update(HAO_ENV_FILE=str(fixture/'absent.env'),HAO_DB_PATH=str(fixture/'haomarket.db'),HAO_PORT=str(port),HAO_BASE_URL=base,HAO_SEED_DEMO='0',HAO_MAIL_MODE='disabled',HAO_PAYMENT_MODE='disabled',HAO_COOKIE_SECURE='0',HAO_APP_SECRET=secrets.token_hex(32),PYTHONDONTWRITEBYTECODE='1')
    with (fixture/'server.log').open('wb') as log:
        process=subprocess.Popen([sys.executable,'-B',str(ROOT/'server.py')],cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:
        for _ in range(80):
            if process.poll() is not None:raise RuntimeError('Test server stopped; inspect the ignored fixture log locally.')
            try:
                with urllib.request.urlopen(base+'/katalog',timeout=1) as response:
                    if response.status==200:break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('Test server did not become ready')
    except Exception:
        process.terminate();process.wait(timeout=5);raise
    (fixture/'LOGIN.txt').write_text('SYNTHETIC LOCAL TEST ACCOUNT ONLY\nURL: '+base+'/kirish\nEmail: '+email+'\nPassword: '+password+'\n',encoding='utf-8')
    if staff_logins:
        (fixture/'ADMIN_LOGIN.txt').write_text('SYNTHETIC STAFF ACCOUNTS - COPIED DB ONLY\nURL: '+base+'/kirish?next=/admin\n\n'+'\n'.join(staff_logins),encoding='utf-8')
    metadata={'base':base,'pid':process.pid,'fixture':str(fixture),'products':products,'test_user_id':uid}
    (fixture/'run.json').write_text(json.dumps(metadata,indent=2))
    print(json.dumps({k:v for k,v in metadata.items() if k!='test_user_id'},indent=2))
    print('Login credentials: '+str(fixture/'LOGIN.txt'))
    if staff_logins:print('Staff login credentials: '+str(fixture/'ADMIN_LOGIN.txt'))

if __name__=='__main__':main()
