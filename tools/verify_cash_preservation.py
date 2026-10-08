"""No source writes; verify the copied cash acceptance did not alter sources."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import zipfile
ROOT=Path(__file__).resolve().parent.parent
fixture=Path(sys.argv[1]).resolve();assert fixture.is_relative_to(ROOT/'.audit')
def digest(file,table=None):
    with sqlite3.connect(file.as_uri()+'?mode=ro',uri=True) as db:
        names=[table] if table else [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        return {t:hashlib.sha256(repr(db.execute('SELECT * FROM "'+t+'" ORDER BY rowid').fetchall()).encode()).hexdigest() for t in names}
baseline=fixture/'before-acceptance.db';current=fixture/'haomarket.db'
assert digest(ROOT/'.audit/action-browser-20261006-155842/haomarket.db')==digest(baseline),'Source review DB changed'
backup=ROOT/'.audit/stages-backup-1791284316'
assert digest(ROOT.parents[1]/'haomarket.db')==digest(backup/'original.db'),'Original DB changed'
assert digest(current,'users')==digest(baseline,'users'),'Existing accounts were not restored'
with zipfile.ZipFile(backup/'uploaded-files.zip') as z:
    for name in z.namelist():
        scope,filename=name.split('/',1);base=ROOT.parents[1] if scope=='original' else ROOT
        assert hashlib.sha256(z.read(name)).digest()==hashlib.sha256((base/'assets/products/uploads'/filename).read_bytes()).digest(),'Old photo changed'
    media=len(z.namelist())
with sqlite3.connect(baseline.as_uri()+'?mode=ro',uri=True) as db:before_audit=db.execute('SELECT COALESCE(MAX(id),0) FROM admin_audit').fetchone()[0]
with sqlite3.connect(current.as_uri()+'?mode=ro',uri=True) as db:
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert not db.execute("SELECT 1 FROM admin_audit WHERE action='user.create' AND id>?",(before_audit,)).fetchone(),'Unexpected new user audit'
result=dict(original_database_unchanged=True,source_review_database_unchanged=True,existing_users_fully_restored=True,old_photos_unchanged=media,integrity='ok')
(fixture/'preservation.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
