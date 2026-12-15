"""Synthetic support workflow using the durable journal.

For controlled demos only. Simulated service state is independent and in memory;
there is no remote receipt verification, authenticated approval or auto-replay.
"""
from __future__ import annotations

import hashlib
from .store import Store
from axiform_continuity.services import Helpdesk, Payments


class SyntheticWorkflow:
    STEPS = ('read_ticket', 'issue_refund', 'close_ticket')

    def __init__(self, store: Store, helpdesk: Helpdesk, payments: Payments):
        if not isinstance(helpdesk, Helpdesk) or not isinstance(payments, Payments):
            raise TypeError('only simulated services are supported')
        self.store, self.helpdesk, self.payments = store, helpdesk, payments

    def create(self, task_id: str):
        # Fixture creation is deliberately separate from the persistent journal.
        # A failed fixture creation after registration needs manual inspection.
        self.store.create_task(task_id, 'synthetic_refund', list(self.STEPS))
        self.helpdesk.add(task_id)

    def run_next(self, task_id: str):
        snapshot = self.store.snapshot()
        tasks = {task['id']: task for task in snapshot['tasks']}
        if task_id not in tasks:
            raise ValueError('unknown task')
        task = tasks[task_id]
        if any(item['task_id'] == task_id and item['state'] == 'queued' for item in snapshot['handoffs']):
            return 'manual review'
        if task['status'] == 'unknown':
            return 'manual review'
        if task['status'] == 'done':
            return 'already done'
        step = next(item for item in task['steps'] if item['status'] == 'pending')
        name = step['name']
        # Stable, bounded key; SQLite rejects any second dispatch for this step.
        key = 'op-' + hashlib.sha256((task_id + '\0' + name).encode()).hexdigest()[:48]
        self.store.begin_step(task_id, name, key)
        try:
            if name == 'read_ticket':
                self.helpdesk.read(task_id)
            elif name == 'issue_refund':
                self.payments.issue(task_id, 2500, key)
            elif name == 'close_ticket':
                # Only close the unchanged fixture. A version conflict stays unknown.
                self.helpdesk.close(task_id, 1, 'Synthetic support response', key)
            else:
                raise ValueError('unknown workflow step')
        except Exception:
            self.store.record_outcome(task_id, name, 'unknown')
            return 'manual review'
        self.store.record_outcome(task_id, name, 'confirmed')
        return 'confirmed'

    def incident(self, task_id: str, incident_id: str):
        self.store.declare_incident(incident_id, 'helpdesk')
        self.store.handoff(task_id, incident_id)

    def snapshot(self):
        return self.store.snapshot()
