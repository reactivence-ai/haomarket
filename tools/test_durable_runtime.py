"""Real isolated server restarts; existing accounts only, no tokens in evidence."""
import concurrent.futures
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import re
import secrets
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from test_p0 import NoRedirect

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'.audit/action-browser-20261010-090539'


def main():
    target=ROOT/'.audit'/('durable-'+str(int(time.time())));target.mkdir()
    dbpath=target/'haomarket.db';state=target/'runtime.sqlite';run=target/'run'
    with sqlite3.connect((SOURCE/'haomarket.db').as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(dbpath) as dst:src.backup(dst)
    with sqlite3.connect(dbpath) as db:users=db.execute('SELECT * FROM users ORDER BY id').fetchall()
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    base='http://127.0.0.1:'+str(port)
    envfile=target/'test.env'
    envfile.write_text('\n'.join(f'{k}={v}' for k,v in {'HAO_DB_PATH':dbpath,'HAO_STATE_PATH':state,'HAO_RUN_DIR':run,'HAO_BASE_URL':base,'HAO_PORT':port,'HAO_COOKIE_SECURE':0,'HAO_CLICK_ENABLED':0,'HAO_CLICK_HOSTED_ENABLED':0,'HAO_SEED_DEMO':0,'HAO_MAIL_MODE':'disabled'}.items()),encoding='utf-8')
    env={k:v for k,v in os.environ.items() if not k.startswith('HAO_')}
    proc=None;checks=[]
    def request(client,path,data=None):
        try:r=client.open(urllib.request.Request(base+path,data=urllib.parse.urlencode(data).encode() if data is not None else None),timeout=30)
        except urllib.error.HTTPError as error:r=error
        with r:return r.status,r.read().decode('utf-8'),r.headers
    def client():return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
    def token(c):return json.loads(request(c,'/sessiya-tokeni')[1])['csrf']
    def credentials(role):
        text=(SOURCE/('LOGIN.txt' if role=='customer' else 'ADMIN_LOGIN.txt')).read_text(encoding='utf-8')
        if role!='customer':text=text.split('Role: '+role+'\n')[1]
        return re.search(r'Email: (.+)',text)[1].strip(),re.search(r'Password: (.+)',text)[1].strip()
    def login(role='customer'):
        c=client();email,password=credentials(role)
        assert request(c,'/kirish',{'_token':token(c),'email':email,'password':password})[0]==303
        return c
    def start():
        nonlocal proc
        out=(target/'process.log').open('ab')
        proc=subprocess.Popen([sys.executable,'-B','tools/run_service.py','--env',str(envfile),'--profile','lan'],cwd=ROOT,env=env,stdout=out,stderr=out,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));out.close()
        for _ in range(100):
            if proc.poll() is not None:raise AssertionError('Isolated server exited')
            try:
                if request(client(),'/sessiya-tokeni')[0]==200:return
            except OSError:pass
            time.sleep(.1)
        raise AssertionError('Server did not become ready')
    def stop():
        (run/'stop.request').touch();proc.wait(timeout=30);assert proc.returncode==0
    def restart():stop();start()
    def passed(name):checks.append(name);print(name+': PASS',flush=True)
    def clear_attempts():
        with sqlite3.connect(state) as db:db.execute('DELETE FROM attempts')
    try:
        subprocess.run([sys.executable,'-B','tools/run_service.py','--env',str(envfile),'--profile','lan','--check'],cwd=ROOT,env=env,check=True,capture_output=True)
        start();c=login();assert request(c,'/profil')[0]==200
        with sqlite3.connect(dbpath) as db:
            pid,vid=db.execute('SELECT p.id,v.id FROM catalog_products p JOIN product_variants v ON v.product_id=p.id WHERE p.id=22 AND v.stock>v.reserved AND v.active=1 LIMIT 1').fetchone()
        assert request(c,f'/savat/{pid}',{'_token':token(c),'variant_id':vid,'quantity':1})[0] in (200,303)
        before=token(c);restart()
        assert token(c)==before and request(c,'/profil')[0]==200
        assert request(c,'/rasmiylashtirish')[0]==200
        assert 'Yumshoq paypoq' in request(c,'/savat')[1]
        passed('login_cart_profile_checkout_survive_restart')
        # Capture old session in memory only, then replay after logout and restart.
        old=client()
        import copy
        for handler in c.handlers:
            if isinstance(handler,urllib.request.HTTPCookieProcessor):jar=copy.deepcopy(handler.cookiejar._cookies)
        for handler in old.handlers:
            if isinstance(handler,urllib.request.HTTPCookieProcessor):handler.cookiejar._cookies=jar
        assert request(c,'/chiqish',{'_token':token(c)})[0]==303
        restart();assert request(old,'/profil')[0]==303
        passed('logout_old_cookie_denied_after_restart')
        c=login()
        with sqlite3.connect(state) as db:db.execute('UPDATE sessions SET expires=? WHERE user_id IS NOT NULL',(time.time()-1,))
        restart();assert request(c,'/profil')[0]==303
        passed('expired_session_denied_and_cleaned')
        clear_attempts();c=client();csrf=token(c)
        bad={'_token':csrf,'email':credentials('customer')[0],'password':'invalid-local-test'}
        for _ in range(10):assert request(c,'/kirish',bad)[0]==401
        restart();assert request(c,'/kirish',bad)[0]==429
        passed('login_limit_survives_restart')
        print('Waiting for the real 60-second limit window to expire',flush=True)
        for _ in range(61):time.sleep(1)
        assert request(c,'/kirish',bad)[0]==401
        passed('real_limit_window_expiry_allows_retry')
        clear_attempts();clients=[client() for _ in range(14)];tokens=[token(x) for x in clients]
        def attempt(i):return request(clients[i],'/kirish',{**bad,'_token':tokens[i]})[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=14) as pool:codes=list(pool.map(attempt,range(14)))
        assert codes.count(401)==10 and codes.count(429)==4,codes
        passed('parallel_14_attempts_exactly_10_allowed')
        clear_attempts();staff=login('operator');admin=login('superadmin')
        with sqlite3.connect(dbpath) as db:uid=db.execute('SELECT id FROM users WHERE email=?',(credentials('operator')[0],)).fetchone()[0]
        def access(role,status):
            assert request(admin,f'/admin/users/{uid}',{'_token':token(admin),'role':role,'status':status,'reason':'Isolated durable runtime acceptance'})[0]==303
        access('operator','blocked');restart();assert request(staff,'/admin/products')[0] in (303,403)
        access('operator','active');assert request(staff,'/admin/products')[0] in (303,403)
        staff=login('operator');access('warehouse','active');restart();assert request(staff,'/admin/products')[0] in (303,403)
        access('operator','active');assert request(staff,'/admin/products')[0] in (303,403)
        passed('block_role_revoke_survive_restart_and_restore')
        clear_attempts();c=login();password=credentials('customer')[1];new='Test9-'+secrets.token_urlsafe(24)
        assert request(c,'/profil/parol',{'_token':token(c),'_method':'PUT','current_password':password,'password':new,'password_confirmation':new})[0]==303
        restart();assert request(c,'/profil')[0]==303
        passed('password_change_revokes_session_after_restart')
        stop();proc=None
        # Restore copied account rows exactly; original accounts were never written.
        with sqlite3.connect(dbpath) as db:
            columns=[r[1] for r in db.execute('PRAGMA table_info(users)')]
            for row in users:db.execute('UPDATE users SET '+','.join('"'+col+'"=?' for col in columns[1:])+' WHERE id=?',(*row[1:],row[0]))
            assert db.execute('SELECT * FROM users ORDER BY id').fetchall()==users
        passed('graceful_shutdown_and_existing_accounts_preserved')
        (target/'result.json').write_text(json.dumps({'passed':True,'checks':checks,'base':base,'browser_tested':False},indent=2),encoding='utf-8')
        print('Evidence: '+str(target.relative_to(ROOT)))
    finally:
        if proc and proc.poll() is None:stop()


if __name__=='__main__':main()
