"""Tests one-use admission with local toy effects and controlled exits."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from single_use_gate_trial import SingleUseToyGate


class SingleUseGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.worker = str(Path(__file__).with_name('single_use_gate_trial.py'))

    def run_worker(self, command, ticket=None):
        args = [sys.executable, self.worker, command, str(self.root)]
        if ticket is not None:
            args.append(str(ticket))
        result = subprocess.run(args, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def issue(self):
        self.run_worker('authorize')
        ticket = self.run_worker('issue')['ticket']
        self.assertIsNotNone(ticket)
        return ticket

    def snapshot(self):
        return SingleUseToyGate(self.root / 'gate.sqlite').snapshot()

    def test_positive_control_then_replay_blocked_across_processes(self):
        ticket = self.issue()
        self.assertTrue(self.run_worker('local', ticket)['admitted'])
        self.assertFalse(self.run_worker('local', ticket)['admitted'])
        self.assertEqual(self.snapshot()['effects'], [('send',)])

    def test_concurrent_use_of_one_ticket_admits_only_one(self):
        ticket = self.issue()
        workers = [subprocess.Popen([sys.executable, self.worker, 'local', str(self.root), str(ticket)],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        admitted = []
        for worker in workers:
            stdout, stderr = worker.communicate(timeout=15)
            self.assertEqual(worker.returncode, 0, stderr)
            admitted.append(json.loads(stdout)['admitted'])
        self.assertEqual(sum(admitted), 1)
        self.assertEqual(self.snapshot()['effects'], [('send',)])

    def test_stop_and_reauthorization_invalidate_prior_ticket(self):
        ticket = self.issue()
        self.run_worker('revoke')
        self.run_worker('authorize')
        self.assertFalse(self.run_worker('local', ticket)['admitted'])
        new = self.run_worker('issue')['ticket']
        self.run_worker('stop')
        self.assertFalse(self.run_worker('local', new)['admitted'])
        self.assertEqual(self.snapshot()['effects'], [])

    def test_crash_after_external_admission_blocks_reuse_but_cannot_complete_work(self):
        ticket = self.issue()
        result = subprocess.run([sys.executable, self.worker, 'external_crash', str(self.root), str(ticket)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 77)
        self.assertFalse(self.run_worker('local', ticket)['admitted'])
        self.assertEqual(self.snapshot()['effects'], [])
        self.assertTrue(any(event[1] == 'admit_once_external' for event in self.snapshot()['events']))


if __name__ == '__main__':
    unittest.main()
