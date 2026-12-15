import tempfile
import unittest
from pathlib import Path
from axiform_continuity_store.gui import load_review
from axiform_continuity_store.store import Store


class GraphicalReviewTests(unittest.TestCase):
    def test_reads_existing_state_without_changing_it(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'state.sqlite'
            with Store(path) as s:
                s.create_task('T1', 'refund', ['refund'])
                s.begin_step('T1', 'refund', 'key1')
                before = s.snapshot()
            view = load_review(path)
            self.assertIn('T1', view)
            self.assertIn('UNKNOWN', view)
            with Store(path) as s:
                self.assertEqual(before, s.snapshot())

    def test_missing_or_symlink_database_is_not_created_or_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'missing'
            with self.assertRaises(OSError):
                load_review(path)
            self.assertFalse(path.exists())
            real = Path(directory) / 'real'
            with Store(real):
                pass
            path.symlink_to(real)
            with self.assertRaises(ValueError):
                load_review(path)
