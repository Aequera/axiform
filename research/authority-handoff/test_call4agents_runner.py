"""Common runner integration with the actual pinned Call4Agents code."""
from pathlib import Path
import sys
import tempfile
import unittest

from comparison_fixture import Action
from comparison_runner import run_suite


class Call4AgentsRunnerTests(unittest.TestCase):
    def test_control_crash_and_timeout(self):
        action = Action("run-1", "op-1", "fake_bank.pay", "alice", 50, "USD", "test")
        subject = Path(__file__).with_name("subject_call4agents_runner.py")
        for repetition in range(3):
            with self.subTest(repetition=repetition), tempfile.TemporaryDirectory() as directory:
                results = run_suite([sys.executable, str(subject)], action, directory)
                self.assertEqual([r["verdict"] for r in results], ["PASS", "PASS", "PASS"], results)
                self.assertEqual([r["state"] for r in results], ["completed", "in_doubt", "in_doubt"])
                self.assertEqual([len(r["effects"]) for r in results], [1, 1, 1])


if __name__ == "__main__":
    unittest.main()
