"""Conservative classifications for the simulated support workflow."""
from collections import Counter


def classify(task, ticket, refund=None):
    """Unknown and suspicious outcomes take precedence over other states.

    Never assume a failed connection implies an action was not performed.
    """
    if task.get('suspicious'):
        return 'suspicious'
    if task.get('unknown'):
        return 'unknown'
    if task['workflow'] == 'refund' and refund is not None and (
        refund.get('ticket_id') != task['ticket_id'] or refund.get('status') != 'issued'
        or refund.get('amount') != task.get('refund_amount')
    ):
        return 'conflict'
    refund_ok = (task['workflow'] != 'refund' or
                 (refund is not None and refund.get('ticket_id') == task['ticket_id'] and refund.get('status') == 'issued'))
    if ticket['status'] == 'closed' and task.get('closure_confirmed') and refund_ok:
        return 'done'
    if ticket['status'] == 'closed':
        return 'conflict'
    if ticket['version'] != task['expected_version']:
        return 'conflict'
    if task.get('human_resolved') or refund_ok and task['workflow'] == 'refund':
        return 'half-done'
    return 'not started'


def counts(classifications):
    result = Counter(classifications.values())
    return {name: result[name] for name in ('done', 'not started', 'half-done', 'conflict', 'suspicious', 'unknown')}
