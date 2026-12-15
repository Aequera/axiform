"""Run the fully synthetic Agent Continuity story; no network calls."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from .registry import step_key
from .runtime import ContinuityDemo


def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run_demo():
    with tempfile.TemporaryDirectory(prefix='axiform-continuity-') as directory:
        demo = ContinuityDemo(Path(directory) / 'incident-ledger.jsonl')
        for number in range(1, 6):
            task = f'T{number:02}'
            demo.add_task(task)
            demo.read(task)
            _require(demo.close(task)[0] == 'allowed', 'normal close failed')

        # The refund is committed before the helpdesk becomes unavailable.
        demo.add_task('T06', 'refund')
        demo.read('T06')
        _require(demo.refund('T06')[0] == 'allowed', 'simulated refund failed')
        demo.helpdesk.state = 'down'
        demo.ledger.record('incident', 'T06', dependency='helpdesk', state='down')
        demo.handoff('T06')

        for number in range(7, 13):
            task = f'T{number:02}'
            demo.add_task(task)  # synthetic intake available outside the helpdesk
            demo.handoff(task, human_resolved=number <= 9)
        demo.helpdesk.edit('T07', 'Synthetic out-of-band edit')
        restricted = demo._brokers['restrict'].request('close_ticket', {
            'ticket_id': 'T08', 'expected_version': 1,
            'note': 'Synthetic support response', 'key': step_key('T08', 1)})
        demo.helpdesk.state = 'up'
        demo.ledger.record('incident', 'T06', dependency='helpdesk', state='restored')
        before = demo.classifications()
        _require(demo.recover('T08') == 'approval required', 'unapproved recovery not held')
        _require(demo.recover('T07', approve=True) == 'manual review', 'conflict not held')
        for number in range(6, 13):
            task = f'T{number:02}'
            reviewed_ticket = demo.read(task) if task == 'T07' else None
            _require(demo.recover(task, approve=True, conflict_choice=(task == 'T07'), reviewed_ticket=reviewed_ticket) == 'applied', 'approved recovery failed')
        repeated = demo.recover('T06', approve=True)
        after = demo.classifications()

        # A second independent case shows the lost-response and compromised-window rules.
        extra = ContinuityDemo(Path(directory) / 'review-ledger.jsonl')
        extra.add_task('U01', 'refund')
        extra.read('U01')
        extra.payments.lose_next_response = True
        status, _ = extra.refund('U01')
        unknown_before = extra.classifications()['U01'] == 'unknown'
        no_unsafe_replay = extra.recover('U01', approve=True) == 'manual review'
        lookup_status, receipt = extra.inspect_refund('U01')
        unknown_checked = (status == 'error' and unknown_before and no_unsafe_replay and
                           lookup_status == 'allowed' and receipt is not None and
                           extra.classifications()['U01'] == 'half-done')
        extra.tasks['U01']['suspicious'] = True
        extra.ledger.record('review_required', 'U01', reason='simulated compromise window', proposed='consider compensation')
        suspicious_found = (extra.classifications()['U01'] == 'suspicious' and
                            extra.recover('U01', approve=True) == 'manual review')
        from .reconcile import counts
        return {
            'counts_before': counts(before), 'counts_after': counts(after),
            'refunds': list(demo.payments.refunds.values()),
            'ledger_verified': demo.ledger.verify() != 'genesis',
            'idempotent': repeated == 'already done' and len(demo.payments.refunds) == 1,
            'conflict_approved': after['T07'] == 'done',
            'restricted_write_blocked': restricted.status == 'blocked',
            'unknown_checked': unknown_checked, 'suspicious_found': suspicious_found,
            'audit_events': demo.ledger.events(),
        }


def main():
    result = run_demo()
    print('AXIFORM AGENT CONTINUITY — SIMULATION (synthetic data only)')
    print('Incident: helpdesk unavailable after one refund; seven tasks handed off.')
    print('Before recovery:', json.dumps(result['counts_before'], sort_keys=True))
    print('A simulated operator reviewed the conflict and approved recovery actions.')
    print('After recovery: ', json.dumps(result['counts_after'], sort_keys=True))
    print('Refunds:', len(result['refunds']), '| Repeated recovery changed nothing:', result['idempotent'])
    print('Lost response checked before retry:', result['unknown_checked'])
    print('Suspected compromise held for review:', result['suspicious_found'])
    print('Restricted write blocked:', result['restricted_write_blocked'])
    print('Ledger verified:', result['ledger_verified'], '| Workflow events:', len(result['audit_events']))
    print('Simulation only; not a production integration or security guarantee.')


if __name__ == '__main__':
    main()
