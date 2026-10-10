"""Private durable authentication state. Never expose this database as an asset.

One short write transaction spans a dynamic request until response headers.
This intentionally serializes session mutations across processes; no stale
request can resurrect a revoked session or overwrite a simultaneous cart edit.
Do not use network/OneDrive storage for this file in production.
"""
import hashlib
from contextlib import closing
import json
import secrets
import sqlite3
import threading
import time


class State:
    def __init__(self, path):
        self.path = path
        self.local = threading.local()
        # SQLite write-lock retries are not FIFO. A busy worker must not repeatedly
        # overtake waiting sessions within this process under ordinary web load.
        self.gate=threading.Condition();self.issued=0;self.serving=0
        with closing(self.connect()) as db, db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS secrets(name TEXT PRIMARY KEY,value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY,user_id INTEGER,expires REAL NOT NULL,data TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS session_expiry ON sessions(expires);
                CREATE INDEX IF NOT EXISTS session_user ON sessions(user_id);
                CREATE TABLE IF NOT EXISTS attempts(key TEXT NOT NULL,at REAL NOT NULL);
                CREATE INDEX IF NOT EXISTS attempt_time ON attempts(at);
                CREATE INDEX IF NOT EXISTS attempt_key ON attempts(key,at);
            ''')
            db.execute("INSERT OR IGNORE INTO secrets VALUES('signing',?)", (secrets.token_hex(32),))

    def connect(self):
        return sqlite3.connect(self.path, timeout=20)

    def key(self):
        db = self.begin()
        return db.execute("SELECT value FROM secrets WHERE name='signing'").fetchone()[0].encode()

    def begin(self):
        if getattr(self.local, 'db', None) is None:
            with self.gate:
                ticket=self.issued;self.issued+=1
                self.gate.wait_for(lambda:ticket==self.serving)
            db=None
            try:
                db = self.connect()
                db.execute('BEGIN IMMEDIATE')
                now = time.time()
                db.execute('DELETE FROM sessions WHERE expires<=?', (now,))
                db.execute('DELETE FROM attempts WHERE at<=?', (now-60,))
                self.local.db = db
            except BaseException:
                if db:db.close()
                self.release_ticket()
                raise
        return self.local.db

    def release_ticket(self):
        with self.gate:
            self.serving+=1;self.gate.notify_all()

    @staticmethod
    def digest(value):
        return hashlib.sha256(value.encode()).hexdigest()

    def get(self, sid):
        row = self.begin().execute('SELECT data FROM sessions WHERE id=? AND expires>?', (self.digest(sid),time.time())).fetchone()
        return json.loads(row[0]) if row else None

    def create(self, sid, session):
        self.begin().execute('INSERT INTO sessions VALUES(?,?,?,?)', (self.digest(sid),session.get('user_id'),session['expires'],json.dumps(session)))

    def save(self, sid, session):
        # UPDATE only: deletion cannot be reversed by a late request.
        self.begin().execute('UPDATE sessions SET user_id=?,expires=?,data=? WHERE id=?', (session.get('user_id'),session['expires'],json.dumps(session),self.digest(sid)))

    def delete(self, sid):
        self.begin().execute('DELETE FROM sessions WHERE id=?', (self.digest(sid),))

    def revoke(self, uid):
        owned = getattr(self.local,'db',None) is None
        try:
            self.begin().execute('DELETE FROM sessions WHERE user_id=?',(uid,))
            if owned:self.finish(True)
        except Exception:
            if owned:self.finish(False)
            raise

    def attempt(self, key, limit, window=60):
        db = self.begin(); now = time.time(); key = self.digest(key)
        count, oldest = db.execute('SELECT COUNT(*),MIN(at) FROM attempts WHERE key=? AND at>?',(key,now-window)).fetchone()
        if count>=limit:return max(1,int(oldest+window-now)+1)
        db.execute('INSERT INTO attempts VALUES(?,?)',(key,now))
        return 0

    def finish(self, commit):
        db = getattr(self.local,'db',None)
        if db is not None:
            try:
                db.commit() if commit else db.rollback()
            finally:
                db.close(); self.local.db = None;self.release_ticket()
