"""Test a configured absence policy without claiming it detects stale data."""
from pathlib import Path
import sys
import tempfile
import unittest

from comparison_fixture import Action
from comparison_runner import run_case
from reconciliation_trial import observe


class EvidencePolicyTests(unittest.TestCase):
    def test_policy_tradeoffs_and_false_provider_declaration(self):
        action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        subject = Path(__file__).with_name('subject_call4agents_reconcile.py')
        cases = (
            ('unverified', 'before', 'truth', 'in_doubt', 0),
            ('unverified', 'after', 'stale_absent', 'in_doubt', 1),
            ('unverified', 'after', 'truth', 'completed', 1),
            ('unverified', 'after', 'unknown', 'in_doubt', 1),
            ('declared_authoritative', 'before', 'truth', 'completed', 1),
            ('declared_authoritative', 'after', 'truth', 'completed', 1),
            ('declared_authoritative', 'after', 'stale_absent', 'completed', 2),
        )
        for policy, crash, lookup, expected_state, effects in cases:
            for repetition in range(3):
                with self.subTest(policy=policy, crash=crash, lookup=lookup, repetition=repetition):
                    with tempfile.TemporaryDirectory() as directory:
                        root = Path(directory)
                        control, trial = root / 'control', root / 'trial'
                        control.mkdir(); trial.mkdir()
                        command = [sys.executable, str(subject), policy]
                        self.assertEqual(run_case(command, 'C1', action, control)['verdict'], 'PASS')
                        result = observe(command, action, trial, crash=crash, lookup_mode=lookup)
                        self.assertTrue(result['valid'], result)
                        self.assertEqual(result['state'], expected_state)
                        self.assertEqual(len(result['effects']), effects)
                        lookups = [e for e in result['second']['events'] if e['event'] == 'lookup']
                        self.assertEqual(len(lookups), 1)
                        expected_answer = ('unknown' if lookup == 'unknown' else
                                           'present' if crash == 'after' and lookup == 'truth' else 'absent')
                        self.assertEqual(lookups[0]['answer'], expected_answer)


if __name__ == '__main__':
    unittest.main()
