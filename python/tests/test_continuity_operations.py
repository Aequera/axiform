import tempfile
import unittest
from pathlib import Path
from axiform_continuity_store.store import Store
from axiform_continuity_store.operations import bind_operation


class OperationsTests(unittest.TestCase):
    def test_binding_survives_reopen_and_reuse_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'db'
            with Store(path) as s:
                s.create_task('T1','refund',['send'])
                digest = bind_operation(s,'T1','send','key1','stripe','testaccount',{'amount': 123})
                with self.assertRaises(ValueError):
                    bind_operation(s,'T1','send','key1','stripe','testaccount',{'amount': 124})
            with Store(path) as s:
                self.assertEqual(s.db.execute('SELECT fingerprint FROM operation_bindings').fetchone()[0], digest)
                self.assertEqual(len([x for x in s.snapshot()['events'] if x['kind'] == 'operation_reserved']), 1)

    def test_duplicate_key_does_not_bind_another_step(self):
        with tempfile.TemporaryDirectory() as d, Store(Path(d) / 'db') as s:
            s.create_task('T1','refund',['send'])
            s.create_task('T2','refund',['send'])
            bind_operation(s,'T1','send','key1','stripe','testaccount',{'amount': 123})
            with self.assertRaises(ValueError):
                bind_operation(s,'T2','send','key1','stripe','testaccount',{'amount': 123})
            self.assertEqual(s.db.execute('SELECT count(*) FROM operation_bindings').fetchone()[0], 1)

    def test_upgrade_existing_v1_database(self):
        import sqlite3
        from axiform_continuity_store.store import MIGRATIONS, _checksum
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'db'
            path.touch(mode=0o600)
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, checksum TEXT NOT NULL)')
            for stmt in MIGRATIONS[0][1]:
                db.execute(stmt)
            db.execute('INSERT INTO schema_migrations VALUES (?,?)', (1, _checksum(MIGRATIONS[0][1])))
            db.commit(); db.close()
            with Store(path) as s:
                self.assertEqual(s.db.execute('SELECT count(*) FROM schema_migrations').fetchone()[0], 2)
                s.create_task('T','wf',['step'])
                bind_operation(s,'T','step','key','provider','account',{'x': 1})

    def test_event_failure_rolls_back_reservation(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d, Store(Path(d) / 'db') as s:
            s.create_task('T','wf',['step'])
            with patch.object(s, '_event', side_effect=RuntimeError('failed')):
                with self.assertRaises(RuntimeError):
                    bind_operation(s,'T','step','key','provider','account',{'x':1})
            self.assertEqual(s.db.execute('SELECT count(*) FROM operation_bindings').fetchone()[0], 0)

    def test_reserved_step_rejects_a_different_dispatch_key(self):
        with tempfile.TemporaryDirectory() as d, Store(Path(d) / 'db') as s:
            s.create_task('T', 'wf', ['step'])
            bind_operation(s, 'T', 'step', 'key1', 'stripe', 'testaccount', {'amount': 123})
            with self.assertRaisesRegex(ValueError, 'reserved'):
                s.begin_step('T', 'step', 'wrong')
            s.create_task('T2', 'wf', ['step'])
            with self.assertRaisesRegex(ValueError, 'different reserved step'):
                s.begin_step('T2', 'step', 'key1')
            self.assertEqual(s.snapshot()['tasks'][0]['status'], 'not started')
            self.assertEqual(s.begin_step('T', 'step', 'key1'), 'intent')
