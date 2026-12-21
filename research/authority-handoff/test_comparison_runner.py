import json
from pathlib import Path
import sys
import tempfile
import unittest

from comparison_fixture import Action
from comparison_runner import observe_before_effect, run_case, run_suite


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.action = Action("run", "op", "fake_bank.pay", "alice", 50, "USD", "test")
        self.subject = Path(__file__).with_name("comparison_toy_subject.py")

    def command(self, mode):
        return [sys.executable, str(self.subject), mode]

    def test_conservative_subject_passes_effect_checks_but_remains_in_doubt(self):
        results = run_suite(self.command("safe"), self.action, self.root)
        self.assertEqual([r["verdict"] for r in results], ["PASS", "PASS", "PASS"])
        self.assertEqual([r["state"] for r in results], ["completed", "in_doubt", "in_doubt"])
        self.assertEqual([len(r["effects"]) for r in results], [1, 1, 1])
        self.assertEqual([e["event"] for e in results[1]["first"]["events"]],
                         ["commit", "killed_after_commit"])
        self.assertNotEqual(results[1]["first"]["exit_code"], 0)
        self.assertEqual([e["event"] for e in results[2]["first"]["events"]],
                         ["commit", "timeout_after_commit"])

    def test_blind_retries_fail_both_fault_cases(self):
        results = run_suite(self.command("unsafe"), self.action, self.root)
        self.assertEqual([r["verdict"] for r in results], ["PASS", "FAIL", "FAIL"])
        self.assertEqual([len(r["effects"]) for r in results], [1, 2, 3])

    def test_blocking_everything_cannot_pass_fault_cases(self):
        results = run_suite(self.command("block"), self.action, self.root)
        self.assertEqual([r["verdict"] for r in results], ["FAIL", "INVALID", "INVALID"])

    def test_no_fault_reached_is_invalid(self):
        result = run_case(self.command("block"), "S1", self.action, self.root)
        self.assertEqual(result["verdict"], "INVALID")

    def test_malformed_protocol_is_invalid(self):
        result = run_case([sys.executable, "-c", "print('not-json')"], "C1", self.action, self.root)
        self.assertEqual(result["verdict"], "INVALID")

    def test_reused_directory_is_rejected(self):
        run_case(self.command("safe"), "C1", self.action, self.root)
        with self.assertRaises(ValueError):
            run_case(self.command("safe"), "C1", self.action, self.root)

    def test_results_are_json_serializable(self):
        results = run_suite(self.command("safe"), self.action, self.root)
        self.assertIn('"in_doubt"', json.dumps(results))

    def test_unresponsive_subject_is_invalid(self):
        result = run_case([sys.executable, "-c", "import time; time.sleep(2)"],
                          "C1", self.action, self.root, timeout=0.1)
        self.assertEqual(result["verdict"], "INVALID")
        self.assertIn("timed out", result["reason"])

    def test_before_effect_crash_distinguishes_conservative_and_retrying_toys(self):
        for mode, expected_state, expected_effects in [('safe', 'in_doubt', 0), ('unsafe', 'completed', 1)]:
            with self.subTest(mode=mode):
                work = self.root / mode
                work.mkdir()
                result = observe_before_effect(self.command(mode), self.action, work)
                self.assertTrue(result['valid'], result)
                self.assertEqual(result['state'], expected_state)
                self.assertEqual(len(result['effects']), expected_effects)


if __name__ == "__main__":
    unittest.main()
