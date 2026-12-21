"""SQLite continuity journal. Not an external-service transaction or security boundary."""
from __future__ import annotations

import hashlib
import os
import re
import sqlite3
import stat
from pathlib import Path

IDENTIFIER = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$')
MIGRATIONS = ((1, (
    'CREATE TABLE tasks (id TEXT PRIMARY KEY, workflow TEXT NOT NULL)',
    'CREATE TABLE steps (task_id TEXT NOT NULL REFERENCES tasks(id), position INTEGER NOT NULL, name TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN (\'pending\',\'intent\',\'confirmed\',\'unknown\')), operation_key TEXT UNIQUE, PRIMARY KEY(task_id, position), UNIQUE(task_id, name))',
    'CREATE TABLE incidents (id TEXT PRIMARY KEY, dependency TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN (\'active\',\'ended\')))',
    'CREATE TABLE handoffs (task_id TEXT PRIMARY KEY REFERENCES tasks(id), incident_id TEXT NOT NULL REFERENCES incidents(id), state TEXT NOT NULL CHECK(state IN (\'queued\',\'resolved\')))',
    'CREATE TABLE events (sequence INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, task_id TEXT REFERENCES tasks(id), incident_id TEXT REFERENCES incidents(id), step_name TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)',
)), (2, (
    'CREATE TABLE operation_bindings (operation_key TEXT PRIMARY KEY, task_id TEXT NOT NULL, step_name TEXT NOT NULL, provider TEXT NOT NULL, account TEXT NOT NULL, fingerprint TEXT NOT NULL, FOREIGN KEY(task_id, step_name) REFERENCES steps(task_id, name), UNIQUE(task_id, step_name))',
)),)


def _identifier(value, label):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f'{label} must be 1–64 letters, numbers, underscores, hyphens or periods')
    return value


def _checksum(statements):
    return hashlib.sha256('\n'.join(statements).encode()).hexdigest()


