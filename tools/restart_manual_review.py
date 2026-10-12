"""Restart an existing isolated Windows review fixture without creating accounts."""
import argparse
import contextlib
import ctypes as c
from ctypes import wintypes as w
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parent.parent


def process_environment(pid):
    """Read only our explicitly selected process; never print its secrets."""
    kernel=c.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];kernel.OpenProcess.restype=w.HANDLE
    kernel.ReadProcessMemory.argtypes=[w.HANDLE,c.c_void_p,c.c_void_p,c.c_size_t,c.POINTER(c.c_size_t)]
    kernel.CloseHandle.argtypes=[w.HANDLE]
    handle=kernel.OpenProcess(0x410,False,pid)
    if not handle:raise RuntimeError('Cannot inspect the selected review process')
    try:
        ntdll=c.WinDLL('ntdll');ntdll.NtQueryInformationProcess.argtypes=[w.HANDLE,w.ULONG,c.c_void_p,w.ULONG,c.POINTER(w.ULONG)]
        info=(c.c_void_p*6)();size=w.ULONG()
        if ntdll.NtQueryInformationProcess(handle,0,c.byref(info),c.sizeof(info),c.byref(size))!=0:raise RuntimeError('Process query failed')
        def read(address,size):
            buf=c.create_string_buffer(size);count=c.c_size_t()
            if not kernel.ReadProcessMemory(handle,address,buf,size,c.byref(count)):raise RuntimeError('Environment read failed')
            return buf.raw[:count.value]
        params=int.from_bytes(read(info[1]+0x20,8),'little')
        envptr=int.from_bytes(read(params+0x80,8),'little')
        raw=bytearray()
        for offset in range(0,131072,2):
            raw.extend(read(envptr+offset,2))
            if raw[-4:]==b'\0\0\0\0':break
        else:raise RuntimeError('Environment is too long')
        return dict(line.split('=',1) for line in raw.decode('utf-16-le').split('\0') if '=' in line and not line.startswith('='))
    finally:kernel.CloseHandle(handle)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('fixture')
    parser.add_argument('--https-origin',help='Explicit public origin for this isolated review process')
    parser.add_argument('--reload-click-config',action='store_true',help='Read Click credentials from root .env while keeping both flags off')
    args=parser.parse_args()
    fixture=Path(args.fixture).resolve()
    if not fixture.is_relative_to((ROOT/'.audit').resolve()) or fixture==ROOT/'.audit':raise RuntimeError('Only an existing .audit fixture is allowed')
    meta=json.loads((fixture/'run.json').read_text())
    target=(fixture/'haomarket.db').resolve()
    env=process_environment(meta['pid'])
    if Path(env.get('HAO_DB_PATH','')).resolve()!=target or env.get('HAO_SEED_DEMO')!='0':raise RuntimeError('Live process does not match the isolated fixture')
    if args.https_origin:
        from urllib.parse import urlsplit
        origin=urlsplit(args.https_origin)
        if origin.scheme!='https' or not origin.hostname or origin.username or origin.password or origin.path or origin.query or origin.fragment:
            raise RuntimeError('A root HTTPS origin is required')
        env['HAO_BASE_URL']=args.https_origin;env['HAO_COOKIE_SECURE']='1'
    if args.reload_click_config:
        values={}
        for line in (ROOT/'.env').read_text(encoding='utf-8-sig').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key,value=line.split('=',1);values[key.strip()]=value.strip()
        for key in ('HAO_CLICK_SERVICE_ID','HAO_CLICK_MERCHANT_ID','HAO_CLICK_SECRET'):
            if not values.get(key):raise RuntimeError('Required local Click setting is empty')
            env[key]=values[key]
    sys.path.insert(0,str(ROOT))
    from presentation_bundle import validate
    validate(target,ROOT)  # Fail before stopping the existing process.
    with contextlib.closing(sqlite3.connect(target)) as src,contextlib.closing(sqlite3.connect(fixture/('before-upgrade-'+str(int(time.time()))+'.db'))) as dst:
        src.backup(dst)
        accounts=src.execute('SELECT id,role,password_hash,salt FROM users ORDER BY id').fetchall()
    kernel=c.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];kernel.OpenProcess.restype=w.HANDLE
    kernel.TerminateProcess.argtypes=[w.HANDLE,w.UINT];kernel.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];kernel.CloseHandle.argtypes=[w.HANDLE]
    handle=kernel.OpenProcess(0x100001,False,meta['pid'])
    if not handle:raise RuntimeError('Cannot stop the verified review process')
    try:
        if not kernel.TerminateProcess(handle,0):raise RuntimeError('Review process termination failed')
        if kernel.WaitForSingleObject(handle,5000)!=0:raise RuntimeError('Review process did not exit')
    finally:kernel.CloseHandle(handle)
    env['HAO_CLICK_ENABLED']='0'
    env['HAO_CLICK_HOSTED_ENABLED']='0'
    with (fixture/'server.log').open('ab') as log:
        process=subprocess.Popen([sys.executable,'-B',str(ROOT/'server.py')],cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    meta['pid']=process.pid
    (fixture/'run.json').write_text(json.dumps(meta,indent=2))
    for _ in range(100):
        if process.poll() is not None:raise RuntimeError('Review server exited; inspect local ignored log')
        try:
            with urllib.request.urlopen(meta['base']+'/katalog',timeout=1) as response:
                if response.status==200:break
        except OSError:time.sleep(.1)
    else:raise RuntimeError('Review server not ready')
    verified=process_environment(process.pid)
    if Path(verified['HAO_DB_PATH']).resolve()!=target:raise RuntimeError('New process DB mismatch')
    with contextlib.closing(sqlite3.connect(target)) as db:
        if accounts!=db.execute('SELECT id,role,password_hash,salt FROM users ORDER BY id').fetchall():raise RuntimeError('Existing accounts unexpectedly changed')
    print(json.dumps({'url':meta['base'],'pid':process.pid,'database':str(target),'existing_accounts_unchanged':True,'click_enabled':False}))


if __name__=='__main__':main()
