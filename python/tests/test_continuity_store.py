"""Durability, migrations, and conservative restart behavior."""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from axiform_continuity_store.store import Store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'state.sqlite'

    def test_reopen_preserves_incident_queue_and_unknown_intent(self):
        with Store(self.path) as s:
            s.create_task('T1', 'refund', ['read', 'refund', 'close'])
            s.begin_step('T1', 'read', 'read-1')
            s.record_outcome('T1', 'read', 'confirmed')
            s.declare_incident('I1', 'helpdesk')
            s.handoff('T1', 'I1')
            s.begin_step('T1', 'refund', 'refund-1')
        with Store(self.path) as s:
            snapshot = s.snapshot()
            self.assertEqual(snapshot['tasks'][0]['status'], 'unknown')
            self.assertEqual(snapshot['incidents'][0]['state'], 'active')
            self.assertEqual(snapshot['handoffs'][0]['state'], 'queued')
            with self.assertRaisesRegex(ValueError, 'do not dispatch'):
                s.begin_step('T1', 'refund', 'refund-1')
            with self.assertRaises(ValueError):
                s.begin_step('T1', 'refund', 'new-key')
            with self.assertRaises(ValueError):
                s.begin_step('T1', 'close', 'close-1')

    def test_real_process_termination_keeps_intent_and_never_dispatches(self):
        script = '''from axiform_continuity_store.store import Store\nimport os, sys\ns = Store(sys.argv[1])\ns.create_task('T1','refund',['refund'])\ns.begin_step('T1','refund','k1')\nos._exit(19)\n'''
        child = subprocess.run([sys.executable, '-c', script, str(self.path)], env=os.environ.copy(), check=False)
        self.assertEqual(child.returncode, 19)
        child = subprocess.run([sys.executable, '-m', 'axiform_continuity_store', '--db', str(self.path), 'status'], env=os.environ.copy(), capture_output=True, text=True, check=True)
        state = json.loads(child.stdout)
        self.assertEqual(state['tasks'][0]['status'], 'unknown')
        self.assertEqual(state['tasks'][0]['steps'][0]['operation_key'], 'k1')

    def test_external_side_effect_before_process_death_stays_unknown(self):
        receipt = Path(self.directory.name) / 'synthetic-remote-receipt'
        script = '''from axiform_continuity_store.store import Store\nimport os, sys\ns = Store(sys.argv[1])\ns.create_task('T1','refund',['refund'])\ns.begin_step('T1','refund','k1')\nwith open(sys.argv[2], 'w') as f:\n f.write('synthetic receipt')\n f.flush()\n os.fsync(f.fileno())\nos._exit(19)\n'''
        child = subprocess.run([sys.executable, '-c', script, str(self.path), str(receipt)], env=os.environ.copy(), check=False)
        self.assertEqual(child.returncode, 19)
        with Store(self.path) as store:
            self.assertEqual(store.snapshot()['tasks'][0]['status'], 'unknown')
            with self.assertRaisesRegex(ValueError, 'do not dispatch'):
                store.begin_step('T1', 'refund', 'k1')
        self.assertEqual(receipt.read_text(), 'synthetic receipt')

    def test_interrupted_database_transaction_rolls_back_state_and_event(self):
        with Store(self.path) as store:
            store.create_task('T1', 'support', ['write'])
        script = '''from axiform_continuity_store.store import Store\nimport os, sys\ns = Store(sys.argv[1])\ns.db.execute('BEGIN IMMEDIATE')\ns.db.execute("UPDATE steps SET status='intent', operation_key='k1' WHERE task_id='T1'")\ns.db.execute("INSERT INTO events(kind,task_id,step_name) VALUES('step_intent','T1','write')")\nos._exit(19)\n'''
        child = subprocess.run([sys.executable, '-c', script, str(self.path)], env=os.environ.copy(), check=False)
        self.assertEqual(child.returncode, 19)
        with Store(self.path) as store:
            snapshot = store.snapshot()
            self.assertEqual(snapshot['tasks'][0]['status'], 'not started')
            self.assertEqual([e['kind'] for e in snapshot['events']], ['task_created'])

    def test_duplicate_keys_and_failed_transactions_do_not_lose_state(self):
        with Store(self.path) as s:
            s.create_task('A', 'support', ['write'])
            s.create_task('B', 'support', ['write'])
            s.begin_step('A', 'write', 'same')
            with self.assertRaises(sqlite3.IntegrityError):
                s.begin_step('B', 'write', 'same')
            tasks = s.snapshot()['tasks']
            self.assertEqual(tasks[0]['status'], 'unknown')
            self.assertEqual(tasks[1]['status'], 'not started')
            self.assertEqual(len([e for e in s.snapshot()['events'] if e['kind'] == 'step_intent']), 1)

    def test_confirmation_requires_existing_intent_and_survives_restart(self):
        with Store(self.path) as s:
            s.create_task('A', 'support', ['send'])
            with self.assertRaises(ValueError):
                s.record_outcome('A', 'send', 'confirmed')
            s.begin_step('A', 'send', 'key1')
            s.record_outcome('A', 'send', 'unknown')
        with Store(self.path) as s:
            self.assertEqual(s.snapshot()['tasks'][0]['status'], 'unknown')
            s.record_outcome('A', 'send', 'confirmed')
        with Store(self.path) as s:
            self.assertEqual(s.snapshot()['tasks'][0]['status'], 'done')
            s.record_outcome('A', 'send', 'confirmed')
            self.assertEqual(len([e for e in s.snapshot()['events'] if e['kind'] == 'step_confirmed']), 1)

    def test_migration_reopen_and_tampered_checksum_fail_closed(self):
        with Store(self.path) as s:
            self.assertEqual(s.db.execute('SELECT count(*) FROM schema_migrations').fetchone()[0], 1)
        with Store(self.path) as s:
            s.db.execute("UPDATE schema_migrations SET checksum='changed' WHERE version=1")
        with self.assertRaisesRegex(RuntimeError, 'checksum'):
            Store(self.path)

    def test_future_schema_and_insecure_permissions_are_rejected(self):
        with Store(self.path) as s:
            s.db.execute("INSERT INTO schema_migrations VALUES(99,'future')")
        with self.assertRaisesRegex(RuntimeError, 'newer'):
            Store(self.path)
        os.chmod(self.path, 0o644)
        with self.assertRaisesRegex(ValueError, 'permissions'):
            Store(self.path)

    def test_handoff_requires_existing_active_incident(self):
        with Store(self.path) as s:
            s.create_task('A', 'support', ['read'])
            s.declare_incident('I', 'helpdesk')
            s.end_incident('I')
            with self.assertRaisesRegex(ValueError, 'active'):
                s.handoff('A', 'I')
            self.assertEqual(s.snapshot()['handoffs'], [])

    def test_handoff_cannot_be_resolved_with_unknown_work(self):
        with Store(self.path) as s:
            s.create_task('A', 'support', ['write'])
            s.declare_incident('I', 'helpdesk')
            s.handoff('A', 'I')
            s.begin_step('A', 'write', 'key')
            with self.assertRaisesRegex(ValueError, 'confirmed'):
                s.resolve_handoff('A')
            s.record_outcome('A', 'write', 'confirmed')
            s.resolve_handoff('A')
        with Store(self.path) as s:
            self.assertEqual(s.snapshot()['handoffs'][0]['state'], 'resolved')

    def test_reject_symlink_and_sensitive_payload_shape(self):
        with Store(self.path) as s:
            with self.assertRaises(ValueError):
                s.create_task('A', 'support', ['payload with spaces'])
        link = self.path.parent / 'link.sqlite'
        link.symlink_to(self.path)
        with self.assertRaises(OSError):
            Store(link)


if __name__ == '__main__':
    unittest.main()
