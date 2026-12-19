import unittest

from remote_stop_trial import LostResponse, RemoteService, local_stop_only, remote_reconcile, stop_and_cancel


class RemoteStopTrialTests(unittest.TestCase):
    def test_local_stop_does_not_cancel_remote_queue(self):
        service = RemoteService()
        service.submit()
        self.assertEqual(local_stop_only(service), 'local_stop_complete')
        service.commit()
        self.assertEqual(service.effects, 1)

    def test_cooperative_cancel_before_commit_blocks_fixture_commit(self):
        service = RemoteService()
        service.submit()
        self.assertTrue(stop_and_cancel(service))
        self.assertEqual(remote_reconcile(service), 'cancel_confirmed')
        with self.assertRaises(ValueError):
            service.commit()
        self.assertEqual(service.effects, 0)

    def test_cancel_after_commit_does_not_undo_effect(self):
        service = RemoteService()
        service.submit()
        service.commit()
        self.assertFalse(stop_and_cancel(service))
        self.assertEqual(remote_reconcile(service), 'effect_confirmed')
        self.assertEqual(service.effects, 1)

    def test_lost_ack_requires_receipt_lookup(self):
        service = RemoteService()
        service.submit()
        with self.assertRaises(LostResponse):
            service.commit(lose_response=True)
        self.assertEqual(remote_reconcile(service), 'effect_confirmed')
        self.assertEqual(service.effects, 1)

    def test_unavailable_lookup_preserves_unknown_without_retry(self):
        service = RemoteService()
        service.submit()
        with self.assertRaises(LostResponse):
            service.commit(lose_response=True)
        service.visible = False
        self.assertEqual(remote_reconcile(service), 'unknown')
        self.assertEqual(service.effects, 1)

    def test_uncommitted_queue_is_not_reported_as_cancelled(self):
        service = RemoteService()
        service.submit()
        self.assertEqual(remote_reconcile(service), 'pending')


if __name__ == '__main__':
    unittest.main()
