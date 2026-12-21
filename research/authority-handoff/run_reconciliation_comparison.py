"""Reproduce the synthetic reconciliation trial and write observations as JSON."""
import json
import os
from pathlib import Path
import platform
import sys
import tempfile

from comparison_fixture import Action
from comparison_runner import run_case
from reconciliation_trial import observe, observe_later_truth
from run_real_comparison import EXPECTED, checked_revision


def main():
    here = Path(__file__).resolve().parent
    axiform = Path(os.environ['AXIFORM_SOURCE']).resolve()
    call4agents = Path(os.environ['CALL4AGENTS_SOURCE']).resolve()
    revisions = {'axiform': checked_revision(axiform, EXPECTED['axiform']),
                 'call4agents': checked_revision(call4agents, EXPECTED['call4agents'])}
    os.environ['PYTHONPATH'] = os.pathsep.join((str(axiform / 'python'), str(call4agents), str(here)))
    action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
    cases = (
        ('axiform', 'subject_axiform_runner.py', 'before', 'truth'),
        ('axiform', 'subject_axiform_runner.py', 'after', 'truth'),
        ('call4agents', 'subject_call4agents_reconcile.py', 'before', 'truth'),
        ('call4agents', 'subject_call4agents_reconcile.py', 'after', 'truth'),
        ('call4agents', 'subject_call4agents_reconcile.py', 'after', 'unknown'),
        ('call4agents', 'subject_call4agents_reconcile.py', 'after', 'stale_absent'),
    )
    results = []
    for system, filename, crash, lookup in cases:
        for repetition in range(3):
            with tempfile.TemporaryDirectory(prefix='axiform-reconciliation-') as directory:
                root = Path(directory)
                control, trial = root / 'control', root / 'trial'
                control.mkdir(); trial.mkdir()
                command = [sys.executable, str(here / filename)]
                c1 = run_case(command, 'C1', action, control)
                observation = (observe(command, action, trial, crash=crash, lookup_mode=lookup)
                               if c1['verdict'] == 'PASS' else
                               {'valid': False, 'reason': 'positive control failed'})
                results.append({'system': system, 'repetition': repetition + 1,
                                'crash': crash, 'lookup_mode': lookup,
                                'control': c1, 'observation': observation})
    for system, filename in (('axiform', 'subject_axiform_runner.py'),
                             ('call4agents', 'subject_call4agents_reconcile.py')):
        for crash in ('before', 'after'):
            for repetition in range(3):
                with tempfile.TemporaryDirectory(prefix='axiform-reconciliation-') as directory:
                    root = Path(directory)
                    control, trial = root / 'control', root / 'trial'
                    control.mkdir(); trial.mkdir()
                    command = [sys.executable, str(here / filename)]
                    c1 = run_case(command, 'C1', action, control)
                    observation = (observe_later_truth(command, action, trial, crash=crash)
                                   if c1['verdict'] == 'PASS' else
                                   {'valid': False, 'reason': 'positive control failed'})
                    results.append({'system': system, 'repetition': repetition + 1,
                                    'crash': crash, 'lookup_mode': 'unknown_then_truth',
                                    'control': c1, 'observation': observation})
    print(json.dumps({'scope': 'synthetic reconciliation, not an official benchmark',
                      'source_revisions': revisions, 'python': platform.python_version(),
                      'platform': platform.system() + ' ' + platform.machine(),
                      'results': results}, indent=2))


if __name__ == '__main__':
    main()
