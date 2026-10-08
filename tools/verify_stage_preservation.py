"""Read-only source checks and migration/restore rehearsal on a new backup copy."""
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
import zipfile

ROOT=Path(__file__).resolve().parent.parent
BACKUP=ROOT/'.audit/stages-backup-1791284316'
OUT=ROOT/'.audit'/('stages-restore-'+str(int(time.time())))
OUT.mkdir()

def connect(path):return contextlib.closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True))
def snapshot(path,columns=None):
    with connect(path) as db:
        schema=columns or {r[0]:[c[1] for c in db.execute('PRAGMA table_info("'+r[0]+'")')] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
        hashes={}
        for table,fields in schema.items():
            rows=db.execute('SELECT '+','.join('"'+f+'"' for f in fields)+' FROM "'+table+'" ORDER BY rowid').fetchall()
            hashes[table]=hashlib.sha256(repr(rows).encode()).hexdigest()
        return schema,hashes
def copy(source,target):
    with connect(source) as src,contextlib.closing(sqlite3.connect(target)) as dst:src.backup(dst)

original=ROOT.parents[1]/'haomarket.db'
baseline_columns,baseline=snapshot(BACKUP/'original.db')
assert snapshot(original,baseline_columns)[1]==baseline,'Original source changed'
preview=ROOT/'.audit/action-browser-20261006-135812/haomarket.db'
cols,hashes=snapshot(BACKUP/'preview.db')
assert snapshot(preview,cols)[1]==hashes,'Existing preview source changed'
target=OUT/'migrated.db';copy(BACKUP/'original.db',target)
os.environ.update(HAO_ENV_FILE=str(OUT/'absent.env'),HAO_DB_PATH=str(target),HAO_SEED_DEMO='0',HAO_CLICK_ENABLED='0',HAO_CLICK_HOSTED_ENABLED='0',HAO_MAIL_MODE='disabled')
sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('stage_migration_server',ROOT/'server.py');app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)
app.setup_db()
assert snapshot(target,baseline_columns)[1]==baseline,'Existing columns changed during migration'
columns,first=snapshot(target);app.setup_db();assert snapshot(target,columns)[1]==first,'Second migration changed data'
restored=OUT/'restored.db';copy(BACKUP/'original.db',restored)
assert snapshot(restored)==snapshot(BACKUP/'original.db'),'Restore mismatch'
fixture=ROOT/'.audit/action-browser-20261006-155842/haomarket.db'
with connect(fixture) as current,connect(BACKUP/'preview.db') as previous:
    fields='id,role,password_hash,salt,status'
    accounts=current.execute('SELECT '+fields+' FROM users ORDER BY id').fetchall()==previous.execute('SELECT '+fields+' FROM users ORDER BY id').fetchall()
assert accounts,'Existing accounts changed'
with zipfile.ZipFile(BACKUP/'uploaded-files.zip') as archive:
    for name in archive.namelist():
        prefix,filename=name.split('/',1)
        base=ROOT.parents[1] if prefix=='original' else ROOT
        assert hashlib.sha256(archive.read(name)).digest()==hashlib.sha256((base/'assets/products/uploads'/filename).read_bytes()).digest(),'Existing upload changed'
    media_count=len(archive.namelist())
result=dict(original_unchanged=True,previous_preview_unchanged=True,old_columns_preserved=True,migration_repeat_unchanged=True,restore_equal=True,accounts_and_passwords_unchanged=True,original_tables=len(baseline),migrated_tables=len(first),preserved_media_files=media_count)
(OUT/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({**result,'evidence':str(OUT.relative_to(ROOT))}))
