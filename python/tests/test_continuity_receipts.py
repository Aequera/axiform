"""Candidate matching must not be confused with verified provider evidence."""
import unittest
from axiform_continuity_store.receipts import ExpectedOperation, ReceiptCheck, compare_receipt


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.operation = ExpectedOperation('example', 'tenant-1', 'key-1', 'refund', 'ticket-1', 2500, 'USD')
        self.receipt = {**self.operation.__dict__, 'status': 'completed'}

    def test_exact_match_still_needs_provider_verification(self):
        self.assertEqual(compare_receipt(self.operation, self.receipt), ReceiptCheck.MATCH_REQUIRES_VERIFICATION)

    def test_any_mismatched_scope_or_action_is_conflict(self):
        for field, value in [('provider','other'), ('account','other'), ('operation_key','other'),
                             ('action','other'), ('resource','other'), ('amount_minor',2501), ('currency','EUR')]:
            with self.subTest(field=field):
                self.assertEqual(compare_receipt(self.operation, {**self.receipt, field:value}), ReceiptCheck.CONFLICT)

    def test_missing_or_incomplete_or_nonfinal_receipts_are_unknown(self):
        for value in (None, {}, {**self.receipt, 'status':'pending'}, {**self.receipt, 'status':'rejected'},
                      {**self.receipt, 'amount_minor': True}):
            with self.subTest(value=value):
                self.assertEqual(compare_receipt(self.operation, value), ReceiptCheck.UNKNOWN)

    def test_invalid_operation_is_rejected(self):
        for amount in (0, -1, True):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                ExpectedOperation('p', 'a', 'k', 'refund', 'r', amount, 'USD')


if __name__ == '__main__':
    unittest.main()
