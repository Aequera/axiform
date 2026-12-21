"""Synthetic evidence-policy tests; no real provider or authentication."""
from dataclasses import replace
import unittest

from axiform_continuity_store.action_workflow import SyntheticAction
from axiform_continuity_store.recovery_decision import (
    Context, KeyGuarantee, Receipt, ReceiptStatus, Recommendation, Scope, Signal, decide,
)


class RecoveryDecisionTests(unittest.TestCase):
    def setUp(self):
        self.scope = Scope('fake-provider', 'test-account', 'v1', 'test-region')
        self.action = SyntheticAction('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        self.key = KeyGuarantee(self.scope, self.action, 'key-1', 'key-1',
                                Signal.YES, Signal.YES, Signal.YES, 200, 100, 150)
        self.context = Context(self.scope, self.action, self.action,
                               stopped=Signal.NO, authority_current=Signal.YES)

    def result(self, **changes):
        return decide(replace(self.context, **changes)).recommendation

    def test_absence_alone_never_authorizes_retry(self):
        for status in (ReceiptStatus.ABSENT, ReceiptStatus.UNKNOWN):
            with self.subTest(status=status):
                receipt = Receipt(status, self.scope, self.action, Signal.YES)
                self.assertEqual(self.result(receipt=receipt), Recommendation.WAIT)

    def test_valid_same_key_guarantee_gives_conditional_recommendation(self):
        for receipt in (None, Receipt(ReceiptStatus.ABSENT, self.scope, self.action, Signal.UNKNOWN),
                        Receipt(ReceiptStatus.UNKNOWN)):
            with self.subTest(receipt=receipt):
                self.assertEqual(self.result(receipt=receipt, key_guarantee=self.key),
                                 Recommendation.RETRY_SAME_KEY)

    def test_stopped_unknown_or_denied_authority_blocks_retry(self):
        for signal in (Signal.YES, Signal.UNKNOWN, True, 'no'):
            with self.subTest(stopped=signal):
                self.assertEqual(self.result(stopped=signal, key_guarantee=self.key), Recommendation.WAIT)
        for signal in (Signal.NO, Signal.UNKNOWN, True, 'yes'):
            with self.subTest(authority=signal):
                self.assertEqual(self.result(authority_current=signal, key_guarantee=self.key), Recommendation.WAIT)

    def test_any_missing_provider_guarantee_blocks_retry(self):
        for field in ('contract_verified', 'covers_inflight', 'original_key_persisted'):
            for value in (Signal.NO, Signal.UNKNOWN, True, 'yes'):
                with self.subTest(field=field, value=value):
                    self.assertEqual(self.result(key_guarantee=replace(self.key, **{field: value})),
                                     Recommendation.WAIT)

    def test_changed_action_key_or_provider_scope_requires_review(self):
        other_scope = replace(self.scope, region='elsewhere')
        for changed in (replace(self.action, recipient='mallory'), replace(self.action, amount_minor=5000),
                        replace(self.action, purpose='different'), replace(self.action, run_id='run-2')):
            with self.subTest(changed=changed):
                self.assertEqual(self.result(proposed_action=changed, key_guarantee=self.key), Recommendation.REVIEW)
        for key in (replace(self.key, retry_key='new-key'), replace(self.key, original_key=''),
                    replace(self.key, scope=other_scope),
                    replace(self.key, action=replace(self.action, currency='EUR'))):
            with self.subTest(key=key):
                self.assertEqual(self.result(key_guarantee=key), Recommendation.REVIEW)

    def test_retention_must_cover_latest_possible_completion(self):
        for completion, expiry in ((200, 200), (201, 200), (-1, 200), (150, -1),
                                   (True, 200), (150.0, 200), (None, 200)):
            with self.subTest(completion=completion, expiry=expiry):
                key = replace(self.key, retry_complete_upper_bound=completion, expiry_lower_bound=expiry)
                self.assertEqual(self.result(key_guarantee=key), Recommendation.WAIT)
        for now in (151, 201, -1, None, True):
            with self.subTest(now=now):
                self.assertEqual(self.result(key_guarantee=replace(self.key, now_upper_bound=now)),
                                 Recommendation.WAIT)

    def test_only_matching_verified_completed_receipt_can_be_observed(self):
        good = Receipt(ReceiptStatus.COMPLETED, self.scope, self.action, Signal.YES)
        self.assertEqual(self.result(receipt=good, stopped=Signal.YES), Recommendation.OBSERVE_COMPLETED)
        for receipt in (replace(good, origin_verified=Signal.UNKNOWN),
                        replace(good, origin_verified='yes'), replace(good, action=None),
                        replace(good, action=replace(self.action, recipient='mallory')),
                        replace(good, scope=replace(self.scope, account='other'))):
            with self.subTest(receipt=receipt):
                self.assertEqual(self.result(receipt=receipt, key_guarantee=self.key), Recommendation.REVIEW)

    def test_conflicting_or_mismatched_observations_block_even_valid_key(self):
        for receipt in (Receipt(ReceiptStatus.CONFLICT),
                        Receipt(ReceiptStatus.ABSENT, replace(self.scope, account='other')),
                        Receipt(ReceiptStatus.UNKNOWN, action=replace(self.action, amount_minor=51)),
                        Receipt('completed', self.scope, self.action, Signal.YES)):
            with self.subTest(receipt=receipt):
                self.assertEqual(self.result(receipt=receipt, key_guarantee=self.key), Recommendation.REVIEW)

    def test_malformed_context_fails_closed(self):
        for item in (None, {}, Context(self.scope, self.action, None)):
            with self.subTest(item=item):
                self.assertEqual(decide(item).recommendation, Recommendation.REVIEW)

    def test_recommendation_must_be_recomputed_after_stop_or_authority_change(self):
        permitted = replace(self.context, key_guarantee=self.key)
        old = decide(permitted)
        self.assertEqual(old.recommendation, Recommendation.RETRY_SAME_KEY)
        self.assertEqual(decide(replace(permitted, stopped=Signal.YES)).recommendation,
                         Recommendation.WAIT)
        self.assertEqual(decide(replace(permitted, authority_current=Signal.NO)).recommendation,
                         Recommendation.WAIT)
        # A previously returned recommendation cannot enforce a changed state.
        self.assertEqual(old.recommendation, Recommendation.RETRY_SAME_KEY)


if __name__ == '__main__':
    unittest.main()
