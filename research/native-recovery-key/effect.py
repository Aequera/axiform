"""Synthetic SQLite-only effect receiver. No network or nonlocal effects."""
import os
import sqlite3
import sys

mode, payload, logical, native = (os.environ[k] for k in ("MODE", "PAYLOAD", "LOGICAL_KEY", "NATIVE_ID"))
assert mode in ("append", "native", "stable")
db = sqlite3.connect("effects.sqlite", isolation_level=None)
db.executescript("""
CREATE TABLE IF NOT EXISTS effects (id INTEGER PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS receipts (key TEXT PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, native TEXT NOT NULL, result TEXT NOT NULL);
""")
db.execute("BEGIN IMMEDIATE")
call_count = db.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
key = native if mode == "native" else logical
old = None if mode == "append" else db.execute("SELECT payload FROM receipts WHERE key=?", (key,)).fetchone()
if old is not None:
    result = "replay" if old[0] == payload else "conflict"
else:
    result = "created"
    db.execute("INSERT INTO effects(payload) VALUES (?)", (payload,))
    if mode != "append":
        db.execute("INSERT INTO receipts VALUES (?,?)", (key, payload))
db.execute("INSERT INTO calls(native,result) VALUES (?,?)", (native, result))
db.commit()
db.close()
# Inject a lost acknowledgement after the initial effect and receipt are committed.
if call_count == 0:
    sys.exit(17)
if result == "conflict":
    sys.exit(18)
