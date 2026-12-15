"""Tests for read-only operator review and the local synthetic scenario."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from axiform_continuity_store.review import render
from axiform_continuity_store.store import Store


class ReviewTests(unittest.TestCase):
    def test_review_does_not_create_a_missing_database(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'missing.sqlite'
            result = subprocess.run([sys.executable, '-m', 'axiform_continuity_store', '--db', str(path), 'review'],
                                    capture_output=True, text=True, env=os.environ.copy(), check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(path.exists())

    def test_terminal_controls_in_stored_data_are_rendered_safely(self):
        text = render({'tasks': [{'id': 'task\x1b[2J', 'workflow': 'refund', 'status': 'unknown',
                                  'steps': [{'name': 'x\n', 'status': 'intent', 'operation_key': None}]}],
                       'incidents': [], 'handoffs': [], 'events': []})
        self.assertNotIn('\x1b', text)
        self.assertIn('unknown (intent recorded)', text)
        self.assertIn('Read-only view', text)

    def test_synthetic_workflow_persists_and_review_does_not_change_it(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'state.sqlite'
            prefix = [sys.executable, '-m', 'axiform_continuity_store', '--db', str(path)]
            run = subprocess.run(prefix + ['simulate-refund', 'T1', 'I1'], capture_output=True, text=True, env=os.environ.copy(), check=True)
            self.assertIn('UNKNOWN', run.stdout)
            self.assertIn('queued', run.stdout)
            with Store(path) as store:
                before = store.snapshot()
            review = subprocess.run(prefix + ['review'], capture_output=True, text=True, env=os.environ.copy(), check=True)
            self.assertIn('T1', review.stdout)
            self.assertIn('UNKNOWN', review.stdout)
            self.assertIn('I1', review.stdout)
            with Store(path) as store:
                after = store.snapshot()
            self.assertEqual(before, after)
            self.assertEqual(after['tasks'][0]['steps'][1]['status'], 'unknown')
            self.assertEqual(after['tasks'][0]['steps'][2]['status'], 'pending')


if __name__ == '__main__':
    unittest.main()
