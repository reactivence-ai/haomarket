"""Clone the existing review DB/accounts for action testing, without creating users."""
import contextlib
import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'.audit/manual-20260930-144940-597a'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',default=str(SOURCE));parser.add_argument('--demo-preview',action='store_true');args=parser.parse_args()
    source=Path(args.source).resolve()
    if not source.is_relative_to(ROOT/'.audit'):raise ValueError('Only an existing isolated fixture is allowed')
    fixture=ROOT/'.audit'/('action-browser-'+time.strftime('%Y%m%d-%H%M%S'));fixture.mkdir()
    with contextlib.closing(sqlite3.connect((source/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as src,contextlib.closing(sqlite3.connect(fixture/'haomarket.db')) as dst:src.backup(dst)
    if (source/'presentation.json').is_file():
        manifest=json.loads((source/'presentation.json').read_text(encoding='utf-8'))
        if manifest.get('database')==str((source/'haomarket.db').resolve()):
            manifest['database']=str((fixture/'haomarket.db').resolve())
            (fixture/'presentation.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    base='http://127.0.0.1:'+str(port)
    old=json.loads((source/'run.json').read_text())
    for name in ('LOGIN.txt','ADMIN_LOGIN.txt'):
        (fixture/name).write_text((source/name).read_text(encoding='utf-8').replace(old['base'],base),encoding='utf-8')
    shutil.copy2(source/'original-fingerprint.json',fixture/'original-fingerprint.json')
    env=os.environ.copy();env.update(HAO_DB_PATH=str(fixture/'haomarket.db'),HAO_ENV_FILE=str(fixture/'absent.env'),HAO_PORT=str(port),HAO_BASE_URL=base,HAO_APP_SECRET=secrets.token_hex(32),HAO_SEED_DEMO='0',HAO_MAIL_MODE='disabled',HAO_PAYMENT_MODE='disabled',HAO_CLICK_ENABLED='0',HAO_CLICK_HOSTED_ENABLED='0',HAO_COOKIE_SECURE='0')
    env['HAO_DEMO_PREVIEW']='1' if args.demo_preview else '0'
    with (fixture/'server.log').open('wb') as log:process=subprocess.Popen([sys.executable,'-B',str(ROOT/'server.py')],cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    meta={**old,'base':base,'pid':process.pid,'fixture':str(fixture)};(fixture/'run.json').write_text(json.dumps(meta))
    for _ in range(100):
        try:
            with urllib.request.urlopen(base+'/katalog',timeout=1) as response:
                if response.status==200:break
        except OSError:time.sleep(.1)
    else:raise RuntimeError('Review server not ready')
    print(json.dumps({'base':base,'fixture':str(fixture),'pid':process.pid,'new_users':0}))


if __name__=='__main__':main()
