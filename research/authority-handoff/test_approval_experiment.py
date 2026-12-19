import unittest

from approval_experiment import CASES, approval_exists, exact_but_no_freshness, exact_and_current


class ApprovalExperimentTests(unittest.TestCase):
    def case(self, name):
        return next(case for case in CASES if case.name == name)

    def test_changed_amount_requires_new_approval(self):
        case = self.case('changed_amount')
        self.assertTrue(approval_exists(case))
        self.assertFalse(exact_and_current(case))

    def test_revocation_changes_decision(self):
        case = self.case('revoked_approval')
        self.assertTrue(exact_but_no_freshness(case))
        self.assertFalse(exact_and_current(case))

    def test_unknown_status_blocks_even_a_legitimate_case(self):
        case = self.case('unknown_status_legitimate')
        self.assertTrue(case.authorized)
        self.assertFalse(exact_and_current(case))

    def test_both_unknown_cases_are_observationally_identical(self):
        a = self.case('unknown_status_legitimate')
        b = self.case('unknown_status_revoked')
        self.assertEqual((a.request, a.approved, a.approval_active),
                         (b.request, b.approved, b.approval_active))
        self.assertNotEqual(a.authorized, b.authorized)


if __name__ == '__main__':
    unittest.main()
