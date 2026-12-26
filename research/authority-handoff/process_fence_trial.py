"""Two-process synthetic trial for durable provider fencing and lost replies."""
import multiprocessing as mp
import os
import sqlite3
from contextlib import contextmanager
import tempfile
import unittest
from pathlib import Path


@contextmanager
def db_connect(path):
    db = sqlite3.connect(path, timeout=3)
    try:
        db.execute("PRAGMA busy_timeout=3000")
        yield db
    except Exception:
        db.rollback()
        raise
    else:
        db.commit()
    finally:
        db.close()


def init_databases(control_path, provider_path):
    with db_connect(control_path) as db:
        db.execute("CREATE TABLE control (action TEXT PRIMARY KEY, epoch INTEGER NOT NULL, stopped INTEGER NOT NULL, fence_state TEXT NOT NULL)")
        db.execute("INSERT INTO control VALUES ('transfer:1', 1, 0, 'none')")
    with db_connect(provider_path) as db:
        db.execute("CREATE TABLE fences (action TEXT PRIMARY KEY, epoch INTEGER NOT NULL)")
        db.execute("CREATE TABLE effects (action TEXT NOT NULL, epoch INTEGER NOT NULL)")


def provider_fence(path, action, epoch):
    with db_connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT epoch FROM fences WHERE action=?", (action,)).fetchone()
        if row is None:
            db.execute("INSERT INTO fences VALUES (?, ?)", (action, epoch))
        else:
            db.execute("UPDATE fences SET epoch=? WHERE action=?", (max(row[0], epoch), action))


def provider_effect(path, action, epoch):
    with db_connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT epoch FROM fences WHERE action=?", (action,)).fetchone()
        if row is not None and epoch < row[0]:
            return False
        db.execute("INSERT INTO effects VALUES (?, ?)", (action, epoch))
        return True


def provider_worker(provider_path, action, epoch, conn, crash_after_commit=False):
    conn.send("ready")
    command = conn.recv()
    if command != "perform":
        conn.send(("error", "unknown command"))
        return
    result = provider_effect(provider_path, action, epoch)
    if crash_after_commit:
        os._exit(23)
    conn.send(("result", result))
    conn.recv()


class TwoProcessFenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.control = str(Path(self.temp.name) / "control.sqlite")
        self.provider = str(Path(self.temp.name) / "provider.sqlite")
        init_databases(self.control, self.provider)
        self.ctx = mp.get_context("spawn")

    def tearDown(self):
        self.temp.cleanup()

    def begin_revoke(self):
        with db_connect(self.control) as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE control SET epoch=2, stopped=1, fence_state='pending' WHERE action='transfer:1'")

    def ack_fence(self):
        provider_fence(self.provider, "transfer:1", 2)
        with db_connect(self.control) as db:
            db.execute("UPDATE control SET fence_state='acknowledged' WHERE action='transfer:1' AND epoch=2")

    def start_worker(self, crash_after_commit=False):
        parent, child = self.ctx.Pipe()
        proc = self.ctx.Process(target=provider_worker, args=(self.provider, "transfer:1", 1, child, crash_after_commit))
        proc.start(); child.close()
        self.assertEqual(parent.recv(), "ready")
        return proc, parent

    def finish_worker(self, proc, conn):
        if proc.is_alive():
            conn.send("exit")
        proc.join(3)
        if proc.is_alive():
            proc.terminate(); proc.join(3)
        conn.close()
        self.assertFalse(proc.is_alive())

    def read_effects(self):
        with db_connect(self.provider) as db:
            return db.execute("SELECT action, epoch FROM effects ORDER BY rowid").fetchall()

    def test_acknowledged_fence_blocks_other_process_stale_request(self):
        proc, conn = self.start_worker()
        self.begin_revoke()
        self.ack_fence()
        conn.send("perform")
        self.assertEqual(conn.recv(), ("result", False))
        self.finish_worker(proc, conn)
        self.assertEqual(self.read_effects(), [])

    def test_unacknowledged_durable_revoke_leaves_external_result_uncertain(self):
        proc, conn = self.start_worker()
        self.begin_revoke()
        # Provider fence has not been committed. A separate process can still act.
        conn.send("perform")
        self.assertEqual(conn.recv(), ("result", True))
        self.finish_worker(proc, conn)
        with db_connect(self.control) as db:
            self.assertEqual(db.execute("SELECT fence_state FROM control WHERE action='transfer:1'").fetchone()[0], "pending")
        self.assertEqual(self.read_effects(), [("transfer:1", 1)])

    def test_provider_effect_committed_before_lost_reply_is_observable(self):
        proc, conn = self.start_worker(crash_after_commit=True)
        conn.send("perform")
        proc.join(3)
        if proc.is_alive():
            proc.terminate(); proc.join(3)
        conn.close()
        self.assertEqual(proc.exitcode, 23)
        self.assertEqual(self.read_effects(), [("transfer:1", 1)])
        # A later acknowledged fence blocks a stale retry, but cannot undo the prior effect.
        self.begin_revoke(); self.ack_fence()
        self.assertFalse(provider_effect(self.provider, "transfer:1", 1))
        self.assertEqual(self.read_effects(), [("transfer:1", 1)])

    def test_control_revoke_state_survives_reconstruction(self):
        self.begin_revoke()
        with db_connect(self.control) as db:
            row = db.execute("SELECT epoch, stopped, fence_state FROM control WHERE action='transfer:1'").fetchone()
        self.assertEqual(row, (2, 1, "pending"))
        self.ack_fence()
        with db_connect(self.control) as db:
            self.assertEqual(db.execute("SELECT epoch, stopped, fence_state FROM control WHERE action='transfer:1'").fetchone(), (2, 1, "acknowledged"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
