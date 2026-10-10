"""Measured local load and real trusted/untrusted proxy sockets; copied data only."""
import concurrent.futures
import http.client
import http.cookiejar
import json
import os
from pathlib import Path
import re
import secrets
import socket
import sqlite3
import statistics
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from test_p0 import NoRedirect

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'.audit/action-browser-20261010-090539'


def main():
    target=ROOT/'.audit'/('http-capacity-'+str(int(time.time())));target.mkdir()
    dbpath=target/'haomarket.db'
    with sqlite3.connect((SOURCE/'haomarket.db').as_uri()+'?mode=ro',uri=True) as a,sqlite3.connect(dbpath) as b:a.backup(b)
    env={k:v for k,v in os.environ.items() if not k.startswith('HAO_')}
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    base='http://127.0.0.1:'+str(port);run=target/'run';state=target/'runtime.sqlite';config=target/'test.env'
    values={'HAO_DB_PATH':str(dbpath),'HAO_STATE_PATH':str(state),'HAO_RUN_DIR':str(run),'HAO_PORT':str(port),'HAO_BASE_URL':base,'HAO_COOKIE_SECURE':'0','HAO_CLICK_ENABLED':'0','HAO_CLICK_HOSTED_ENABLED':'0','HAO_SEED_DEMO':'0','HAO_MAIL_MODE':'disabled','HAO_HTTP_THREADS':'4'}
    process=None;result={}
    def start(profile='lan'):
        nonlocal process
        config.write_text('\n'.join(k+'='+v for k,v in values.items()),encoding='utf-8')
        with (target/'process.log').open('ab') as log:process=subprocess.Popen([sys.executable,'-B','tools/run_service.py','--env',str(config),'--profile',profile],cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        for _ in range(100):
            if (run/'run.json').exists():return
            if process.poll() is not None:raise AssertionError('Server startup failed')
            time.sleep(.1)
        raise AssertionError('Startup timeout')
    def stop():
        (run/'stop.request').touch();process.wait(timeout=45);assert process.returncode==0
    def get(c,route,data=None):
        try:r=c.open(urllib.request.Request(base+route,data=urllib.parse.urlencode(data).encode() if data else None),timeout=20)
        except urllib.error.HTTPError as error:r=error
        with r:return r.status,r.read(),r.headers
    def client():return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
    def login():
        c=client();csrf=json.loads(get(c,'/sessiya-tokeni')[1])['csrf']
        text=(SOURCE/'LOGIN.txt').read_text(encoding='utf-8')
        assert get(c,'/kirish',{'_token':csrf,'email':re.search(r'Email: (.+)',text)[1].strip(),'password':re.search(r'Password: (.+)',text)[1].strip()})[0]==303
        return c
    try:
        start();clients=[login() for _ in range(8)]
        barrier=threading.Barrier(8);latencies=[];codes=[];errors=[]
        def load(i):
            barrier.wait();until=time.monotonic()+30;sample=[];status=[];fail=0;n=0
            routes=['/profil','/savat','/katalog','/assets/photo-pending.svg','/sw.js']
            while time.monotonic()<until:
                before=time.monotonic()
                try:code,_,_=get(clients[i],routes[n%len(routes)]);status.append(code)
                except Exception:fail+=1
                sample.append((time.monotonic()-before)*1000);n+=1
            return sample,status,fail
        started=time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            for samples,status,fail in pool.map(load,range(8)):latencies.extend(samples);codes.extend(status);errors.append(fail)
        duration=time.monotonic()-started;ordered=sorted(latencies)
        result['load']={'parallel_clients':8,'accounts':'same existing customer, eight independent sessions','waitress_threads':4,'duration_seconds':round(duration,2),'requests':len(latencies),'requests_per_second':round(len(latencies)/duration,2),'latency_ms':{'mean':round(statistics.mean(latencies),2),'p50':round(ordered[int(len(ordered)*.5)],2),'p95':round(ordered[int(len(ordered)*.95)],2),'p99':round(ordered[int(len(ordered)*.99)],2),'max':round(max(latencies),2)},'http_errors':sum(c!=200 for c in codes),'transport_errors':sum(errors)}
        assert result['load']['http_errors']==0 and sum(errors)==0
        print('Measured 8-client load: PASS',flush=True)
        csrf=json.loads(get(clients[0],'/sessiya-tokeni')[1])['csrf']
        email=re.search(r'Email: (.+)',(SOURCE/'LOGIN.txt').read_text(encoding='utf-8'))[1].strip()
        with sqlite3.connect(dbpath) as db:name,email,phone=db.execute('SELECT name,email,phone FROM users WHERE email=?',(email,)).fetchone()
        fields={'_token':csrf,'_method':'PATCH','name':name,'email':email,'phone':phone}
        with sqlite3.connect(dbpath) as locked:
            locked.execute('BEGIN IMMEDIATE')
            with concurrent.futures.ThreadPoolExecutor(2) as pool:
                pending=pool.submit(get,clients[0],'/profil',fields);time.sleep(.3);assert not pending.done()
                stopping=pool.submit(stop);time.sleep(.4);locked.commit()
                assert pending.result()[0]==303;stopping.result()
        start();assert get(clients[0],'/profil')[0]==200
        result['drain_with_db_lock_and_restart']=True
        stop()
        values.update(HAO_BASE_URL='https://example.test',HAO_COOKIE_SECURE='1',HAO_APP_SECRET=secrets.token_hex(32),HAO_TRUSTED_PROXY='127.0.0.2')
        start('https-staging')
        def proxy(peer,host='example.test',proto='https',xff='203.0.113.9',method='GET',body=None,cookie=None):
            c=http.client.HTTPConnection('127.0.0.1',port,source_address=(peer,0),timeout=10)
            headers={'Host':host,'X-Forwarded-Proto':proto,'X-Forwarded-For':xff}
            if cookie:headers['Cookie']=cookie
            if body is not None:headers['Content-Type']='application/x-www-form-urlencoded'
            c.request(method,'/sessiya-tokeni' if method=='GET' else '/kirish',body=body,headers=headers)
            r=c.getresponse();answer=(r.status,r.read(),dict(r.getheaders()));c.close();return answer
        assert proxy('127.0.0.1')[0]==400
        assert proxy('127.0.0.2',proto='http')[0]==400
        assert proxy('127.0.0.2',host='spoof.invalid')[0]==400
        code,body,headers=proxy('127.0.0.2');assert code==200 and '; Secure' in headers['Set-Cookie']
        csrf=json.loads(body)['csrf'];cookie=headers['Set-Cookie'].split(';')[0]
        data=urllib.parse.urlencode({'_token':csrf,'email':'invalid@example.invalid','password':'wrong'})
        assert proxy('127.0.0.2',method='POST',body=data,cookie=cookie)[0]==401
        import hashlib
        expected=hashlib.sha256(json.dumps(('203.0.113.9','/kirish')).encode()).hexdigest()
        with sqlite3.connect(state) as db:assert db.execute('SELECT COUNT(*) FROM attempts WHERE key=?',(expected,)).fetchone()[0]==1
        result['proxy']={'untrusted_spoof_rejected':True,'trusted_https_secure_cookie':True,'wrong_host_rejected':True,'wrong_scheme_rejected':True,'forwarded_client_used_for_limit':True,'real_tls_tested':False}
        stop();process=None
        result['passed']=True;(target/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps(result,indent=2));print('Evidence: '+str(target.relative_to(ROOT)))
    finally:
        if process and process.poll() is None:stop()


if __name__=='__main__':main()
