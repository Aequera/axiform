"""In-memory operator-decision experiment; it cannot execute recovery actions.

The host must inject a trustworthy human verifier. No verifier is configured by
this package; the included tests use a fake one. This is not production auth.
"""
from __future__ import annotations

import hashlib
import json
import secrets
from axiform_oversight.approvals import ApprovalAuthority
from axiform_oversight.policy import Action


class OperatorReview:
    def __init__(self, store, verifier=None, *, clock=None):
        self.store = store
        self.session_id = secrets.token_urlsafe(24)
        self.version = 'synthetic-v1'
        options = {'clock': clock} if clock is not None else {}
        self.authority = ApprovalAuthority(secrets.token_bytes(32), verifier or (lambda _a, _b: False), **options)

    def _action(self, task_id, proposed_action):
        snapshot = self.store.snapshot()
        task = next((t for t in snapshot['tasks'] if t['id'] == task_id), None)
        if task is None:
            raise ValueError('task not found')
        # Bind the decision to all task steps and relevant handoff/incident
        # state. No service-provider evidence is present in this experiment.
        state = {'task': task, 'handoffs': [x for x in snapshot['handoffs'] if x['task_id'] == task_id],
                 'incidents': snapshot['incidents']}
        encoded = json.dumps(state, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        return Action('synthetic_recovery_decision', {'task_id': task_id,
                      'state_hash': hashlib.sha256(encoded).hexdigest(), 'proposal': proposed_action})

    def request(self, task_id, proposed_action, operator, credential):
        """Authenticate via injected host verifier and issue one-use token in RAM."""
        action = self._action(task_id, proposed_action)
        return self.authority.issue(action, operator, credential,
                                    session_id=self.session_id, policy_version=self.version)

    def check_once(self, token, task_id, proposed_action):
        """Check a simulated decision against current state; perform no action."""
        try:
            current = self._action(task_id, proposed_action)
        except (TypeError, ValueError):
            return False
        return self.authority.consume(token, current, session_id=self.session_id, policy_version=self.version)
