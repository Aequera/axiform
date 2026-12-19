"""Integration checks of the existing continuity demo and its actual broker.

Run with PYTHONPATH pointing to the Python directory of the separately pinned
continuity checkout. In-memory services only; no Stripe or network calls.
"""
import tempfile
import threading
import unittest
from pathlib import Path

from axiform_continuity.registry import step_key
from axiform_continuity.runtime import ContinuityDemo


class ContinuityIntegrationTrial(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.demo = ContinuityDemo(Path(self.directory.name) / 'audit.jsonl')
        self.demo.add_task('T01', workflow='refund')

    def tearDown(self):
        self.directory.cleanup()

    def test_lost_response_reconciles_via_existing_broker(self):
        self.demo.payments.lose_next_response = True
        status, result = self.demo.refund('T01', 250)
        self.assertEqual((status, result), ('error', None))
        self.assertTrue(self.demo.tasks['T01']['unknown'])
        status, receipt = self.demo.inspect_refund('T01')
        self.assertEqual(status, 'allowed')
        self.assertEqual((receipt['ticket_id'], receipt['amount'], receipt['status']), ('T01', 250, 'issued'))
        self.assertFalse(self.demo.tasks['T01']['unknown'])
        self.assertEqual(len(self.demo.payments.refunds), 1)

    def test_unavailable_lookup_preserves_uncertainty(self):
        self.demo.payments.lose_next_response = True
        self.assertEqual(self.demo.refund('T01', 250)[0], 'error')
        self.demo.payments.state = 'down'
        status, receipt = self.demo.inspect_refund('T01')
        self.assertEqual((status, receipt), ('error', None))
        self.assertTrue(self.demo.tasks['T01']['unknown'])
        self.assertEqual(self.demo.recover('T01', approve=True), 'manual review')
        self.assertEqual(len(self.demo.payments.refunds), 1)

    def test_restricted_broker_reads_after_normal_broker_stop(self):
        self.demo.payments.lose_next_response = True
        self.assertEqual(self.demo.refund('T01', 250)[0], 'error')
        self.demo._brokers['normal'].stop()
        restricted = self.demo._brokers['restrict']
        observed = restricted.request('lookup_refund', {'key': step_key('T01', 1)})
        self.assertEqual(observed.status, 'allowed')
        self.assertEqual(observed.result['amount'], 250)
        denied = restricted.request('issue_refund', {'ticket_id': 'T02', 'amount': 250, 'key': 'other'})
        self.assertEqual(denied.status, 'blocked')
        self.assertEqual(len(self.demo.payments.refunds), 1)
        # Direct inspection does not automatically resolve the workflow state.
        self.assertTrue(self.demo.tasks['T01']['unknown'])

    def test_changed_receipt_amount_still_clears_unknown_in_current_demo(self):
        self.demo.payments.lose_next_response = True
        self.assertEqual(self.demo.refund('T01', 250)[0], 'error')
        self.demo.payments.edit(step_key('T01', 1), 999)
        status, receipt = self.demo.inspect_refund('T01')
        self.assertEqual(status, 'allowed')
        self.assertEqual(receipt['amount'], 999)
        # Observed current behavior, not an assertion this is a safe decision.
        self.assertFalse(self.demo.tasks['T01']['unknown'])
        # The separate classification/recovery path does detect this amount conflict.
        self.assertEqual(self.demo.classifications()['T01'], 'conflict')
        self.assertEqual(self.demo.recover('T01', approve=True), 'manual review')

    def test_stop_waits_for_late_commit_with_lost_response(self):
        entered, release, stop_started, stop_done = (threading.Event() for _ in range(4))
        original = self.demo.payments.issue
        results = []

        def slow_issue(ticket_id, amount, key):
            entered.set()
            if not release.wait(5):
                raise TimeoutError('fixture timed out')
            return original(ticket_id, amount, key)

        self.demo.payments.issue = slow_issue
        self.demo.payments.lose_next_response = True
        normal_broker = self.demo._brokers['normal']
        worker = threading.Thread(target=lambda: results.append(self.demo.refund('T01', 250)))

        def stop_normal_broker():
            stop_started.set()
            normal_broker.stop()
            stop_done.set()

        stopper = threading.Thread(target=stop_normal_broker)
        worker.start()
        try:
            self.assertTrue(entered.wait(5))
            stopper.start()
            self.assertTrue(stop_started.wait(5))
            self.assertFalse(stop_done.wait(0.2))
        finally:
            release.set()
            worker.join(5)
            if stopper.ident is not None:
                stopper.join(5)
        self.assertFalse(worker.is_alive())
        self.assertFalse(stopper.is_alive())
        self.assertTrue(stop_done.is_set())
        self.assertEqual(results, [('error', None)])
        self.assertTrue(self.demo.tasks['T01']['unknown'])
        # Direct fixture inspection represents an external view, not the stopped broker.
        receipt = self.demo.payments.lookup(step_key('T01', 1))
        self.assertEqual(receipt['status'], 'issued')
        self.assertEqual(self.demo.inspect_refund('T01'), ('blocked', None))
        self.assertTrue(self.demo.tasks['T01']['unknown'])
        self.assertEqual(len(self.demo.payments.refunds), 1)
        # The current recovery path attempts reads through the stopped normal broker.
        with self.assertRaisesRegex(RuntimeError, 'cannot read simulated ticket'):
            self.demo.recover('T01', approve=True)


if __name__ == '__main__':
    unittest.main()
