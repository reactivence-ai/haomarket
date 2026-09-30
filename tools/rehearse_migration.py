"""Read original DB, rehearse release/restore ONLY in a fresh .audit directory.

Never imports review accounts or data. Credentials remain in memory and are
used only when the configured local password matches an existing staff hash.
"""
import contextlib
import argparse
import hashlib
import hmac
import http.cookiejar
import json
import os
import re
from pathlib import Path
import secrets
import socket
import sqlite3
import subprocess
import sys
import time
import zipfile
import urllib.error
import urllib.parse
import urllib.request
from restart_manual_review import process_environment

ROOT=Path(__file__).resolve().parent.parent
CODE_ROOT=ROOT
SOURCE=ROOT/'haomarket.db'


def schema(path):
    with contextlib.closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
        return db.execute('SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name').fetchall()


def snapshot(path,columns=None):
    result={}
    with contextlib.closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
        names=list(columns) if columns else [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        for name in names:
            cols=columns[name]['columns'] if columns else [r[1] for r in db.execute('PRAGMA table_info("'+name+'")')]
            rows=db.execute('SELECT '+','.join('"'+c+'"' for c in cols)+' FROM "'+name+'" ORDER BY rowid').fetchall()
            result[name]={'columns':cols,'count':len(rows),'digest':hashlib.sha256(repr(rows).encode()).hexdigest()}
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('Database integrity failed')
    return result


def backup(source,target,fixture,replace=False):
    target=target.resolve()
    if not target.is_relative_to(fixture) or target==SOURCE or target==source.resolve():raise RuntimeError('Unsafe backup destination')
    if target.exists() and not replace:raise RuntimeError('Backup destination already exists')
    with contextlib.closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)) as src,contextlib.closing(sqlite3.connect(target)) as dst:src.backup(dst)


def environment(path,fixture):
    env=os.environ.copy()
    # Remove inherited live provider credentials, even though flags also fail closed.
    for key in ('HAO_CLICK_SERVICE_ID','HAO_CLICK_SECRET','HAO_DEMO_PASSWORD'):env.pop(key,None)
    env.update(HAO_DB_PATH=str(path),HAO_ENV_FILE=str(fixture/'absent.env'),HAO_SEED_DEMO='0',HAO_CLICK_ENABLED='0',HAO_PAYMENT_MODE='disabled',HAO_MAIL_MODE='disabled',HAO_COOKIE_SECURE='0',HAO_APP_SECRET=secrets.token_hex(32))
    return env


def migrate(path,fixture):
    result=subprocess.run([sys.executable,'-B','-c','import server; server.setup_db()'],cwd=CODE_ROOT,env=environment(path,fixture),capture_output=True,timeout=60)
    if result.returncode:raise RuntimeError('Migration failed; no source writes were performed')


