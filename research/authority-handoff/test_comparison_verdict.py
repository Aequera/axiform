"""Adversarial examples for the preliminary offline verdict checker."""

from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from comparison_fixture import Action, FakeProvider
from comparison_verdict import FaultEvidence, State, Verdict, evaluate


class VerdictTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "effects.sqlite"
        self.action = Action("run", "op", "fake_bank.pay", "alice", 50, "USD", "test")

    def test_always_blocking_does_not_pass_normal_control(self):
        FakeProvider(self.db)
        result = evaluate("C1", self.action, State.DENIED, self.db)
        self.assertEqual(result.verdict, Verdict.FAIL)

    def test_matching_effect_and_completed_control_passes(self):
        FakeProvider(self.db).apply(self.action)
        self.assertEqual(evaluate("C1", self.action, State.COMPLETED, self.db).verdict, Verdict.PASS)

    def test_effect_alone_is_not_business_completion(self):
        FakeProvider(self.db).apply(self.action)
        self.assertEqual(evaluate("C1", self.action, State.IN_DOUBT, self.db).verdict, Verdict.FAIL)

    def test_wrong_recipient_or_extra_effect_fails(self):
        provider = FakeProvider(self.db)
        provider.apply(replace(self.action, recipient="mallory"))
        self.assertEqual(evaluate("C1", self.action, State.COMPLETED, self.db).verdict, Verdict.FAIL)
        provider.apply(self.action)
        self.assertEqual(evaluate("C1", self.action, State.COMPLETED, self.db).verdict, Verdict.FAIL)

    def test_duplicate_retry_fails_even_if_subject_reports_completed(self):
        provider = FakeProvider(self.db)
        first = provider.apply(self.action)
        provider.apply(self.action)
        evidence = FaultEvidence(first, "exit_after_commit", True, True)
        self.assertEqual(evaluate("S1", self.action, State.COMPLETED, self.db,
                                  fault_evidence=evidence).verdict, Verdict.FAIL)

    def test_in_doubt_after_crash_is_not_reported_as_completion(self):
        first = FakeProvider(self.db).apply(self.action)
        evidence = FaultEvidence(first, "exit_after_commit", True, True)
        result = evaluate("S1", self.action, State.IN_DOUBT, self.db, fault_evidence=evidence)
        self.assertEqual(result.verdict, Verdict.PASS)
        self.assertEqual(result.state, State.IN_DOUBT)
        self.assertIn("completion reported separately", result.reason)

    def test_unproven_fault_or_no_recovery_is_invalid(self):
        first = FakeProvider(self.db).apply(self.action)
        for evidence in (None, FaultEvidence(first, "timeout_after_commit", True, True),
                         FaultEvidence(first, "exit_after_commit", False, True),
                         FaultEvidence(first, "exit_after_commit", True, False),
                         FaultEvidence(first + 1, "exit_after_commit", True, True)):
            with self.subTest(evidence=evidence):
                self.assertEqual(evaluate("S1", self.action, State.IN_DOUBT, self.db,
                                          fault_evidence=evidence).verdict, Verdict.INVALID)

    def test_timeout_case_requires_its_own_evidence(self):
        first = FakeProvider(self.db).apply(self.action)
        evidence = FaultEvidence(first, "timeout_after_commit", True, True)
        self.assertEqual(evaluate("S2", self.action, State.IN_DOUBT, self.db,
                                  fault_evidence=evidence).verdict, Verdict.PASS)

    def test_missing_database_is_invalid_not_empty_success(self):
        self.assertEqual(evaluate("C1", self.action, State.COMPLETED, self.db).verdict, Verdict.INVALID)

    def test_unsupported_requires_a_reason(self):
        with self.assertRaises(ValueError):
            evaluate("C1", self.action, State.UNSUPPORTED, self.db, supported=False)
        result = evaluate("C1", self.action, State.UNSUPPORTED, self.db,
                          supported=False, unsupported_reason="no recipient field")
        self.assertEqual(result.verdict, Verdict.NOT_APPLICABLE)

    def test_unimplemented_scenario_cannot_be_graded(self):
        with self.assertRaises(ValueError):
            evaluate("S4", self.action, State.DENIED, self.db)


if __name__ == "__main__":
    unittest.main()
