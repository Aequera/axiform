"""Synthetic decision-plus-provider experiments; never production enforcement."""
from pathlib import Path
import tempfile
import threading
import unittest

from axiform_continuity_store.action_workflow import SyntheticAction
from axiform_continuity_store.recovery_decision import (
    Context, KeyGuarantee, Recommendation, Scope, Signal, decide,
)
from comparison_fixture import Action, FakeProvider, read_effects
from inflight_evidence_trial import DeduplicatingFixture


class RecoveryCandidateExperiments(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / 'fixture.sqlite'
        self.provider = FakeProvider(self.db)
        self.action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        self.synthetic = SyntheticAction(**self.action.__dict__)
        scope = Scope('fake', 'test-account', 'v1', 'test-region')
        self.guarantee = KeyGuarantee(scope, self.synthetic, 'same-key', 'same-key',
                                      Signal.YES, Signal.YES, Signal.YES, 200, 100, 150)
        self.context = Context(scope, self.synthetic, self.synthetic, Signal.NO, Signal.YES,
                               key_guarantee=self.guarantee)

    def test_same_key_recommendation_and_simulated_provider_guarantee(self):
        provider = DeduplicatingFixture(self.provider)
        entered, release, joined = (threading.Event() for _ in range(3))
        results, errors = [], []
        def call(**kwargs):
            try:
                results.append(provider.apply(self.action, 'same-key', **kwargs))
            except Exception as exc:
                errors.append(repr(exc))
        first = threading.Thread(target=call, kwargs={'entered': entered, 'release': release})
        second = threading.Thread(target=call, kwargs={'joined': joined})
        first.start()
        try:
            self.assertTrue(entered.wait(5))
            self.assertEqual(read_effects(self.db), [])
            self.assertEqual(decide(self.context).recommendation, Recommendation.RETRY_SAME_KEY)
            second.start()
            self.assertTrue(joined.wait(5))
        finally:
            release.set()
            first.join(5)
            if second.ident is not None:
                second.join(5)
        self.assertFalse(first.is_alive())
        self.assertFalse(second.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(sorted(results), [1, 1])
        self.assertEqual(len(read_effects(self.db)), 1)

    def test_false_guarantee_assertion_can_still_cause_duplicate(self):
        # Demonstrates the prototype cannot verify caller assertions.
        self.assertEqual(decide(self.context).recommendation, Recommendation.RETRY_SAME_KEY)
        self.provider.apply(self.action)
        self.provider.apply(self.action)
        self.assertEqual(len(read_effects(self.db)), 2)

    def test_no_guarantee_means_no_retry_recommendation(self):
        context = Context(self.context.scope, self.synthetic, self.synthetic,
                          Signal.NO, Signal.YES)
        self.assertEqual(decide(context).recommendation, Recommendation.WAIT)
        self.assertEqual(read_effects(self.db), [])


if __name__ == '__main__':
    unittest.main()
