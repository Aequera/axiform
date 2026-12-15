"""Tests use fake authentication and do not authorize actual recovery."""
import tempfile
import unittest
from pathlib import Path
from axiform_continuity_store.operator import OperatorReview
from axiform_continuity_store.store import Store
from axiform_oversight.approvals import ApprovalError


class OperatorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.store = Store(Path(self.directory.name) / 'state')
        self.addCleanup(self.store.close)
        self.store.create_task('T1', 'test', ['first'])
        self.proposal = {'kind': 'review-only', 'destination': 'synthetic'}
        self.review = OperatorReview(self.store, lambda name, secret: name == 'operator' and secret == 'test')

    def issue(self):
        return self.review.request('T1', self.proposal, 'operator', 'test')

    def test_default_deny_and_wrong_credential(self):
        with self.assertRaises(ApprovalError):
            OperatorReview(self.store).request('T1', self.proposal, 'operator', 'test')
        with self.assertRaises(ApprovalError):
            self.review.request('T1', self.proposal, 'operator', 'wrong')

    def test_one_use_and_restart_invalidates(self):
        token = self.issue()
        self.assertFalse(OperatorReview(self.store, lambda *_: True).check_once(token, 'T1', self.proposal))
        self.assertTrue(self.review.check_once(token, 'T1', self.proposal))
        self.assertFalse(self.review.check_once(token, 'T1', self.proposal))

    def test_changed_task_or_substituted_proposal_denied(self):
        token = self.issue()
        self.store.begin_step('T1', 'first', 'key1')
        self.assertFalse(self.review.check_once(token, 'T1', self.proposal))
        token = self.issue()
        self.assertFalse(self.review.check_once(token, 'T1', {'kind': 'other'}))
        self.assertFalse(self.review.check_once(token, 'T1', self.proposal))

    def test_expired_token_denied(self):
        clock = [10.0]
        review = OperatorReview(self.store, lambda *_: True, clock=lambda: clock[0])
        token = review.request('T1', self.proposal, 'operator', 'test')
        clock[0] += 121
        self.assertFalse(review.check_once(token, 'T1', self.proposal))


if __name__ == '__main__':
    unittest.main()
