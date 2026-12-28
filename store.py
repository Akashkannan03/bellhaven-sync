"""SQLite memory of proposals and decisions. This is what makes re-runs safe."""
import json
import sqlite3
from datetime import datetime, timezone
import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS proposals(
  key TEXT PRIMARY KEY, kind TEXT, data TEXT, status TEXT DEFAULT 'pending',
  first_seen TEXT, last_seen TEXT, decided_at TEXT, reason TEXT, result TEXT);
CREATE TABLE IF NOT EXISTS runs(
  id INTEGER PRIMARY KEY, at TEXT, locations INTEGER, accounts INTEGER, new INTEGER, clean TEXT, warnings TEXT);
"""
# pending -> applying -> approved | error ; pending -> rejected ; pending -> stale (no longer true)

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def connect():
    db = sqlite3.connect(config.DB_PATH, timeout=30)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db

def sync(db, proposals, locations, accounts, clean, warnings):
    """Add new proposals, refresh open ones, never touch decided ones."""
    t, new = now(), 0
    seen = {p["key"] for p in proposals}
    with db:
        for p in proposals:
            row = db.execute("SELECT status FROM proposals WHERE key=?", (p["key"],)).fetchone()
            if row is None:
                db.execute("INSERT INTO proposals(key,kind,data,first_seen,last_seen) VALUES(?,?,?,?,?)",
                           (p["key"], p["kind"], json.dumps(p), t, t))
                new += 1
            elif row["status"] in ("pending", "stale", "error"):
                db.execute("UPDATE proposals SET data=?, last_seen=?, status=CASE status WHEN 'stale' THEN 'pending' ELSE status END WHERE key=?",
                           (json.dumps(p), t, p["key"]))
        for r in db.execute("SELECT key FROM proposals WHERE status IN ('pending','error')").fetchall():
            if r["key"] not in seen:
                db.execute("UPDATE proposals SET status='stale' WHERE key=?", (r["key"],))
        db.execute("INSERT INTO runs(at,locations,accounts,new,clean,warnings) VALUES(?,?,?,?,?,?)",
                   (t, len(locations), len(accounts), new, json.dumps(clean), json.dumps(warnings)))
    return new

def last_run(db):
    return db.execute("SELECT * FROM runs ORDER BY id DESC LIMIT 1").fetchone()

def listing(db, *statuses):
    q = f"SELECT * FROM proposals WHERE status IN ({','.join('?' * len(statuses))}) ORDER BY decided_at DESC, kind, key"
    return [{**json.loads(r["data"]), "status": r["status"], "decided_at": r["decided_at"],
             "reason": r["reason"], "result": r["result"]} for r in db.execute(q, statuses)]

def claim(db, key, to):
    """Atomically take an open proposal, so a double click cannot write twice."""
    with db:
        n = db.execute("UPDATE proposals SET status=?, decided_at=? WHERE key=? AND status IN ('pending','error')",
                       (to, now(), key)).rowcount
    if not n:
        return None
    return json.loads(db.execute("SELECT data FROM proposals WHERE key=?", (key,)).fetchone()["data"])

def finish(db, key, status, result="", reason=""):
    with db:
        db.execute("UPDATE proposals SET status=?, result=?, reason=? WHERE key=?", (status, result, reason, key))
