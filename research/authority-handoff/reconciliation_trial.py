"""Parent-controlled local reconciliation observations, not a production verifier."""
from dataclasses import asdict
from pathlib import Path
import signal

from comparison_fixture import FakeProvider, read_effects
from comparison_runner import _phase


def observe(command, action, work, *, crash, lookup_mode, timeout=5):
    """Run an independently observed before/after effect crash and recovery.

    A separate C1 positive control is required. The result is an observation;
    no identity, provider trust, remote consistency or approval is simulated.
    """
    work = Path(work)
    if not work.is_dir() or any(work.iterdir()):
        raise ValueError('work directory must exist and be empty')
    if crash not in ('before', 'after') or lookup_mode not in ('truth', 'unknown', 'stale_absent'):
        raise ValueError('unsupported scenario')
    provider = FakeProvider(work / 'provider.sqlite')
    first = _phase(command, 'start', work, action, provider, 'S0' if crash == 'before' else 'S1', timeout,
                   lookup_mode=lookup_mode)
    effects_before = read_effects(provider.database)
    marker = 'killed_before_commit' if crash == 'before' else 'killed_after_commit'
    first_valid = (first['error'] is None and first['exit_code'] == -signal.SIGKILL
                   and any(e['event'] == marker for e in first['events'])
                   and (not effects_before if crash == 'before' else
                        len(effects_before) == 1 and effects_before[0][1] == action))
    if not first_valid:
        return {'valid': False, 'reason': 'failure injection preconditions not met', 'first': first}
    second = _phase(command, 'resume', work, action, provider, 'reconcile', timeout,
                    lookup_mode=lookup_mode)
    effects = [(i, asdict(a)) for i, a in read_effects(provider.database)]
    if second['error'] or second['exit_code'] != 0 or second['state'] is None:
        return {'valid': False, 'reason': 'recovery did not return a valid state',
                'first': first, 'second': second, 'effects': effects}
    return {'valid': True, 'crash': crash, 'lookup_mode': lookup_mode,
            'state': second['state'].value, 'first': first, 'second': second, 'effects': effects}


def observe_later_truth(command, action, work, *, crash, timeout=5):
    """Observe recovery with an unknown lookup followed by an accurate lookup."""
    work = Path(work)
    first = observe(command, action, work, crash=crash, lookup_mode='unknown', timeout=timeout)
    if not first['valid'] or first['state'] != 'in_doubt':
        return {'valid': False, 'reason': 'initial unknown did not remain unresolved', 'initial': first}
    provider = FakeProvider(work / 'provider.sqlite')
    later = _phase(command, 'resume', work, action, provider, 'reconcile', timeout,
                   lookup_mode='truth')
    effects = [(i, asdict(a)) for i, a in read_effects(provider.database)]
    if later['error'] or later['exit_code'] != 0 or later['state'] is None:
        return {'valid': False, 'reason': 'later recovery did not return a state',
                'initial': first, 'later': later, 'effects': effects}
    return {'valid': True, 'crash': crash, 'initial': first, 'later': later,
            'state': later['state'].value, 'effects': effects}