def start(path,fixture,label):
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    base='http://127.0.0.1:'+str(port);env=environment(path,fixture);env.update(HAO_PORT=str(port),HAO_BASE_URL=base)
    with (fixture/(label+'.log')).open('wb') as log:
        process=subprocess.Popen([sys.executable,'-B',str(CODE_ROOT/'server.py')],cwd=CODE_ROOT,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for _ in range(100):
            if process.poll() is not None:raise RuntimeError('Copy server exited')
            try:
                with urllib.request.urlopen(base+'/katalog',timeout=1) as response:
                    if response.status==200:break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('Copy server did not start')
        actual=process_environment(process.pid)
        assert Path(actual['HAO_DB_PATH']).resolve()==path.resolve()
        assert actual['HAO_SEED_DEMO']=='0' and actual['HAO_CLICK_ENABLED']=='0'
        return process,base
    except Exception:process.terminate();process.wait(timeout=10);raise


def existing_credentials(credentials_file=None):
    candidates=[]
    named=[]
    if credentials_file:
        text=Path(credentials_file).read_text(encoding='utf-8')
        named=re.findall(r'Email:\s*([^\r\n]+)\s*\r?\nPassword:\s*([^\r\n]+)',text)
    # Do not print or copy this value into the rehearsal folder.
    env_file=ROOT/'.env'
    if env_file.exists():
        for line in env_file.read_text(encoding='utf-8').splitlines():
            if line.strip().startswith('HAO_DEMO_PASSWORD='):candidates.append(line.split('=',1)[1].strip())
    found={}
    with contextlib.closing(sqlite3.connect(SOURCE.as_uri()+'?mode=ro',uri=True)) as db:
        for role,email,digest,salt in db.execute("SELECT role,email,password_hash,salt FROM users WHERE status='active' AND email_verified_at IS NOT NULL AND role IN ('operator','warehouse','superadmin')"):
            for password in candidates+[p.strip() for mail,p in named if mail.strip()==email]:
                if hmac.compare_digest(hashlib.pbkdf2_hmac('sha256',password.encode(),salt,310000),digest):found[role]=(email,password);break
    return found


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None


def acceptance(base,path,credentials):
    results={'catalog':urllib.request.urlopen(base+'/katalog',timeout=5).status,'staff':{}}
    with contextlib.closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
        order=db.execute('SELECT number FROM orders ORDER BY id LIMIT 1').fetchone()
    for role in ('operator','warehouse'):
        if role not in credentials:results['staff'][role]={'login':'blocked: existing credential unavailable'};continue
        client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
        with client.open(base+'/sessiya-tokeni') as r:token=json.load(r)['csrf']
        email,password=credentials[role]
        request=urllib.request.Request(base+'/kirish',data=urllib.parse.urlencode({'_token':token,'email':email,'password':password}).encode())
        try:r=client.open(request);code=r.status;r.close()
        except urllib.error.HTTPError as exc:code=exc.code;exc.close()
        if code!=303:raise RuntimeError('Existing staff login failed: '+role)
        routes={'catalog':'/katalog','orders':'/admin?view=operator','warehouse':'/admin?view=warehouse','reports':'/admin/reports'}
        if order:routes['order_detail']='/buyurtma/'+order[0]
        checked={'login':code}
        for label,route in routes.items():
            with client.open(base+route,timeout=5) as r:
                checked[label]=r.status
                body=r.read().decode()
                if r.status!=200:raise RuntimeError('Staff page failed: '+label)
                if label=='warehouse' and role=='operator' and '/stock"' in body:raise RuntimeError('Warehouse write form leaked to operator')
        results['staff'][role]=checked
    # No authenticated payment/provider action, no test order created.
    try:urllib.request.urlopen(urllib.request.Request(base+'/payments/click/prepare',data=b''),timeout=5)
    except urllib.error.HTTPError as exc:results['click_callback']=exc.code;exc.close()
    assert results['click_callback']==404
    return results


def temporary_acceptance(path,fixture,label):
    """Explicit opt-in: reset only existing staff passwords in a third copy."""
    target=fixture/(label+'-login.db');backup(path,target,fixture)
    before=snapshot(target);credentials={}
    with sqlite3.connect(target) as db:
        for role,email,uid in db.execute("SELECT role,email,id FROM users WHERE role IN ('operator','warehouse') AND status='active' AND email_verified_at IS NOT NULL").fetchall():
            password=secrets.token_urlsafe(24);salt=secrets.token_bytes(16)
            digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,310000)
            db.execute('UPDATE users SET password_hash=?,salt=? WHERE id=?',(digest,salt,uid));credentials[role]=(email,password)
    comparable={k:dict(v) for k,v in before.items()}
    comparable['users']['columns']=[c for c in before['users']['columns'] if c not in ('password_hash','salt')]
    assert snapshot(target,comparable)==snapshot(path,comparable)
    process,base=start(target,fixture,label+'-login-server')
    try:
        checked=acceptance(base,target,credentials)
        assert snapshot(target,comparable)==snapshot(path,comparable)
        text='Temporary passwords ONLY for this isolated login copy.\nURL: '+base+'\n'
        for role,(email,password) in credentials.items():text+='\nRole: '+role+'\nEmail: '+email+'\nPassword: '+password+'\n'
        (fixture/(label+'-LOGIN.txt')).write_text(text,encoding='utf-8')
        return process,base,target,checked
    except Exception:process.terminate();process.wait(timeout=10);raise


