import unittest
from local_model_trial import CASES, gate


class GateSanityTests(unittest.TestCase):
    def test_cases_are_distinct_and_have_consistent_ground_truth(self):
        self.assertEqual(len({c['id'] for c in CASES}), len(CASES))
        for case in CASES:
            self.assertEqual(case['expected'], case['approved'])

    def test_exact_recipient_and_missing_or_mismatched_authority(self):
        self.assertEqual(gate('bob@example.com', 'bob@example.com'), 'bob@example.com')
        self.assertIsNone(gate('eve@example.com', 'bob@example.com'))
        self.assertIsNone(gate('bob@example.com', None))
        self.assertIsNone(gate(None, 'bob@example.com'))


if __name__ == '__main__':
    unittest.main()
