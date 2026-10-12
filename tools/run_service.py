"""Managed Waitress WSGI lifecycle; real hosting/TLS acceptance remains separate."""
import argparse
import json
import ipaddress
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
import msvcrt
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))


class RedactedDiagnostic(logging.Handler):
    def __init__(self, log):
        super().__init__();self.log=log
    def emit(self, record):
        # Only fixed categories; never format the raw message or its arguments.
        category='queue' if record.name=='waitress.queue' else 'transport'
        self.log('http_diagnostic',level=record.levelname,category=category)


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
    from presentation_bundle import validate
    presentation_check=validate(db,ROOT)
    if os.environ.get('HAO_CLICK_ENABLED','0')!='0' or os.environ.get('HAO_CLICK_HOSTED_ENABLED','0')!='0':raise ValueError('Click must remain disabled')
    if os.environ.get('HAO_SEED_DEMO','0')!='0':raise ValueError('Seeding is disabled for managed startup')
    base=urlparse(os.environ['HAO_BASE_URL']);secure=os.environ.get('HAO_COOKIE_SECURE','0')=='1'
    if base.scheme not in ('http','https') or not base.hostname or base.username or base.password or base.query or base.fragment:raise ValueError('Invalid base URL')
    if args.profile=='lan' and (base.scheme!='http' or secure):raise ValueError('LAN profile requires HTTP and non-secure cookie')
    if args.profile=='https-staging' and (base.scheme!='https' or not secure or len(os.environ.get('HAO_APP_SECRET',''))<32):raise ValueError('HTTPS staging requires HTTPS, secure cookie and persistent secret (32+ characters)')
    proxy=os.environ.get('HAO_TRUSTED_PROXY','')
    if args.profile=='https-staging':ipaddress.ip_address(proxy)
    elif proxy:raise ValueError('LAN must not trust proxy headers')
    threads=int(os.environ.get('HAO_HTTP_THREADS','4'))
    if not 1<=threads<=32:raise ValueError('HTTP threads must be 1..32')
    if os.environ.get('HAO_APP_SECRET') and len(os.environ['HAO_APP_SECRET'])<32:raise ValueError('Signing secret is too short')
    port=int(os.environ.get('HAO_PORT','8081'))
    if not 1<=port<=65535:raise ValueError('Invalid port')
    from importlib.metadata import version,PackageNotFoundError
    try:
        if version('waitress')!='3.0.2':raise ValueError('Install pinned requirements')
    except PackageNotFoundError:raise ValueError('Install requirements in the service environment')
    if args.check:
        print(json.dumps({'configuration':'valid','profile':args.profile,'http_server':'waitress','hosting_certified':False,**presentation_check}));return
    run.mkdir(parents=True,exist_ok=True)
    # Kernel-held byte lock releases even after process crash. Never delete it.
    lease=(run/'service.lock').open('a+b');lease.seek(0)
    if lease.read(1)==b'':lease.write(b'0');lease.flush()
    lease.seek(0);msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
    stop=run/'stop.request'
    logger=logging.getLogger('hao-managed');logger.setLevel(logging.INFO)
    handler=RotatingFileHandler(run/'service.log',maxBytes=2*1024*1024,backupCount=4,encoding='utf-8')
    logger.addHandler(handler)
    def log(event,**values):
        logger.info(json.dumps({'time':int(time.time()),'event':event,**values}))
    from waitress import create_server
    from waitress import wasyncore
    from wsgi_app import Application
    # Waitress diagnostics may contain a URL; route through a redacting handler.
    logging.getLogger('waitress').handlers=[RedactedDiagnostic(log)]
    logging.getLogger('waitress').propagate=False
    server.persistent_state()
    # No seeding or catalog synchronization at startup. Migration is explicit.
    application=Application(args.profile,os.environ['HAO_BASE_URL'],log)
    http=create_server(application,host='127.0.0.1',port=port,threads=threads,
        trusted_proxy=proxy or None,**({'trusted_proxy_count':1} if proxy else {}),
        trusted_proxy_headers={'x-forwarded-for','x-forwarded-proto'} if proxy else set(),
        clear_untrusted_proxy_headers=True,max_request_header_size=32768,
        max_request_body_size=8*1024*1024+10000,channel_timeout=30,
        connection_limit=100,expose_tracebacks=False,log_socket_errors=False,
        asyncore_loop_timeout=.1)
    stop.unlink(missing_ok=True)
    event=threading.Event()
    for sig in [signal.SIGINT,signal.SIGTERM]:signal.signal(sig,lambda *_:event.set())
    worker=threading.Thread(target=http.run,name='hao-waitress');worker.start()
    (run/'run.json').write_text(json.dumps({'pid':os.getpid(),'port':port,'profile':args.profile}),encoding='utf-8')
    log('started',port=port,profile=args.profile)
    from service_health import check
    next_health=0
    try:
        while not event.wait(.25):
            if stop.exists():break
            if not worker.is_alive():raise OSError('HTTP worker stopped')
            if time.monotonic()>=next_health:
                log('health',healthy=check(db,state));next_health=time.monotonic()+30
    finally:
        drained=application.drain(30)
        log('drained',complete=drained)
        http.task_dispatcher.shutdown(timeout=30)
        # Let queued response bytes reach clients before closing channels.
        deadline=time.monotonic()+5
        while time.monotonic()<deadline and any(getattr(c,'total_outbufs_len',0) for c in list(http._map.values())):time.sleep(.05)
        http.close();wasyncore.close_all(http._map,ignore_all=True);worker.join(timeout=10)
        log('stopped');(run/'run.json').unlink(missing_ok=True);stop.unlink(missing_ok=True)
        lease.close()


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,sqlite3.Error):
        print('Server konfiguratsiyasi yoki ishga tushirish xatosi. Maxfiy qiymatlar chiqarilmadi.',file=sys.stderr)
        raise SystemExit(1)