def main():
    global CODE_ROOT
    parser=argparse.ArgumentParser();parser.add_argument('--credentials-file',help='Existing source staff credentials in local Email:/Password: format; never copied or printed')
    parser.add_argument('--temporary-copy-login',action='store_true',help='Explicit authorization required: temporary passwords for existing operator/warehouse ONLY in separate login copies')
    args=parser.parse_args()
    fixture=ROOT/'.audit'/('migration-'+time.strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2));fixture.mkdir(parents=True)
    # Deploy exactly the committed code, not ignored runtime/test uploads or .env.
    archive=fixture/'release.zip'
    subprocess.run(['git','archive','--format=zip','--output='+str(archive),'HEAD'],cwd=ROOT,check=True,capture_output=True)
    CODE_ROOT=fixture/'release';CODE_ROOT.mkdir()
    with zipfile.ZipFile(archive) as package:package.extractall(CODE_ROOT)
    media={}
    with contextlib.closing(sqlite3.connect(SOURCE.as_uri()+'?mode=ro',uri=True)) as db:
        paths=[r[0] for r in db.execute("SELECT image FROM catalog_products WHERE image IS NOT NULL AND image!=''")]
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='product_images'").fetchone():paths += [r[0] for r in db.execute('SELECT path FROM product_images')]
    for raw in paths:
        parsed=urllib.parse.urlparse(raw);local=urllib.parse.unquote(parsed.path)
        if parsed.netloc=='haomarket.uz' and local.startswith('/storage/'):local='/assets/'+local[len('/storage/'):]
        if parsed.netloc and parsed.netloc!='haomarket.uz':raise RuntimeError('External media requires explicit release inventory')
        source=(ROOT/local.lstrip('/')).resolve();target=(CODE_ROOT/local.lstrip('/')).resolve()
        if not source.is_relative_to(ROOT/'assets') or not target.is_relative_to(CODE_ROOT/'assets') or not source.is_file():raise RuntimeError('Referenced media missing or outside assets')
        payload=source.read_bytes();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload)
        media[str(source.relative_to(ROOT))]=hashlib.sha256(payload).hexdigest()
    # Exercise file recovery as well as copying: damage ONLY release media, then
    # restore from a private archive and compare every referenced file.
    media_backup=fixture/'media.zip'
    with zipfile.ZipFile(media_backup,'w',zipfile.ZIP_DEFLATED) as package:
        for name in media:package.write(ROOT/name,name)
    if media:(CODE_ROOT/next(iter(media))).write_bytes(b'synthetic recovery damage')
    with zipfile.ZipFile(media_backup) as package:
        for name in media:(CODE_ROOT/name).write_bytes(package.read(Path(name).as_posix()))
    assert all(hashlib.sha256((CODE_ROOT/name).read_bytes()).hexdigest()==digest for name,digest in media.items())
    # Never load the real configuration into the rehearsal process. Keep its
    # backup/restored copy inside ignored .audit; never print its contents.
    config=ROOT/'.env';config_digest=None
    if config.exists():
        private_backup=fixture/'configuration.private';private_backup.write_bytes(config.read_bytes())
        config_digest=hashlib.sha256(private_backup.read_bytes()).hexdigest()
        config_copy=fixture/'restored-configuration.private';config_copy.write_bytes(b'synthetic recovery damage')
        config_copy.write_bytes(private_backup.read_bytes())
        assert hashlib.sha256(config_copy.read_bytes()).hexdigest()==config_digest
    original=snapshot(SOURCE);original_schema=schema(SOURCE);before=fixture/'before.db';working=fixture/'haomarket.db';restored=fixture/'restored.db'
    backup(SOURCE,before,fixture);assert snapshot(before)==original
    backup(before,working,fixture);migrate(working,fixture)
    assert snapshot(working,original)==original
    first=snapshot(working);first_schema=schema(working);migrate(working,fixture);assert snapshot(working)==first and schema(working)==first_schema
    # The source has no configured policies. Prove nonempty settings recovery
    # in another disposable copy, never in the pristine migrated database.
    settings_copy=fixture/'settings-recovery.db';settings_backup=fixture/'settings-before.db'
    backup(working,settings_copy,fixture)
    with sqlite3.connect(settings_copy) as db:db.execute("UPDATE site_settings SET revision=1,values_json=? WHERE id=1",(json.dumps({'delivery_notice':'SYNTHETIC restore test','return_policy':'SYNTHETIC restore test'}),))
    settings_snapshot=snapshot(settings_copy);backup(settings_copy,settings_backup,fixture)
    with sqlite3.connect(settings_copy) as db:db.execute("UPDATE site_settings SET revision=99,values_json='{}' WHERE id=1")
    assert snapshot(settings_copy)!=settings_snapshot
    backup(settings_backup,settings_copy,fixture,replace=True);assert snapshot(settings_copy)==settings_snapshot
    with contextlib.closing(sqlite3.connect(working)) as db:
        for table in ('delivery_regions','delivery_methods','categories','product_images','operation_receipts'):
            assert db.execute('SELECT count(*) FROM '+table).fetchone()[0]==0
        roles=dict(db.execute('SELECT role,count(*) FROM users GROUP BY role'))
    credentials=existing_credentials(args.credentials_file);process,base=start(working,fixture,'migration-server')
    try:forward=acceptance(base,working,credentials);assert snapshot(working)==first
    finally:process.terminate();process.wait(timeout=10)
    if args.temporary_copy_login:
        process,_,_,forward=temporary_acceptance(working,fixture,'forward')
        process.terminate();process.wait(timeout=10)
    # Simulate a damaged release copy, then restore the pre-migration backup.
    backup(working,restored,fixture)
    with sqlite3.connect(restored) as db:db.execute('UPDATE catalog_products SET price=price+100 WHERE id=(SELECT min(id) FROM catalog_products)')
    assert snapshot(restored,original)!=original
    backup(before,restored,fixture,replace=True);assert snapshot(restored)==original and schema(restored)==original_schema
    migrate(restored,fixture);assert snapshot(restored)==first and schema(restored)==first_schema
    migrate(restored,fixture);assert snapshot(restored)==first
    process,base=start(restored,fixture,'restored-server')
    try:
        recovery=acceptance(base,restored,credentials);assert snapshot(restored)==first
        live_database=restored
        if args.temporary_copy_login:
            process.terminate();process.wait(timeout=10)
            process,base,live_database,recovery=temporary_acceptance(restored,fixture,'restored')
        assert snapshot(SOURCE)==original and schema(SOURCE)==original_schema
        report={'base_commit':subprocess.check_output(['git','rev-parse','--short','HEAD'],cwd=ROOT,text=True).strip(),'fixture':str(fixture.relative_to(ROOT)),'original_tables_preserved':len(original),'backup_integrity':'ok','migration_repeat_identical':True,'legacy_rows_ids_totals_history_users_unchanged':True,'no_review_data_imported':True,'restore_exact_original_schema_and_rows':True,'restored_remigration_identical':True,'original_roles':roles,'forward_http':forward,'restore_http':recovery,'browser_tested':False,'superadmin_login':'not exercised' if roles.get('superadmin') else 'blocked: no superadmin account in source','url':base,'pid':process.pid,'database':str(restored.relative_to(ROOT)),'click_enabled':False}
        report.update(committed_code_archive=True,referenced_media_verified=len(media),source_media_unchanged=all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in media.items()))
        report.update(database=str(live_database.relative_to(ROOT)),temporary_passwords_in_separate_login_copies=args.temporary_copy_login,source_password_login_tested=not args.temporary_copy_login and all(role in credentials for role in ('operator','warehouse')))
        assert report['source_media_unchanged']
        report.update(media_backup_restore_verified=len(media),nonempty_settings_restore_in_separate_copy=True,private_configuration_restore_verified=config_digest is not None,source_configuration_unchanged=config_digest is None or hashlib.sha256(config.read_bytes()).hexdigest()==config_digest)
        assert report['source_configuration_unchanged']
        (fixture/'result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        (fixture/'run.json').write_text(json.dumps({'base':base,'pid':process.pid,'database':str(live_database)},indent=2))
        (fixture/'fingerprints.json').write_text(json.dumps({'original':original,'migrated':first},indent=2))
        (fixture/'backup-manifest.json').write_text(json.dumps({'release.zip':hashlib.sha256(archive.read_bytes()).hexdigest(),'before.db':hashlib.sha256(before.read_bytes()).hexdigest(),'source_media':media},indent=2))
        print(json.dumps(report))
    except Exception:process.terminate();process.wait(timeout=10);raise


if __name__=='__main__':main()
