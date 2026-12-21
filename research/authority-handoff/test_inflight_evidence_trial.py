"""Deterministic demonstration of in-flight negative-lookup ambiguity."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from comparison_fixture import Action, FakeProvider
from inflight_evidence_trial import DeduplicatingFixture, run_trial


class InflightEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')

    def test_fresh_empty_lookup_does_not_mean_inflight_request_will_not_commit(self):
        result = run_trial(self.root / 'blind.sqlite', self.action, 'blind')
        self.assertEqual(result['events'][:2], ['original_accepted_not_committed', 'lookup_empty'])
        self.assertEqual(result['effect_count'], 2)

    def test_waiting_avoids_duplicate_but_does_not_cancel_original(self):
        result = run_trial(self.root / 'hold.sqlite', self.action, 'hold')
        self.assertEqual(result['events'][:2], ['original_accepted_not_committed', 'lookup_empty'])
        self.assertEqual(result['effect_count'], 1)

    def test_provider_guaranteed_same_key_joins_inflight_request(self):
        result = run_trial(self.root / 'idempotent.sqlite', self.action, 'idempotent')
        self.assertIn('retry_joined_original', result['events'])
        self.assertEqual(result['effect_count'], 1)
        self.assertEqual(result['result_ids'], [1, 1])

    def test_fixture_rejects_reusing_key_for_different_action(self):
        fixture = DeduplicatingFixture(FakeProvider(self.root / 'key.sqlite'))
        fixture.apply(self.action, 'same-key')
        with self.assertRaises(ValueError):
            fixture.apply(replace(self.action, amount_minor=5000), 'same-key')


if __name__ == '__main__':
    unittest.main()
