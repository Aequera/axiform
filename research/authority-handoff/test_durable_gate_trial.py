"""Cross-process toy-gate observations; no production or network services."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

from durable_gate_trial import DurableToyGate


class DurableGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.worker = str(Path(__file__).with_name('durable_gate_trial.py'))

    def run_worker(self, command, ticket=None):
        args = [sys.executable, self.worker, command, str(self.root)]
        if ticket is not None:
            args.append(json.dumps(ticket))
        result = subprocess.run(args, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def setup_ticket(self):
        self.run_worker('authorize')
        ticket = self.run_worker('ticket')
        self.assertIsNotNone(ticket)
        return ticket

    def snapshot(self):
        return DurableToyGate(self.root / 'gate.sqlite').snapshot()

    def test_control_and_stop_survive_new_processes(self):
        ticket = self.setup_ticket()
        self.assertTrue(self.run_worker('local', ticket)['admitted'])
        self.run_worker('stop')
        self.assertIsNone(self.run_worker('ticket'))
        self.assertFalse(self.run_worker('local', ticket)['admitted'])
        self.assertEqual(self.snapshot()['effects'], [('send',)])

    def test_toy_ticket_is_reusable_and_does_not_prevent_duplicate_effects(self):
        ticket = self.setup_ticket()
        self.assertTrue(self.run_worker('local', ticket)['admitted'])
        self.assertTrue(self.run_worker('local', ticket)['admitted'])
        self.assertEqual(self.snapshot()['effects'], [('send',), ('send',)])

    def test_revocation_and_reauthorization_invalidate_old_ticket(self):
        ticket = self.setup_ticket()
        self.run_worker('revoke')
        self.run_worker('authorize')
        self.assertFalse(self.run_worker('local', ticket)['admitted'])
        self.assertTrue(self.run_worker('local', self.run_worker('ticket'))['admitted'])
        self.assertEqual(self.snapshot()['effects'], [('send',)])

    def test_workers_started_after_acknowledged_stop_do_not_admit(self):
        ticket = self.setup_ticket()
        self.run_worker('stop')
        processes = [subprocess.Popen([sys.executable, self.worker, 'local', str(self.root), json.dumps(ticket)],
                                      text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(4)]
        for process in processes:
            stdout, stderr = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 0, stderr)
            self.assertFalse(json.loads(stdout)['admitted'])
        self.assertEqual(self.snapshot()['effects'], [])

    def test_transactional_write_rolls_back_after_abrupt_process_exit(self):
        self.setup_ticket()
        result = subprocess.run([sys.executable, self.worker, 'crash_transaction', str(self.root)],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 77)
        self.assertEqual(self.snapshot()['effects'], [])

    def test_external_action_admitted_before_stop_can_finish_after_stop(self):
        ticket = self.setup_ticket()
        process = subprocess.Popen([sys.executable, self.worker, 'external', str(self.root), json.dumps(ticket)],
                                   text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic() + 10
            while not (self.root / 'accepted').exists() and time.monotonic() < deadline:
                if process.poll() is not None:
                    self.fail('external worker exited before admission')
                time.sleep(0.01)
            self.assertTrue((self.root / 'accepted').exists())
            self.run_worker('stop')
            self.assertFalse((self.root / 'provider.sqlite').exists())
        finally:
            (self.root / 'release').touch()
            stdout, stderr = process.communicate(timeout=15)
        self.assertEqual(process.returncode, 0, stderr)
        self.assertTrue(json.loads(stdout)['admitted'])
        with closing(sqlite3.connect(self.root / 'provider.sqlite')) as db:
            self.assertEqual(db.execute('SELECT action FROM effects').fetchall(), [('send',)])
        self.assertFalse(self.run_worker('local', ticket)['admitted'])

    def test_racing_local_admissions_are_never_ordered_after_stop(self):
        ticket = self.setup_ticket()
        args = [sys.executable, self.worker]
        processes = [subprocess.Popen([*args, 'local', str(self.root), json.dumps(ticket)],
                                      text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(4)]
        processes.append(subprocess.Popen([*args, 'stop', str(self.root)], text=True,
                                          stdout=subprocess.PIPE, stderr=subprocess.PIPE))
        for process in processes:
            _, stderr = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 0, stderr)
        events = self.snapshot()['events']
        stop_seq = next(seq for seq, kind, _ in events if kind == 'stop')
        self.assertTrue(all(seq < stop_seq for seq, kind, _ in events if kind == 'admit_local'))
        self.assertFalse(self.run_worker('local', ticket)['admitted'])


if __name__ == '__main__':
    unittest.main()
