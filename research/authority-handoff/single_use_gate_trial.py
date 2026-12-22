"""One-use synthetic admission experiment; not a security or identity boundary."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys

from durable_gate_trial import DurableToyGate


class SingleUseToyGate(DurableToyGate):
    def __init__(self, path):
        super().__init__(path)
        with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS toy_tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, epoch INTEGER NOT NULL, action TEXT NOT NULL, used INTEGER NOT NULL DEFAULT 0)')
            db.execute('CREATE TABLE IF NOT EXISTS toy_admissions (ticket_id INTEGER PRIMARY KEY, epoch INTEGER NOT NULL, action TEXT NOT NULL, kind TEXT NOT NULL)')

    def issue(self, action):
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            db.execute('BEGIN IMMEDIATE')
            epoch, stopped, allowed = db.execute('SELECT epoch,stopped,allowed FROM state WHERE id=1').fetchone()
            if stopped or not allowed:
                db.rollback()
                return None
            cursor = db.execute('INSERT INTO toy_tickets(epoch,action) VALUES (?,?)', (epoch, action))
            ticket_id = cursor.lastrowid
            db.commit()
            return ticket_id

    def admit_once(self, ticket_id, action, *, local):
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            db.execute('BEGIN IMMEDIATE')
            epoch, stopped, allowed = db.execute('SELECT epoch,stopped,allowed FROM state WHERE id=1').fetchone()
            row = db.execute('SELECT epoch,action,used FROM toy_tickets WHERE id=?', (ticket_id,)).fetchone()
            if stopped or not allowed or row is None or row != (epoch, action, 0):
                db.rollback()
                return False
            db.execute('UPDATE toy_tickets SET used=1 WHERE id=?', (ticket_id,))
            db.execute('INSERT INTO toy_admissions VALUES (?,?,?,?)',
                       (ticket_id, epoch, action, 'local' if local else 'external'))
            db.execute('INSERT INTO events(kind,action) VALUES (?,?)', ('admit_once_local' if local else 'admit_once_external', action))
            if local:
                db.execute('INSERT INTO local_effects VALUES (?)', (action,))
            db.commit()
            return True


def worker(command, root, ticket=None):
    gate = SingleUseToyGate(Path(root) / 'gate.sqlite')
    if command in ('authorize', 'revoke', 'stop'):
        gate._change(command)
        print(json.dumps({'ok': True}))
    elif command == 'issue':
        print(json.dumps({'ticket': gate.issue('send')}))
    elif command == 'local':
        print(json.dumps({'admitted': gate.admit_once(int(ticket), 'send', local=True)}))
    elif command == 'external_crash':
        if not gate.admit_once(int(ticket), 'send', local=False):
            raise RuntimeError('fixture admission failed')
        # Simulate abrupt process loss after admission, before external effect.
        os._exit(77)
    else:
        raise ValueError('unknown command')


if __name__ == '__main__':
    worker(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
