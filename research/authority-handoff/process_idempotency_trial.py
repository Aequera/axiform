"""Separate-process test of provider same-key replay after contention or lost reply."""
import multiprocessing as mp
import os
import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def connect(path):
    db = sqlite3.connect(path, timeout=3)
    try:
        db.execute("PRAGMA busy_timeout=3000")
        yield db
    except Exception:
        db.rollback(); raise
    else:
        db.commit()
    finally:
        db.close()


def init(path):
    with connect(path) as db:
        db.execute("CREATE TABLE keys (key TEXT PRIMARY KEY, payload TEXT NOT NULL, result TEXT NOT NULL)")
        db.execute("CREATE TABLE effects (payload TEXT NOT NULL)")


def perform(path, key, payload, crash=False):
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT payload,result FROM keys WHERE key=?", (key,)).fetchone()
        if row:
            if row[0] != payload:
                return "conflict"
            return "replayed"
        result = "ok-" + key
        db.execute("INSERT INTO effects VALUES (?)", (payload,))
        db.execute("INSERT INTO keys VALUES (?,?,?)", (key, payload, result))
    if crash:
        os._exit(29)
    return "created"


def worker(path, key, payload, start, output, crash=False):
    start.wait()
    result = perform(path, key, payload, crash)
    output.put(result)


class ProcessIdempotencyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / "provider.sqlite")
        init(self.path)
        self.ctx = mp.get_context("spawn")

    def tearDown(self):
        self.tmp.cleanup()

    def count(self):
        with connect(self.path) as db:
            return db.execute("SELECT COUNT(*) FROM effects").fetchone()[0]

    def test_two_processes_racing_same_key_create_one_effect(self):
        start = self.ctx.Event(); output = self.ctx.Queue()
        workers = [self.ctx.Process(target=worker, args=(self.path, "k", "amount=50", start, output)) for _ in range(2)]
        for p in workers: p.start()
        start.set()
        results = [output.get(timeout=5) for _ in workers]
        for p in workers: p.join(5)
        self.assertTrue(all(not p.is_alive() and p.exitcode == 0 for p in workers))
        self.assertCountEqual(results, ["created", "replayed"])
        self.assertEqual(self.count(), 1)

    def test_changed_payload_on_same_key_conflicts_across_processes(self):
        self.assertEqual(perform(self.path, "k", "amount=50"), "created")
        self.assertEqual(perform(self.path, "k", "amount=75"), "conflict")
        self.assertEqual(self.count(), 1)

    def test_crash_after_effect_commit_then_same_key_retry_replays(self):
        proc = self.ctx.Process(target=perform, args=(self.path, "k", "amount=50", True))
        proc.start(); proc.join(5)
        self.assertEqual(proc.exitcode, 29)
        self.assertEqual(self.count(), 1)
        self.assertEqual(perform(self.path, "k", "amount=50"), "replayed")
        self.assertEqual(self.count(), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
