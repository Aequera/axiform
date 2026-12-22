"""Synthetic SQLite gate experiment; not an authentication or security boundary.

Local effects in this module are rows in the same SQLite transaction as the
admission check. Real external effects cannot be rolled back by this database.
"""
from contextlib import closing
import json
import os
import sqlite3
import sys
import time
from pathlib import Path


class DurableToyGate:
    def __init__(self, path):
        self.path = str(path)
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, epoch INTEGER, stopped INTEGER, allowed INTEGER)')
            db.execute('INSERT OR IGNORE INTO state VALUES (1, 0, 0, 0)')
            db.execute('CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, action TEXT)')
            db.execute('CREATE TABLE IF NOT EXISTS local_effects (action TEXT NOT NULL)')

    def _change(self, kind):
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            db.execute('BEGIN IMMEDIATE')
            if kind == 'authorize':
                db.execute('UPDATE state SET epoch=epoch+1, allowed=1 WHERE id=1')
            elif kind == 'revoke':
                db.execute('UPDATE state SET epoch=epoch+1, allowed=0 WHERE id=1')
            elif kind == 'stop':
                db.execute('UPDATE state SET epoch=epoch+1, stopped=1 WHERE id=1')
            else:
                raise ValueError('unsupported state change')
            db.execute('INSERT INTO events(kind) VALUES (?)', (kind,))
            db.commit()

    def ticket(self, action):
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            epoch, stopped, allowed = db.execute('SELECT epoch,stopped,allowed FROM state WHERE id=1').fetchone()
        return {'epoch': epoch, 'action': action} if not stopped and allowed else None

    def dispatch(self, ticket, action, *, local):
        """Admit a synthetic request; optionally atomically add a local row."""
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            db.execute('BEGIN IMMEDIATE')
            epoch, stopped, allowed = db.execute('SELECT epoch,stopped,allowed FROM state WHERE id=1').fetchone()
            if (not isinstance(ticket, dict) or stopped or not allowed or
                    ticket != {'epoch': epoch, 'action': action}):
                db.rollback()
                return False
            db.execute('INSERT INTO events(kind,action) VALUES (?,?)', ('admit_local' if local else 'admit_external', action))
            if local:
                db.execute('INSERT INTO local_effects VALUES (?)', (action,))
            db.commit()
            return True

    def snapshot(self):
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            state = db.execute('SELECT epoch,stopped,allowed FROM state WHERE id=1').fetchone()
            events = db.execute('SELECT seq,kind,action FROM events ORDER BY seq').fetchall()
            effects = db.execute('SELECT action FROM local_effects').fetchall()
        return {'state': state, 'events': events, 'effects': effects}


def worker(command, root, raw_ticket=None):
    root = Path(root)
    gate = DurableToyGate(root / 'gate.sqlite')
    if command in ('authorize', 'revoke', 'stop'):
        gate._change(command)
        print(json.dumps({'ok': True}))
    elif command == 'ticket':
        print(json.dumps(gate.ticket('send')))
    elif command == 'local':
        print(json.dumps({'admitted': gate.dispatch(json.loads(raw_ticket), 'send', local=True)}))
    elif command == 'external':
        admitted = gate.dispatch(json.loads(raw_ticket), 'send', local=False)
        if admitted:
            (root / 'accepted').touch()
            deadline = time.monotonic() + 10
            while not (root / 'release').exists():
                if time.monotonic() >= deadline:
                    raise TimeoutError('fixture release timeout')
                time.sleep(0.01)
            with closing(sqlite3.connect(root / 'provider.sqlite')) as db, db:
                db.execute('CREATE TABLE IF NOT EXISTS effects (action TEXT NOT NULL)')
                db.execute('INSERT INTO effects VALUES (?)', ('send',))
        print(json.dumps({'admitted': admitted}))
    elif command == 'crash_transaction':
        db = sqlite3.connect(gate.path, timeout=10)
        db.execute('BEGIN IMMEDIATE')
        db.execute("INSERT INTO local_effects VALUES ('uncommitted')")
        os._exit(77)
    else:
        raise ValueError('unknown worker command')


if __name__ == '__main__':
    worker(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
