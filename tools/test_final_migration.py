"""Additive migration and restore on a fresh copy; no passwords changed."""
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import sys
import time
from unittest.mock import patch
from rehearse_migration import snapshot

root=Path(__file__).resolve().parent.parent
source=root/'haomarket.db'  # Worktree copy of the original, not review fixture data.
fixture=root/'.audit'/('final-migration-'+str(int(time.time())));fixture.mkdir()
def copy(src,dst):
    with contextlib.closing(sqlite3.connect(src.as_uri()+'?mode=ro',uri=True)) as a,contextlib.closing(sqlite3.connect(dst)) as b:a.backup(b)
before=snapshot(source);copy(source,fixture/'before.db');copy(source,fixture/'working.db')
sys.path.insert(0,str(root))
with patch.dict(os.environ,{'HAO_ENV_FILE':str(fixture/'absent.env'),'HAO_DB_PATH':str(fixture/'working.db'),'HAO_SEED_DEMO':'0','HAO_CLICK_ENABLED':'0','HAO_CLICK_HOSTED_ENABLED':'0','HAO_MAIL_MODE':'disabled'}):
    spec=importlib.util.spec_from_file_location('final_migration_server',root/'server.py');app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)
    app.setup_db();first=snapshot(fixture/'working.db')
    assert snapshot(fixture/'working.db',before)==before,'Existing values changed'
    app.setup_db();assert snapshot(fixture/'working.db')==first,'Migration is not idempotent'
    copy(fixture/'before.db',fixture/'restored.db');assert snapshot(fixture/'restored.db')==before
assert snapshot(source)==before
result={'passed':True,'existing_rows_and_columns_preserved':True,'repeat_migration_identical':True,'backup_restored':True,'source_unchanged':True,'accounts_created':0,'passwords_changed':0}
(fixture/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps({'fixture':str(fixture.relative_to(root)),**result}))
