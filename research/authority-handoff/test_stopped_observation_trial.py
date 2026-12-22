"""Synthetic late-outcome observation; no effectful recovery is authorized."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from single_use_gate_trial import SingleUseToyGate
from stopped_observation_trial import FixtureProvider, observe


class StoppedObservationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.gate = SingleUseToyGate(self.root / 'gate.sqlite')
        self.provider = FixtureProvider(self.root / 'provider.sqlite')
        self.gate._change('authorize')
        self.ticket = self.gate.issue('send')
        self.assertTrue(self.gate.admit_once(self.ticket, 'send', local=False))
        self.gate._change('stop')

    def test_late_effect_can_be_observed_after_stop_without_a_retry(self):
        before = observe(self.gate, self.provider, self.ticket, 'fixture-account')
        self.assertEqual(before, {'status': 'unknown', 'stop_still_active': True})
        self.provider.commit(self.ticket, 'send', 'fixture-account')
        script = str(Path(__file__).with_name('stopped_observation_trial.py'))
        result = subprocess.run([sys.executable, script, str(self.root), str(self.ticket)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout),
                         {'status': 'matching_fixture_receipt', 'stop_still_active': True})
        self.assertFalse(self.gate.admit_once(self.ticket, 'send', local=False))
        self.assertEqual(self.provider.count(), 1)
        self.assertEqual(self.gate.snapshot()['state'][1], 1)

    def test_absence_never_becomes_a_proof_or_enables_dispatch(self):
        for _ in range(3):
            self.assertEqual(observe(self.gate, self.provider, self.ticket, 'fixture-account')['status'], 'unknown')
        self.assertFalse(self.gate.admit_once(self.ticket, 'send', local=False))
        self.assertEqual(self.provider.count(), 0)

    def test_conflicting_account_or_action_does_not_match(self):
        for changed_action, account in (('send', 'different-account'), ('different-action', 'fixture-account')):
            with self.subTest(action=changed_action, account=account), tempfile.TemporaryDirectory() as d:
                provider = FixtureProvider(Path(d) / 'provider.sqlite')
                provider.commit(self.ticket, changed_action, account)
                result = observe(self.gate, provider, self.ticket, 'fixture-account')
                self.assertEqual(result, {'status': 'conflict', 'stop_still_active': True})
                self.assertFalse(self.gate.admit_once(self.ticket, 'send', local=False))

    def test_fixture_same_key_does_not_create_another_effect(self):
        self.provider.commit(self.ticket, 'send', 'fixture-account')
        self.provider.commit(self.ticket, 'send', 'fixture-account')
        self.assertEqual(self.provider.count(), 1)
        with self.assertRaises(ValueError):
            self.provider.commit(self.ticket, 'different-action', 'fixture-account')
        self.assertEqual(self.provider.count(), 1)

    def test_cannot_observe_unadmitted_or_local_ticket(self):
        with self.assertRaises(ValueError):
            observe(self.gate, self.provider, self.ticket + 1, 'fixture-account')
        other = SingleUseToyGate(self.root / 'other.sqlite')
        other._change('authorize')
        ticket = other.issue('send')
        self.assertTrue(other.admit_once(ticket, 'send', local=True))
        with self.assertRaises(ValueError):
            observe(other, self.provider, ticket, 'fixture-account')


if __name__ == '__main__':
    unittest.main()
