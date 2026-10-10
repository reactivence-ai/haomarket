"""Ten-minute real HTTP soak, existing customer, writes only in a fresh DB copy."""
import concurrent.futures as futures
import ctypes
from ctypes import wintypes
import http.cookiejar
import http.client
import json
import os
from pathlib import Path
import re
import socket
import sqlite3
import subprocess
import sys
import threading
import time
import urllib.request
import urllib.parse
import urllib.error
from test_p0 import NoRedirect

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'.audit/action-browser-20261010-090539'

class Counters(ctypes.Structure):
    _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ('PeakWorkingSetSize','WorkingSetSize','QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage','QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]

def memory(pid):
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    psapi=ctypes.WinDLL('psapi',use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
    h=kernel.OpenProcess(0x410,False,pid);c=Counters();c.cb=ctypes.sizeof(c)
    try:
        if not h or not psapi.GetProcessMemoryInfo(h,ctypes.byref(c),c.cb):raise OSError('Memory sampling failed')
        return c.WorkingSetSize
    finally:
        if h:kernel.CloseHandle(h)

def main():
    target=ROOT/'.audit'/('service-soak-'+str(int(time.time())));target.mkdir()
    dbpath=target/'haomarket.db';run=target/'run';state=target/'runtime.sqlite'
    with sqlite3.connect((SOURCE/'haomarket.db').as_uri()+'?mode=ro',uri=True) as a,sqlite3.connect(dbpath) as b:a.backup(b)
    with sqlite3.connect(dbpath) as db:
        users=db.execute('SELECT * FROM users ORDER BY id').fetchall()
        before=db.execute('SELECT COALESCE(MAX(id),0) FROM orders').fetchone()[0]
        vid=db.execute('SELECT id FROM product_variants WHERE product_id=22 AND active=1 LIMIT 1').fetchone()[0]
        slug=db.execute('SELECT slug FROM catalog_products WHERE id=22').fetchone()[0]
        db.execute('UPDATE product_variants SET stock=1000,reserved=0 WHERE id=?',(vid,))
        rid=db.execute("INSERT INTO delivery_regions(name) VALUES('Soak Test Region')").lastrowid
        mid=db.execute("INSERT INTO delivery_methods(region_id,name,fee,eta) VALUES(?,'Isolated soak delivery',0,'Test only')",(rid,)).lastrowid
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    base=f'http://127.0.0.1:{port}';envfile=target/'test.env'
    envfile.write_text('\n'.join(k+'='+str(v) for k,v in dict(HAO_DB_PATH=dbpath,HAO_STATE_PATH=state,HAO_RUN_DIR=run,HAO_PORT=port,HAO_BASE_URL=base,HAO_COOKIE_SECURE=0,HAO_CLICK_ENABLED=0,HAO_CLICK_HOSTED_ENABLED=0,HAO_SEED_DEMO=0,HAO_MAIL_MODE='disabled',HAO_HTTP_THREADS=4).items()),encoding='utf-8')
    env={k:v for k,v in os.environ.items() if not k.startswith('HAO_')}
    with (target/'startup.log').open('wb') as log:
        process=subprocess.Popen([sys.executable,'-B','tools/run_service.py','--env',str(envfile),'--profile','lan'],cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    def client(peer='127.0.0.1'):
        class LocalSource(urllib.request.HTTPHandler):
            def http_open(self,request):
                return self.do_open(lambda host,**kw:http.client.HTTPConnection(host,source_address=(peer,0),**kw),request)
        return urllib.request.build_opener(LocalSource(),urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
    def req(c,path,data=None):
        try:r=c.open(urllib.request.Request(base+path,data=urllib.parse.urlencode(data).encode() if data is not None else None),timeout=30)
        except urllib.error.HTTPError as e:r=e
        with r:return r.status,r.read().decode('utf-8',errors='replace')
    samples=[];stop=threading.Event();result={}
    try:
        for _ in range(100):
            try:
                if req(client(),'/healthz')[0]==200:break
            except OSError:pass
            assert process.poll() is None,'Startup failed';time.sleep(.1)
        else:raise AssertionError('Not ready')
        server_pid=json.loads((run/'run.json').read_text())['pid']
        text=(SOURCE/'LOGIN.txt').read_text(encoding='utf-8')
        email=re.search(r'Email: (.+)',text)[1].strip();password=re.search(r'Password: (.+)',text)[1].strip()
        clients=[];tokens=[]
        for i in range(8):
            c=client('127.0.0.'+str(i+2));token=json.loads(req(c,'/sessiya-tokeni')[1])['csrf']
            assert req(c,'/kirish',dict(_token=token,email=email,password=password))[0]==303
            clients.append(c);tokens.append(json.loads(req(c,'/sessiya-tokeni')[1])['csrf'])
        def monitor():
            while not stop.is_set():
                samples.append(dict(seconds=round(time.monotonic()-started,2),working_set_bytes=memory(server_pid)))
                stop.wait(5)
        barrier=threading.Barrier(8)
        def load(i):
            c=clients[i];token=tokens[i];lat=[];bad=[];orders=0;barrier.wait();until=time.monotonic()+600;next_order=0;n=0
            def hit(path,data=None,expected=(200,)):
                t=time.monotonic()
                try:
                    code,body=req(c,path,data)
                    if code not in expected:bad.append({'route':path.split('?')[0],'status':code})
                    return code,body
                except Exception as e:bad.append({'kind':type(e).__name__});return 0,''
                finally:lat.append((time.monotonic()-t)*1000)
            while time.monotonic()<until:
                hit(['/katalog',f'/mahsulot/{slug}-22','/savat'][n%3]);n+=1
                if time.monotonic()>=next_order:
                    code,_=hit('/savat/22',dict(_token=token,quantity=1,variant_id=vid),expected=(200,303))
                    fields=dict(_token=token,address_choice='new',shipping_address='Isolated soak street 1',customer_name='Local soak test',customer_phone='+998900000001',payment_method='cash',delivery_region='Soak Test Region',delivery_method=mid)
                    code,page=hit('/rasmiylashtirish',{**fields,'checkout_action':'quote'})
                    match=re.search(r'name="delivery_quote" value="([^"]+)"',page)
                    if match:
                        fields['delivery_quote']=match[1]
                        code,_=hit('/rasmiylashtirish',fields,expected=(303,))
                        if code==303:orders+=1
                        hit('/rasmiylashtirish',fields,expected=(303,409))
                    else:bad.append({'kind':'quote_missing'})
                    next_order=time.monotonic()+65
            return lat,bad,orders
        started=time.monotonic();watch=threading.Thread(target=monitor);watch.start()
        with futures.ThreadPoolExecutor(8) as pool:results=list(pool.map(load,range(8)))
        duration=time.monotonic()-started;stop.set();watch.join()
        lat=sorted(v for r in results for v in r[0]);bad=[v for r in results for v in r[1]];expected=sum(r[2] for r in results)
        with sqlite3.connect(dbpath) as db:
            actual=db.execute('SELECT COUNT(*) FROM orders WHERE id>?',(before,)).fetchone()[0]
            stock,reserved=db.execute('SELECT stock,reserved FROM product_variants WHERE id=?',(vid,)).fetchone()
            quantity=db.execute('SELECT COALESCE(SUM(quantity),0) FROM order_items WHERE order_id>? AND variant_id=?',(before,vid)).fetchone()[0]
            intact=db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            accounts_same=db.execute('SELECT * FROM users ORDER BY id').fetchall()==users
        lines=[json.loads(l) for p in run.glob('service.log*') for l in p.read_text(encoding='utf-8').splitlines()]
        sqlite_errors=[l for l in lines if l.get('sqlite_code') in (5,6)]
        result=dict(parallel_clients=8,waitress_threads=4,duration_seconds=round(duration,2),requests=len(lat),p95_ms=round(lat[int(len(lat)*.95)],2),p99_ms=round(lat[int(len(lat)*.99)],2),errors=bad,working_set_mb={'start':round(samples[0]['working_set_bytes']/2**20,2),'end':round(samples[-1]['working_set_bytes']/2**20,2),'peak':round(max(s['working_set_bytes'] for s in samples)/2**20,2)},sqlite_busy_locked_errors=len(sqlite_errors),expected_orders=expected,actual_orders=actual,stock=stock,reserved=reserved,ordered_quantity=quantity,integrity=intact,accounts_unchanged=accounts_same,base=base)
        result['passed']=not bad and duration>=600 and actual==expected and stock==1000 and reserved==quantity==expected and intact and accounts_same and not sqlite_errors
        (target/'memory.json').write_text(json.dumps(samples,indent=2));(target/'result.json').write_text(json.dumps(result,indent=2))
        print(json.dumps(result));print('Evidence: '+str(target.relative_to(ROOT)),flush=True)
        assert result['passed']
    finally:
        stop.set()
        if process.poll() is None:(run/'stop.request').touch();process.wait(timeout=90)

if __name__=='__main__':main()
