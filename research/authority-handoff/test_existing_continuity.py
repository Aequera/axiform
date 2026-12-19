"""Exercise existing Axiform continuity payment fixture, not a live provider.

Set AXIFORM_CONTINUITY_CHECKOUT to a separately checked-out Axiform repository
containing python/axiform_continuity/services.py. See REMOTE_STOP_TRIAL.md.
"""
import importlib.util
import os
from pathlib import Path
import unittest

path = Path(os.environ['AXIFORM_CONTINUITY_CHECKOUT']) / 'python/axiform_continuity/services.py'
spec = importlib.util.spec_from_file_location('continuity_trial_services', path)
services = importlib.util.module_from_spec(spec)
spec.loader.exec_module(services)


class ExistingContinuityChecks(unittest.TestCase):
    def test_lost_response_is_confirmed_by_lookup(self):
        payments = services.Payments()
        payments.lose_next_response = True
        with self.assertRaises(services.UnknownOutcome):
            payments.issue('ticket-1', 250, 'request-1')
        receipt = payments.lookup('request-1')
        self.assertEqual(receipt['status'], 'issued')
        self.assertEqual(len(payments.refunds), 1)

    def test_unavailable_service_cannot_confirm_outcome(self):
        payments = services.Payments()
        payments.lose_next_response = True
        with self.assertRaises(services.UnknownOutcome):
            payments.issue('ticket-1', 250, 'request-1')
        payments.state = 'down'
        with self.assertRaises(services.Unavailable):
            payments.lookup('request-1')
        self.assertEqual(len(payments.refunds), 1)

    def test_same_request_key_returns_same_receipt_in_fixture(self):
        payments = services.Payments()
        first = payments.issue('ticket-1', 250, 'request-1')
        second = payments.issue('ticket-1', 250, 'request-1')
        self.assertEqual(first, second)
        self.assertEqual(len(payments.refunds), 1)
        with self.assertRaises(services.Conflict):
            payments.issue('ticket-1', 300, 'request-1')


if __name__ == '__main__':
    unittest.main()
