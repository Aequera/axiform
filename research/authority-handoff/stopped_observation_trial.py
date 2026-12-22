"""Read-only synthetic receipt observation while a toy gate stays stopped.

This is not provider authentication, recovery authorization or a real client.
The separate SQLite provider is an honest test fixture controlled by the test.
"""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

from single_use_gate_trial import SingleUseToyGate


class FixtureProvider:
    def __init__(self, path):
        self.path = str(path)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS receipts (ticket_id INTEGER PRIMARY KEY, action TEXT NOT NULL, account TEXT NOT NULL)')

    def commit(self, ticket_id, action, account):
        """One toy effect per key, with exact synthetic parameter matching."""
        with closing(sqlite3.connect(self.path, timeout=10)) as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT action,account FROM receipts WHERE ticket_id=?', (ticket_id,)).fetchone()
            if row is not None and row != (action, account):
                raise ValueError('synthetic key mismatch')
            if row is None:
                db.execute('INSERT INTO receipts VALUES (?,?,?)', (ticket_id, action, account))
            db.commit()

    def lookup(self, ticket_id):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute('SELECT action,account FROM receipts WHERE ticket_id=?', (ticket_id,)).fetchone()

    def count(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute('SELECT count(*) FROM receipts').fetchone()[0]


def observe(gate, provider, ticket_id, expected_account):
    """Compare one admitted external action to a fixture receipt; never dispatch.

    This comparison assumes the fixture is genuine. Missing or mismatched data
    cannot prove that the original effect did not happen or will not occur.
    """
    with closing(sqlite3.connect(gate.path, timeout=10)) as db:
        admission = db.execute('SELECT action,kind FROM toy_admissions WHERE ticket_id=?', (ticket_id,)).fetchone()
        if admission is None or admission[1] != 'external':
            raise ValueError('no external admission for ticket')
    receipt = provider.lookup(ticket_id)
    if receipt is None:
        status = 'unknown'
    elif receipt != (admission[0], expected_account):
        status = 'conflict'
    else:
        status = 'matching_fixture_receipt'
    return {'status': status, 'stop_still_active': bool(gate.snapshot()['state'][1])}


if __name__ == '__main__':
    root = Path(sys.argv[1])
    ticket_id = int(sys.argv[2])
    result = observe(SingleUseToyGate(root / 'gate.sqlite'), FixtureProvider(root / 'provider.sqlite'),
                     ticket_id, 'fixture-account')
    print(json.dumps(result))
