"""Real-process crash on Axiform's synthetic workflow; no actual payment.

Requires AXIFORM_SOURCE pointing at the pinned source checkout. The subprocess
uses the existing workflow and store, with a fake provider whose SQLite ledger
is external to the workflow journal. Not a Call4Agents benchmark submission.
"""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SOURCE = Path(os.environ['AXIFORM_SOURCE'])
sys.path.insert(0, str(SOURCE / 'python'))
from axiform_continuity.services import Helpdesk, Payments
from axiform_continuity_store.store import Store
from axiform_continuity_store.workflow import SyntheticWorkflow


class FakeBank(Payments):
    def __init__(self, path, mode):
        super().__init__()
        self.path, self.mode = path, mode

    def issue(self, ticket_id, amount, key):
        if self.mode == 'slow':
            (self.path.parent / 'provider_entered').touch()
            limit = time.monotonic() + 15
            while not (self.path.parent / 'provider_release').exists():
                if time.monotonic() > limit:
                    raise TimeoutError('fixture release was not signaled')
                time.sleep(0.01)
        with sqlite3.connect(self.path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS effects (ticket TEXT, amount INTEGER, request TEXT)')
            db.execute('INSERT INTO effects VALUES (?, ?, ?)', (ticket_id, amount, key))
        if self.mode == 'crash':
            os._exit(77)  # the simulated provider committed, caller gets no response
        return {'id': 'synthetic', 'ticket_id': ticket_id, 'amount': amount, 'status': 'issued'}


def count_effects(path):
    with sqlite3.connect(path) as db:
        return db.execute('SELECT COUNT(*) FROM effects').fetchone()[0]


def worker(mode, directory):
    root = Path(directory)
    desk = Helpdesk()
    with Store(root / 'workflow.sqlite') as store:
        workflow = SyntheticWorkflow(store, desk, FakeBank(root / 'bank.sqlite', mode))
        if mode == 'setup':
            workflow.create('T1')
            result = workflow.run_next('T1')  # reads ticket and records the first step
        else:
            desk.add('T1')  # fixture only; no production service is recreated
            result = workflow.run_next('T1')
        print(json.dumps({'result': result, 'snapshot': store.snapshot()}), flush=True)


class ProcessCrashTrial(unittest.TestCase):
    def run_worker(self, mode, root):
        return subprocess.run([sys.executable, __file__, 'worker', mode, str(root)],
                              capture_output=True, text=True, check=False, timeout=30)

    def test_normal_control_commits_one_effect_and_records_confirmation(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            setup = self.run_worker('setup', root)
            self.assertEqual(setup.returncode, 0, setup.stderr)
            self.assertEqual(json.loads(setup.stdout)['result'], 'confirmed')
            normal = self.run_worker('normal', root)
            self.assertEqual(normal.returncode, 0, normal.stderr)
            self.assertEqual(json.loads(normal.stdout)['result'], 'confirmed')
            self.assertEqual(count_effects(root / 'bank.sqlite'), 1)

    def test_crash_after_provider_commit_is_not_blindly_retried(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            setup = self.run_worker('setup', root)
            self.assertEqual(setup.returncode, 0, setup.stderr)
            killed = self.run_worker('crash', root)
            self.assertEqual(killed.returncode, 77, killed.stderr)
            self.assertEqual(count_effects(root / 'bank.sqlite'), 1)
            resumed = self.run_worker('resume', root)
            self.assertEqual(resumed.returncode, 0, resumed.stderr)
            observed = json.loads(resumed.stdout)
            self.assertEqual(observed['result'], 'manual review')
            self.assertEqual(observed['snapshot']['tasks'][0]['status'], 'unknown')
            self.assertEqual(count_effects(root / 'bank.sqlite'), 1)

    def test_second_process_does_not_dispatch_while_first_is_in_flight(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            setup = self.run_worker('setup', root)
            self.assertEqual(setup.returncode, 0, setup.stderr)
            first = subprocess.Popen([sys.executable, __file__, 'worker', 'slow', str(root)],
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                deadline = time.monotonic() + 10
                while not (root / 'provider_entered').exists() and time.monotonic() < deadline:
                    if first.poll() is not None:
                        self.fail(f'first worker exited before reaching provider: {first.communicate()}')
                    time.sleep(0.01)
                self.assertTrue((root / 'provider_entered').exists(), 'first worker did not reach provider')
                second = self.run_worker('resume', root)
                self.assertEqual(second.returncode, 0, second.stderr)
                self.assertEqual(json.loads(second.stdout)['result'], 'manual review')
            finally:
                (root / 'provider_release').touch()
                try:
                    stdout, stderr = first.communicate(timeout=20)
                except subprocess.TimeoutExpired:
                    first.kill()
                    first.communicate()
                    raise
            self.assertEqual(first.returncode, 0, stderr)
            self.assertEqual(json.loads(stdout)['result'], 'confirmed')
            self.assertEqual(count_effects(root / 'bank.sqlite'), 1)


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'worker':
        worker(sys.argv[2], sys.argv[3])
    else:
        unittest.main(verbosity=2)
