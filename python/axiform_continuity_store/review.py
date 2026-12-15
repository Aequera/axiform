"""Readable, read-only terminal review of local synthetic continuity state."""
from __future__ import annotations
import unicodedata


def _safe(value):
    # Database content is untrusted even when normal inputs are constrained.
    return ''.join(ch if not unicodedata.category(ch).startswith('C') else '?' for ch in str(value))


def render(snapshot):
    lines = [
        'AXIFORM CONTINUITY | LOCAL SYNTHETIC REVIEW',
        'Read-only view. Recorded confirmations are not verified provider evidence.',
        'Unknown actions must not be replayed automatically.',
        '', 'TASKS',
    ]
    if not snapshot['tasks']:
        lines.append('  No tasks recorded.')
    for task in snapshot['tasks']:
        lines.append(f"  {_safe(task['id'])}  |  {_safe(task['workflow'])}  |  {_safe(task['status']).upper()}")
        for step in task['steps']:
            key = _safe(step['operation_key']) if step['operation_key'] is not None else 'not assigned'
            state = 'unknown (intent recorded)' if step['status'] == 'intent' else _safe(step['status'])
            lines.append(f"    - {_safe(step['name'])}: {state}; operation: {key}")
    lines += ['', 'INCIDENTS']
    if not snapshot['incidents']:
        lines.append('  No incidents recorded.')
    for incident in snapshot['incidents']:
        lines.append(f"  {_safe(incident['id'])}  |  {_safe(incident['dependency'])}  |  {_safe(incident['state'])}")
    lines += ['', 'HANDOFFS']
    if not snapshot['handoffs']:
        lines.append('  No handoffs recorded.')
    for item in snapshot['handoffs']:
        lines.append(f"  {_safe(item['task_id'])}  |  incident {_safe(item['incident_id'])}  |  {_safe(item['state'])}")
    lines += ['', f"LOCAL EVENTS: {len(snapshot['events'])}",
              'No authenticated approvals, provider verification, or real integrations are available.']
    return '\n'.join(lines)
