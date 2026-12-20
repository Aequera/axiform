"""Restart and cross-instance checks on pinned synthetic Axiform sources.

No remote service, credentials, real payments or AI models are used.
"""
import tempfile
import unittest
from pathlib import Path

from axiform_continuity.runtime import ContinuityDemo
from axiform_oversight import AuditIntegrityError


class RestartTrial(unittest.TestCase):
    def test_existing_audit_cannot_be_reopened_with_new_ephemeral_key(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'audit.jsonl'
            first = ContinuityDemo(path)
            first.add_task('T-first', 'refund')
            first.stop_work()
            with self.assertRaises(AuditIntegrityError):
                ContinuityDemo(path)

    def test_separate_instance_does_not_inherit_first_stop(self):
        with tempfile.TemporaryDirectory() as d:
            first = ContinuityDemo(Path(d) / 'first.jsonl')
            first.add_task('T-first', 'refund')
            first.stop_work()
            second = ContinuityDemo(Path(d) / 'second.jsonl')
            second.payments = first.payments  # shared in-memory synthetic provider
            second.add_task('T-second', 'refund')
            self.assertEqual(first.refund('T-first', 250), ('blocked', None))
            self.assertEqual(second.refund('T-second', 250)[0], 'allowed')
            self.assertEqual(len(first.payments.refunds), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
