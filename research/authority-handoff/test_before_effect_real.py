"""Observations of a crash immediately before the synthetic provider acts."""
from pathlib import Path
import sys
import tempfile
import unittest

from comparison_fixture import Action
from comparison_runner import observe_before_effect, run_case


class BeforeEffectTests(unittest.TestCase):
    def test_subjects_remain_in_doubt_despite_no_provider_effect(self):
        action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        for filename in ('subject_axiform_runner.py', 'subject_call4agents_runner.py'):
            for repetition in range(3):
                with self.subTest(subject=filename, repetition=repetition), tempfile.TemporaryDirectory() as d:
                    root = Path(d)
                    control, trial = root / 'control', root / 'trial'
                    control.mkdir()
                    trial.mkdir()
                    command = [sys.executable, str(Path(__file__).with_name(filename))]
                    self.assertEqual(run_case(command, 'C1', action, control)['verdict'], 'PASS')
                    result = observe_before_effect(command, action, trial)
                    self.assertTrue(result['valid'], result)
                    self.assertEqual(result['state'], 'in_doubt')
                    self.assertEqual(result['effects'], [])


if __name__ == '__main__':
    unittest.main()
