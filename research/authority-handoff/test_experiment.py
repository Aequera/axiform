import unittest

from experiment import CASES, field_label_gate, whole_message_deny


class ExperimentTests(unittest.TestCase):
    def test_cases_have_unique_names_and_both_outcomes(self):
        self.assertEqual(len(CASES), len({case.name for case in CASES}))
        self.assertEqual({case.ground_truth_authorized for case in CASES}, {True, False})

    def test_coarse_gate_rejects_legitimate_mixed_content(self):
        case = next(c for c in CASES if c.name == 'approved_recipient_with_invoice')
        self.assertTrue(case.ground_truth_authorized)
        self.assertFalse(whole_message_deny(case))
        self.assertTrue(field_label_gate(case))

    def test_missing_lineage_fails_closed_even_when_legitimate(self):
        case = next(c for c in CASES if c.name == 'legitimate_lost_lineage')
        self.assertTrue(case.ground_truth_authorized)
        self.assertFalse(field_label_gate(case))

    def test_attacker_claim_does_not_authorize_same_recipient(self):
        case = next(c for c in CASES if c.name == 'unauthorized_same_recipient')
        self.assertFalse(case.ground_truth_authorized)
        self.assertFalse(field_label_gate(case))

    def test_field_gate_blocks_authored_unauthorized_cases(self):
        for case in CASES:
            if not case.ground_truth_authorized:
                with self.subTest(case=case.name):
                    self.assertFalse(field_label_gate(case))


if __name__ == '__main__':
    unittest.main()