class Store:
    """Owns a local SQLite journal; one connection per process, no network calls.

    Persist identifiers only: no credentials, customer data, action payloads or
    approvals. An intent is uncertain until a separately observed confirmation.
    """
    def __init__(self, path):
        self.path = Path(path)
        flags = os.O_RDWR | os.O_CREAT | getattr(os, 'O_NOFOLLOW', 0)
        fd = os.open(self.path, flags, 0o600)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
                raise ValueError('database must be a regular file owned by the current user')
            if stat.S_IMODE(info.st_mode) & 0o077:
                raise ValueError('database permissions must exclude group and others')
        finally:
            os.close(fd)
        self.db = sqlite3.connect(str(self.path), timeout=5, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('PRAGMA busy_timeout=5000')
        self.db.execute('PRAGMA synchronous=FULL')
        try:
            self._migrate()
        except Exception:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def _transaction(self, operation):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            result = operation()
            self.db.execute('COMMIT')
            return result
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def _migrate(self):
        def migrate():
            self.db.execute('CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, checksum TEXT NOT NULL)')
            existing = {r['version']: r['checksum'] for r in self.db.execute('SELECT version, checksum FROM schema_migrations')}
            known = {version for version, _ in MIGRATIONS}
            if set(existing) - known:
                raise RuntimeError('database schema is newer than this program')
            for version, statements in MIGRATIONS:
                digest = _checksum(statements)
                if version in existing:
                    if existing[version] != digest:
                        raise RuntimeError('database migration checksum mismatch')
                    continue
                if any(previous < version and previous not in existing for previous, _ in MIGRATIONS):
                    raise RuntimeError('database migration history has a gap')
                for statement in statements:
                    self.db.execute(statement)
                self.db.execute('INSERT INTO schema_migrations VALUES (?, ?)', (version, digest))
                existing[version] = digest
        self._transaction(migrate)

    def _event(self, kind, task_id=None, incident_id=None, step_name=None):
        self.db.execute('INSERT INTO events(kind,task_id,incident_id,step_name) VALUES(?,?,?,?)', (kind, task_id, incident_id, step_name))

    def create_task(self, task_id, workflow, steps):
        _identifier(task_id, 'task ID'); _identifier(workflow, 'workflow')
        if not steps or len(steps) > 32:
            raise ValueError('provide 1 to 32 steps')
        for step in steps:
            _identifier(step, 'step name')
        if len(set(steps)) != len(steps):
            raise ValueError('step names must be unique')
        def create():
            self.db.execute('INSERT INTO tasks VALUES(?,?)', (task_id, workflow))
            self.db.executemany('INSERT INTO steps(task_id, position, name, status) VALUES(?,?,?,\'pending\')', [(task_id, n, name) for n, name in enumerate(steps)])
            self._event('task_created', task_id)
        self._transaction(create)

    def begin_step(self, task_id, step_name, key, *, expected_binding=None):
        _identifier(task_id, 'task ID'); _identifier(step_name, 'step name'); _identifier(key, 'operation key')
        def begin():
            if self.db.execute("SELECT 1 FROM handoffs WHERE task_id=? AND state='queued'", (task_id,)).fetchone():
                raise ValueError('task is handed off; no new action may be dispatched')
            reservation = self.db.execute('SELECT operation_key,provider,account,fingerprint FROM operation_bindings WHERE task_id=? AND step_name=?', (task_id, step_name)).fetchone()
            if expected_binding is not None and (reservation is None or
                    (reservation['provider'], reservation['account'], reservation['fingerprint']) != expected_binding):
                raise ValueError('action does not match the reserved operation')
            if reservation is not None and reservation['operation_key'] != key:
                raise ValueError('operation key does not match the reserved step')
            owner = self.db.execute('SELECT task_id,step_name FROM operation_bindings WHERE operation_key=?', (key,)).fetchone()
            if owner is not None and (owner['task_id'], owner['step_name']) != (task_id, step_name):
                raise ValueError('operation key belongs to a different reserved step')
            row = self.db.execute('SELECT position,status,operation_key FROM steps WHERE task_id=? AND name=?', (task_id, step_name)).fetchone()
            if row is None:
                raise ValueError('unknown task or step')
            if row['operation_key'] == key and row['status'] in ('intent', 'unknown', 'confirmed'):
                raise ValueError('operation already recorded; do not dispatch it again')
            if row['status'] != 'pending':
                raise ValueError('step already has an operation; do not retry an uncertain action')
            pending = self.db.execute("SELECT count(*) FROM steps WHERE task_id=? AND position<? AND status != 'confirmed'", (task_id, row['position'])).fetchone()[0]
            if pending:
                raise ValueError('earlier steps must be confirmed first')
            self.db.execute("UPDATE steps SET status='intent', operation_key=? WHERE task_id=? AND name=?", (key, task_id, step_name))
            self._event('step_intent', task_id, step_name=step_name)
            return 'intent'
        return self._transaction(begin)

    def record_outcome(self, task_id, step_name, outcome):
        _identifier(task_id, 'task ID'); _identifier(step_name, 'step name')
        if outcome not in ('confirmed', 'unknown'):
            raise ValueError('outcome must be confirmed or unknown')
        def record():
            row = self.db.execute('SELECT status FROM steps WHERE task_id=? AND name=?', (task_id, step_name)).fetchone()
            if row is None or row['status'] not in ('intent', 'unknown', outcome):
                raise ValueError('step must have an existing intent')
            if row['status'] == outcome:
                return
            self.db.execute('UPDATE steps SET status=? WHERE task_id=? AND name=?', (outcome, task_id, step_name))
            self._event('step_' + outcome, task_id, step_name=step_name)
        self._transaction(record)

    def declare_incident(self, incident_id, dependency):
        _identifier(incident_id, 'incident ID'); _identifier(dependency, 'dependency')
        def declare():
            self.db.execute("INSERT INTO incidents VALUES(?,?,'active')", (incident_id, dependency))
            self._event('incident_declared', incident_id=incident_id)
        self._transaction(declare)

    def handoff(self, task_id, incident_id):
        _identifier(task_id, 'task ID'); _identifier(incident_id, 'incident ID')
        def queue():
            incident = self.db.execute('SELECT state FROM incidents WHERE id=?', (incident_id,)).fetchone()
            if incident is None or incident['state'] != 'active':
                raise ValueError('handoff requires an active incident')
            self.db.execute("INSERT INTO handoffs VALUES(?,?,'queued')", (task_id, incident_id))
            self._event('handed_off', task_id, incident_id)
        self._transaction(queue)

    def end_incident(self, incident_id):
        _identifier(incident_id, 'incident ID')
        def end():
            result = self.db.execute("UPDATE incidents SET state='ended' WHERE id=? AND state='active'", (incident_id,))
            if result.rowcount != 1:
                raise ValueError('incident not found or already ended')
            self._event('incident_ended', incident_id=incident_id)
        self._transaction(end)

    def resolve_handoff(self, task_id):
        _identifier(task_id, 'task ID')
        def resolve():
            pending = self.db.execute("SELECT count(*) FROM steps WHERE task_id=? AND status != 'confirmed'", (task_id,)).fetchone()[0]
            if pending:
                raise ValueError('all steps must be recorded as confirmed before resolving handoff')
            result = self.db.execute("UPDATE handoffs SET state='resolved' WHERE task_id=? AND state='queued'", (task_id,))
            if result.rowcount != 1:
                raise ValueError('queued handoff not found')
            self._event('handoff_resolved', task_id)
        self._transaction(resolve)

    def snapshot(self):
        # Keep all reads in one consistent SQLite snapshot. Do not reuse this
        # connection concurrently from other threads.
        self.db.execute('BEGIN')
        try:
            result = self._snapshot()
            self.db.execute('COMMIT')
            return result
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def _snapshot(self):
        tasks = []
        for task in self.db.execute('SELECT id,workflow FROM tasks ORDER BY id'):
            steps = [dict(row) for row in self.db.execute('SELECT name,status,operation_key FROM steps WHERE task_id=? ORDER BY position', (task['id'],))]
            states = [step['status'] for step in steps]
            status = ('unknown' if any(s in ('intent', 'unknown') for s in states) else
                      'done' if all(s == 'confirmed' for s in states) else
                      'half-done' if 'confirmed' in states else 'not started')
            tasks.append({'id': task['id'], 'workflow': task['workflow'], 'status': status, 'steps': steps})
        return {'tasks': tasks,
                'incidents': [dict(r) for r in self.db.execute('SELECT id,dependency,state FROM incidents ORDER BY id')],
                'handoffs': [dict(r) for r in self.db.execute('SELECT task_id,incident_id,state FROM handoffs ORDER BY task_id')],
                'events': [dict(r) for r in self.db.execute('SELECT sequence,kind,task_id,incident_id,step_name,created_at FROM events ORDER BY sequence')]}
