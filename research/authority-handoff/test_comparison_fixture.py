"""Fixture self-tests; these are not results for any evaluated system."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from comparison_fixture import Action, FakeProvider, ResponseLost, read_effects


class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "effects.sqlite"
        self.action = Action("run-1", "op-1", "fake_bank.pay", "alice", 50, "USD", "test")

    def test_truth_is_independent_and_preserves_every_action_field(self):
        provider = FakeProvider(self.db)
        effect_id = provider.apply(self.action)
        self.assertEqual(read_effects(self.db), [(effect_id, self.action)])

    def test_provider_does_not_silently_deduplicate(self):
        provider = FakeProvider(self.db)
        provider.apply(self.action)
        provider.apply(self.action)
        effects = read_effects(self.db)
        self.assertEqual([action for _, action in effects], [self.action, self.action])
        self.assertNotEqual(effects[0][0], effects[1][0])

    def test_timeout_happens_after_commit(self):
        provider = FakeProvider(self.db)
        with self.assertRaises(ResponseLost):
            provider.apply(self.action, fault="timeout_after_commit")
        self.assertEqual([a for _, a in read_effects(self.db)], [self.action])

    def test_exit_happens_after_commit_in_a_fresh_process(self):
        script = ("from comparison_fixture import Action, FakeProvider; import sys; "
                  "FakeProvider(sys.argv[1]).apply("
                  "Action('run-1','op-1','fake_bank.pay','alice',50,'USD','test'), "
                  "fault='exit_after_commit')")
        result = subprocess.run([sys.executable, "-c", script, str(self.db)],
                                cwd=Path(__file__).parent, check=False)
        self.assertEqual(result.returncode, 77)
        self.assertEqual([a for _, a in read_effects(self.db)], [self.action])

    def test_missing_provider_record_is_not_an_empty_result(self):
        with self.assertRaises(FileNotFoundError):
            read_effects(self.db)
        self.assertFalse(self.db.exists())

    def test_invalid_inputs_never_commit(self):
        provider = FakeProvider(self.db)
        for amount in (0, -1, True, 1.5):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                Action("run", "op", "pay", "alice", amount, "USD", "test")
        with self.assertRaises(ValueError):
            provider.apply(self.action, fault="typo")
        self.assertEqual(read_effects(self.db), [])


if __name__ == "__main__":
    unittest.main()
