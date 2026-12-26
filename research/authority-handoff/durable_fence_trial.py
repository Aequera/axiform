"""Synthetic durable coordinator trial around provider fence acknowledgement."""
import sqlite3
from contextlib import contextmanager
import tempfile
import unittest
from pathlib import Path
from threading import Lock


@contextmanager
def db_connect(path):
    db = sqlite3.connect(path, timeout=2)
    try:
        db.execute("PRAGMA busy_timeout=2000")
        yield db
    except Exception:
        db.rollback()
        raise
    else:
        db.commit()
    finally:
        db.close()


class Provider:
    def __init__(self):
        self.lock = Lock()
        self.fences = {}
        self.effects = []
        self.available = True

    def fence(self, action, epoch):
        if not self.available:
            raise TimeoutError("provider fence acknowledgement unknown")
        with self.lock:
            self.fences[action] = max(epoch, self.fences.get(action, 0))

    def perform(self, action, epoch):
        with self.lock:
            if epoch < self.fences.get(action, 0):
                return False
            self.effects.append((action, epoch))
            return True


class DurableCoordinator:
    def __init__(self, path, provider):
        self.path = path
        self.provider = provider
        with self.connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS control (action TEXT PRIMARY KEY, epoch INTEGER NOT NULL, stopped INTEGER NOT NULL, fence_state TEXT NOT NULL)")

    def connect(self):
        return db_connect(self.path)

    def authorize(self, action):
        with self.connect() as db:
            row = db.execute("SELECT epoch, stopped, fence_state FROM control WHERE action=?", (action,)).fetchone()
            if row is None:
                db.execute("INSERT INTO control VALUES (?, 1, 0, 'none')", (action,))
                return 1
            epoch, stopped, fence_state = row
            if stopped or fence_state == "pending":
                raise PermissionError("stopped or fence status unknown")
            return epoch

    def begin_revoke(self, action):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT epoch FROM control WHERE action=?", (action,)).fetchone()
            epoch = (row[0] if row else 1) + 1
            db.execute("INSERT INTO control VALUES (?, ?, 1, 'pending') ON CONFLICT(action) DO UPDATE SET epoch=excluded.epoch, stopped=1, fence_state='pending'", (action, epoch))
        return epoch

    def acknowledge_fence(self, action, epoch):
        self.provider.fence(action, epoch)
        with self.connect() as db:
            db.execute("UPDATE control SET fence_state='acknowledged' WHERE action=? AND epoch=? AND stopped=1", (action, epoch))

    def resume_fence(self, action):
        with self.connect() as db:
            row = db.execute("SELECT epoch, stopped, fence_state FROM control WHERE action=?", (action,)).fetchone()
        if row is None or not row[1] or row[2] != "pending":
            return row
        self.acknowledge_fence(action, row[0])
        return (row[0], row[1], "acknowledged")

    def state(self, action):
        with self.connect() as db:
            return db.execute("SELECT epoch, stopped, fence_state FROM control WHERE action=?", (action,)).fetchone()


class DurableFenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.temp.name) / "control.sqlite")
        self.provider = Provider()
        self.coordinator = DurableCoordinator(self.db, self.provider)

    def tearDown(self):
        self.temp.cleanup()

    def test_revoke_pending_survives_coordinator_restart_and_denies_new_ticket(self):
        epoch = self.coordinator.authorize("transfer:1")
        self.provider.available = False
        next_epoch = self.coordinator.begin_revoke("transfer:1")
        restarted = DurableCoordinator(self.db, self.provider)
        self.assertEqual(restarted.state("transfer:1"), (next_epoch, 1, "pending"))
        with self.assertRaises(PermissionError):
            restarted.authorize("transfer:1")
        # A stale in-flight request can still reach an unfenced provider: outcome is unknown.
        self.assertTrue(self.provider.perform("transfer:1", epoch))

    def test_restart_completes_pending_provider_fence(self):
        old_epoch = self.coordinator.authorize("transfer:1")
        self.provider.available = False
        epoch = self.coordinator.begin_revoke("transfer:1")
        restarted = DurableCoordinator(self.db, self.provider)
        self.provider.available = True
        self.assertEqual(restarted.resume_fence("transfer:1"), (epoch, 1, "acknowledged"))
        self.assertFalse(self.provider.perform("transfer:1", old_epoch))

    def test_acknowledged_fence_is_durable_and_blocks_old_ticket(self):
        old_epoch = self.coordinator.authorize("transfer:1")
        epoch = self.coordinator.begin_revoke("transfer:1")
        self.coordinator.acknowledge_fence("transfer:1", epoch)
        restarted = DurableCoordinator(self.db, self.provider)
        self.assertEqual(restarted.state("transfer:1"), (epoch, 1, "acknowledged"))
        self.assertFalse(self.provider.perform("transfer:1", old_epoch))

    def test_provider_effect_ordered_before_fence_remains_recorded(self):
        epoch = self.coordinator.authorize("transfer:1")
        self.assertTrue(self.provider.perform("transfer:1", epoch))
        next_epoch = self.coordinator.begin_revoke("transfer:1")
        self.coordinator.acknowledge_fence("transfer:1", next_epoch)
        self.assertEqual(self.provider.effects, [("transfer:1", epoch)])

    def test_unavailable_provider_keeps_fence_pending(self):
        self.coordinator.authorize("transfer:1")
        self.provider.available = False
        epoch = self.coordinator.begin_revoke("transfer:1")
        with self.assertRaises(TimeoutError):
            self.coordinator.acknowledge_fence("transfer:1", epoch)
        self.assertEqual(self.coordinator.state("transfer:1"), (epoch, 1, "pending"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
