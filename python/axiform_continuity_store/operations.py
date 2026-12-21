"""Synthetic-only durable operation reservations. Does not dispatch actions."""
import hashlib
import json
from .store import _identifier


def operation_fingerprint(action_fields):
    """Fingerprint synthetic action data only; this does not provide secrecy."""
    if not isinstance(action_fields, dict):
        raise ValueError('action fields must be a dictionary')
    canonical = json.dumps(action_fields, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)
    if len(canonical.encode()) > 4096:
        raise ValueError('action fields exceed the synthetic limit')
    return hashlib.sha256(canonical.encode()).hexdigest()


def bind_operation(store, task_id, step_name, operation_key, provider, account, action_fields):
    """Record a payload fingerprint once. Never pass secrets or personal data.

    A hash is not encryption and may reveal low-entropy data through guessing.
    Reservation is not an intent, approval, provider receipt, or permission to run.
    """
    for value, label in ((task_id, 'task ID'), (step_name, 'step'), (operation_key, 'key'),
                         (provider, 'provider'), (account, 'account')):
        _identifier(value, label)
    digest = operation_fingerprint(action_fields)
    def reserve():
        step = store.db.execute('SELECT status FROM steps WHERE task_id=? AND name=?', (task_id, step_name)).fetchone()
        if step is None or step['status'] != 'pending':
            raise ValueError('operation requires a pending registered step')
        if store.db.execute("SELECT 1 FROM handoffs WHERE task_id=? AND state='queued'", (task_id,)).fetchone():
            raise ValueError('handed off task cannot reserve new actions')
        if store.db.execute('SELECT 1 FROM operation_bindings WHERE operation_key=? OR (task_id=? AND step_name=?)', (operation_key, task_id, step_name)).fetchone():
            raise ValueError('operation key or step already reserved')
        if store.db.execute('SELECT 1 FROM steps WHERE operation_key=?', (operation_key,)).fetchone():
            raise ValueError('operation key already used by a step')
        store.db.execute('INSERT INTO operation_bindings VALUES (?,?,?,?,?,?)',
                         (operation_key, task_id, step_name, provider, account, digest))
        store._event('operation_reserved', task_id, step_name=step_name)
        return digest
    return store._transaction(reserve)
