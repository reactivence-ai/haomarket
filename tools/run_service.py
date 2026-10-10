"""Managed local/staging lifecycle; not a production HTTP transport certification."""
import argparse
import json
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import signal
import sqlite3
from contextlib import closing
import sys
import threading
import time
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--env',required=True,type=Path)
    p.add_argument('--profile',choices=['lan','https-staging'],required=True)
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    if not args.env.is_file():raise ValueError('Environment file missing')
    os.environ['HAO_ENV_FILE']=str(args.env.resolve())
    import server
    required=['HAO_DB_PATH','HAO_STATE_PATH','HAO_RUN_DIR','HAO_BASE_URL']
    if any(not os.environ.get(k) for k in required):raise ValueError('Required configuration missing')
    db=Path(os.environ['HAO_DB_PATH']);state=Path(os.environ['HAO_STATE_PATH']);run=Path(os.environ['HAO_RUN_DIR'])
    if not all(v.is_absolute() for v in [db,state,run]):raise ValueError('Absolute paths required')
    if not db.is_file() or not state.parent.is_dir():raise ValueError('Database or private state directory missing')
    if db.resolve()==state.resolve():raise ValueError('State must be separate from product database')
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)) as connection:
        required_tables={'users','catalog_products','product_variants','orders','payments','admin_audit'}
        tables={r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not required_tables<=tables or connection.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('Migration or database integrity check required')
    if os.environ.get('HAO_CLICK_ENABLED','0')!='0' or os.environ.get('HAO_CLICK_HOSTED_ENABLED','0')!='0':raise ValueError('Click must remain disabled')
    if os.environ.get('HAO_SEED_DEMO','0')!='0':raise ValueError('Seeding is disabled for managed startup')
    base=urlparse(os.environ['HAO_BASE_URL']);secure=os.environ.get('HAO_COOKIE_SECURE','0')=='1'
    if base.scheme not in ('http','https') or not base.hostname or base.username or base.password or base.query or base.fragment:raise ValueError('Invalid base URL')
    if args.profile=='lan' and (base.scheme!='http' or secure):raise ValueError('LAN profile requires HTTP and non-secure cookie')
    if args.profile=='https-staging' and (base.scheme!='https' or not secure or len(os.environ.get('HAO_APP_SECRET',''))<32):raise ValueError('HTTPS staging requires HTTPS, secure cookie and persistent secret (32+ characters)')
    if os.environ.get('HAO_APP_SECRET') and len(os.environ['HAO_APP_SECRET'])<32:raise ValueError('Signing secret is too short')
    port=int(os.environ.get('HAO_PORT','8081'))
    if not 1<=port<=65535:raise ValueError('Invalid port')
    if args.check:
        print(json.dumps({'configuration':'valid','profile':args.profile,'production_certified':False}));return
    run.mkdir(parents=True,exist_ok=True)
    stop=run/'stop.request';stop.unlink(missing_ok=True)
    logger=logging.getLogger('hao-managed');logger.setLevel(logging.INFO)
    handler=RotatingFileHandler(run/'service.log',maxBytes=2*1024*1024,backupCount=4,encoding='utf-8')
    logger.addHandler(handler)
    def log(event,**values):
        logger.info(json.dumps({'time':int(time.time()),'event':event,**values}))
    class Handler(server.Handler):
        def setup(self):
            super().setup();self.connection.settimeout(20)
        def log_message(self,*args):pass  # No URLs, cookies, credentials or bodies.
        def log_request(self,code='-',size='-'):log('response',status=str(code))
        def log_error(self,*args):log('request_error')
    class Service(server.MarketServer):
        daemon_threads=False
        block_on_close=True
        def handle_error(self,*args):log('handler_error')
    server.persistent_state()
    # No seeding or catalog synchronization at startup. Migration is explicit.
    http=Service(('127.0.0.1',port),Handler)
    event=threading.Event()
    for sig in [signal.SIGINT,signal.SIGTERM]:signal.signal(sig,lambda *_:event.set())
    worker=threading.Thread(target=http.serve_forever,name='hao-http');worker.start()
    (run/'run.json').write_text(json.dumps({'pid':os.getpid(),'port':port,'profile':args.profile}),encoding='utf-8')
    log('started',port=port,profile=args.profile)
    try:
        while not event.wait(.25):
            if stop.exists():break
    finally:
        http.shutdown();http.server_close();worker.join()
        log('stopped');(run/'run.json').unlink(missing_ok=True);stop.unlink(missing_ok=True)


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,sqlite3.Error):
        print('Server konfiguratsiyasi yoki ishga tushirish xatosi. Maxfiy qiymatlar chiqarilmadi.',file=sys.stderr)
        raise SystemExit(1)
