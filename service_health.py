"""Read-only readiness, without paths or database details in public responses."""
import sqlite3
from contextlib import closing
from pathlib import Path


def check(database, state):
    try:
        for path, table in ((database, 'orders'), (state, 'sessions')):
            with closing(sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro', uri=True, timeout=1)) as db:
                db.execute('SELECT 1 FROM '+table+' LIMIT 1').fetchone()
        return True
    except (OSError, sqlite3.Error):
        return False
