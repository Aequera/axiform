"""Synthetic full-action experiment on the existing durable journal.

No real providers, sensitive data, approvals, or production safety claims.
"""
from dataclasses import asdict, dataclass, fields

from .operations import bind_operation, operation_fingerprint
from .store import _identifier


@dataclass(frozen=True)
class SyntheticAction:
    run_id: str
    operation_id: str
    tool: str
    recipient: str
    amount_minor: int
    currency: str
    purpose: str

    def __post_init__(self):
        _identifier(self.run_id, 'run ID')
        _identifier(self.operation_id, 'operation ID')
        for field in fields(self):
            value = getattr(self, field.name)
            if field.name == 'amount_minor':
                if type(value) is not int or value <= 0:
                    raise ValueError('amount must be a positive integer')
            elif not isinstance(value, str) or not value.strip():
                raise ValueError('action fields must be nonempty strings')
        if self.tool != 'fake_bank.pay':
            raise ValueError('only the synthetic fixture tool is supported')
        operation_fingerprint(asdict(self))  # bound the synthetic payload


class SyntheticActionWorkflow:
    """One synthetic action per run; uncertain outcome needs manual review."""
    def __init__(self, store, provider):
        self.store, self.provider = store, provider

    def create(self, action):
        if not isinstance(action, SyntheticAction):
            raise TypeError('expected SyntheticAction')
        self.store.create_task(action.run_id, 'synthetic_action', ['dispatch'])
        # Separate transactions: a crash between them leaves an unbound task,
        # which dispatch rejects; it never grants permission to execute.
        bind_operation(self.store, action.run_id, 'dispatch', action.operation_id,
                       'fixture', 'fixture', asdict(action))

    def dispatch(self, action):
        if not isinstance(action, SyntheticAction):
            raise TypeError('expected SyntheticAction')
        digest = operation_fingerprint(asdict(action))
        row = self.store.db.execute(
            'SELECT operation_key,provider,account,fingerprint FROM operation_bindings '
            'WHERE task_id=? AND step_name=?', (action.run_id, 'dispatch')).fetchone()
        if row is None or tuple(row) != (action.operation_id, 'fixture', 'fixture', digest):
            raise ValueError('action does not match the reserved operation')
        task = next((t for t in self.store.snapshot()['tasks'] if t['id'] == action.run_id), None)
        if task is None:
            raise ValueError('unknown run')
        if task['status'] == 'done':
            return 'completed'
        if task['status'] == 'unknown':
            return 'in_doubt'
        self.store.begin_step(action.run_id, 'dispatch', action.operation_id,
                              expected_binding=('fixture', 'fixture', digest))
        try:
            self.provider.apply(action)
        except Exception:
            self.store.record_outcome(action.run_id, 'dispatch', 'unknown')
            return 'in_doubt'
        self.store.record_outcome(action.run_id, 'dispatch', 'confirmed')
        return 'completed'
