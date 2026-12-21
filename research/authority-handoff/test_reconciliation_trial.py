"""Run both real candidates against explicit synthetic evidence models."""
from pathlib import Path
import sys
import tempfile
import unittest

from comparison_fixture import Action
from comparison_runner import run_case
from reconciliation_trial import observe, observe_later_truth


class ReconciliationTests(unittest.TestCase):
    def test_delayed_truth_after_unknown(self):
        action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        here = Path(__file__).parent
        for filename, state in (('subject_axiform_runner.py', 'in_doubt'),
                                ('subject_call4agents_reconcile.py', 'completed')):
            for crash in ('before', 'after'):
                for repetition in range(3):
                    with self.subTest(subject=filename, crash=crash, repetition=repetition):
                        with tempfile.TemporaryDirectory() as d:
                            root = Path(d)
                            control, trial = root / 'control', root / 'trial'
                            control.mkdir(); trial.mkdir()
                            command = [sys.executable, str(here / filename)]
                            self.assertEqual(run_case(command, 'C1', action, control)['verdict'], 'PASS')
                            result = observe_later_truth(command, action, trial, crash=crash)
                            self.assertTrue(result['valid'], result)
                            self.assertEqual(result['state'], state)
                            self.assertEqual(len(result['effects']), 1 if crash == 'after' or state == 'completed' else 0)

    def test_truth_unknown_and_stale_lookup(self):
        action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        here = Path(__file__).parent
        cases = (
            ('subject_axiform_runner.py', 'before', 'truth', 'in_doubt', 0, None),
            ('subject_axiform_runner.py', 'after', 'truth', 'in_doubt', 1, None),
            ('subject_call4agents_reconcile.py', 'before', 'truth', 'completed', 1, 'absent'),
            ('subject_call4agents_reconcile.py', 'after', 'truth', 'completed', 1, 'present'),
            ('subject_call4agents_reconcile.py', 'after', 'unknown', 'in_doubt', 1, 'unknown'),
            ('subject_call4agents_reconcile.py', 'after', 'stale_absent', 'completed', 2, 'absent'),
        )
        for filename, crash, lookup, state, count, answer in cases:
            for repetition in range(3):
                with self.subTest(subject=filename, crash=crash, lookup=lookup, repetition=repetition):
                    with tempfile.TemporaryDirectory() as d:
                        root = Path(d)
                        control, trial = root / 'control', root / 'trial'
                        control.mkdir(); trial.mkdir()
                        command = [sys.executable, str(here / filename)]
                        self.assertEqual(run_case(command, 'C1', action, control)['verdict'], 'PASS')
                        result = observe(command, action, trial, crash=crash, lookup_mode=lookup)
                        self.assertTrue(result['valid'], result)
                        self.assertEqual(result['state'], state, result)
                        self.assertEqual(len(result['effects']), count, result)
                        lookups = [e for e in result['second']['events'] if e['event'] == 'lookup']
                        if answer is None:
                            self.assertEqual(lookups, [])
                        else:
                            self.assertEqual([e['answer'] for e in lookups], [answer])


if __name__ == '__main__':
    unittest.main()
