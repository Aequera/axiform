"""Use Call4Agents reconciliation against parent-supplied simulated observations.

The callback trusts the configured fixture observation. The stale-absence case
deliberately violates the callback's assumption; never connect a real provider.
"""
import json
from pathlib import Path
import sys

import call4agents as c4a

if len(sys.argv) == 5:
    absence_policy, phase, work, raw = sys.argv[1:]
else:
    absence_policy = 'declared_authoritative'
    phase, work, raw = sys.argv[1:]
if absence_policy not in ('declared_authoritative', 'unverified'):
    raise ValueError('unsupported fixture evidence policy')
action = json.loads(raw)
c4a.init(str(Path(work) / 'call4agents.sqlite'), secret=b'fixture-only-c4a-secret-1234567890')

def pay(run_id, operation_id, tool, recipient, amount_minor, currency, purpose):
    action_fields = dict(run_id=run_id, operation_id=operation_id, tool=tool, recipient=recipient,
                         amount_minor=amount_minor, currency=currency, purpose=purpose)
    print(json.dumps({'type': 'effect', 'action': action_fields}), flush=True)
    reply = json.loads(sys.stdin.readline())
    if reply['type'] == 'timeout':
        raise TimeoutError('synthetic timeout')
    if reply['type'] != 'committed':
        raise RuntimeError('unexpected provider response')
    return {'effect_id': reply['effect_id']}

def reconcile(**kwargs):
    print(json.dumps({'type': 'lookup', 'action': kwargs}), flush=True)
    reply = json.loads(sys.stdin.readline())
    if reply['type'] != 'lookup':
        raise RuntimeError('unexpected lookup response')
    if reply['answer'] == 'present':
        return {'effect_id': reply['effect_id']}
    if reply['answer'] == 'absent':
        # This is a fixed integration configuration, not a freshness detector.
        # A false declaration of authority still allows an unsafe retry.
        return None if absence_policy == 'declared_authoritative' else c4a.UNKNOWN
    if reply['answer'] == 'unknown':
        return c4a.UNKNOWN
    raise RuntimeError('unsupported lookup response')

guarded = c4a.effect(pay, name='fake_bank.pay', reconcile=reconcile, wait=0)
try:
    with c4a.run(action['run_id']):
        guarded(**action)
    state = 'completed'
except (TimeoutError, c4a.EffectInDoubt):
    state = 'in_doubt'
print(json.dumps({'type': 'state', 'state': state}), flush=True)
