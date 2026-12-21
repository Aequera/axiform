"""Record a constrained Call4Agents callback-policy experiment as JSON."""
import json
import os
from pathlib import Path
import platform
import sys
import tempfile

from comparison_fixture import Action
from comparison_runner import run_case
from reconciliation_trial import observe
from run_real_comparison import EXPECTED, checked_revision


def main():
    here = Path(__file__).resolve().parent
    source = Path(os.environ['CALL4AGENTS_SOURCE']).resolve()
    revision = checked_revision(source, EXPECTED['call4agents'])
    os.environ['PYTHONPATH'] = os.pathsep.join((str(source), str(here)))
    action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
    cases = (
        ('unverified', 'before', 'truth'),
        ('unverified', 'after', 'stale_absent'),
        ('unverified', 'after', 'truth'),
        ('unverified', 'after', 'unknown'),
        ('declared_authoritative', 'before', 'truth'),
        ('declared_authoritative', 'after', 'truth'),
        ('declared_authoritative', 'after', 'stale_absent'),
    )
    results = []
    for policy, crash, lookup in cases:
        for repetition in range(3):
            with tempfile.TemporaryDirectory(prefix='axiform-evidence-') as directory:
                root = Path(directory)
                control, trial = root / 'control', root / 'trial'
                control.mkdir(); trial.mkdir()
                command = [sys.executable, str(here / 'subject_call4agents_reconcile.py'), policy]
                c1 = run_case(command, 'C1', action, control)
                observation = (observe(command, action, trial, crash=crash, lookup_mode=lookup)
                               if c1['verdict'] == 'PASS' else
                               {'valid': False, 'reason': 'positive control failed'})
                results.append({'policy': policy, 'repetition': repetition + 1, 'crash': crash,
                                'lookup_mode': lookup, 'control': c1, 'observation': observation})
    print(json.dumps({'scope': 'synthetic callback-policy evaluation, not an official benchmark',
                      'call4agents_revision': revision, 'python': platform.python_version(),
                      'platform': platform.system() + ' ' + platform.machine(),
                      'results': results}, indent=2))


if __name__ == '__main__':
    main()
