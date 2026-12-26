"""Synthetic test of same-key retries after a committed effect and lost reply."""
import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def connect(path):
    db = sqlite3.connect(path)
    try:
        yield db
    except Exception:
        db.rollback(); raise
    else:
        db.commit()
    finally:
        db.close()


class SyntheticProvider:
    def __init__(self, path, retention=10):
        self.path = path
        self.retention = retention
        with connect(path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS keys (key TEXT PRIMARY KEY, action TEXT, payload TEXT, result TEXT, expires INTEGER)")
            db.execute("CREATE TABLE IF NOT EXISTS effects (action TEXT, payload TEXT, sequence INTEGER PRIMARY KEY AUTOINCREMENT)")

    def perform(self, key, action, payload, now):
        with connect(self.path) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT action,payload,result,expires FROM keys WHERE key=?", (key,)).fetchone()
            if row is not None and now < row[3]:
                if row[0] != action or row[1] != payload:
                    return ("conflict", row[2])
                return ("replayed", row[2])
            result = f"effect-{now}-{key}"
            db.execute("INSERT INTO effects(action,payload) VALUES (?,?)", (action,payload))
            db.execute("INSERT INTO keys VALUES (?,?,?,?,?) ON CONFLICT(key) DO UPDATE SET action=excluded.action,payload=excluded.payload,result=excluded.result,expires=excluded.expires", (key, action, payload, result, now + self.retention))
            return ("created", result)

    def effects(self):
        with connect(self.path) as db:
            return db.execute("SELECT action,payload FROM effects ORDER BY sequence").fetchall()


class IdempotencyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.provider = SyntheticProvider(str(Path(self.tmp.name) / "provider.sqlite"), retention=10)

    def tearDown(self):
        self.tmp.cleanup()

    def test_same_key_replay_returns_prior_result_without_second_effect(self):
        first = self.provider.perform("k-1", "refund:1", "amount=50", now=100)
        retry = self.provider.perform("k-1", "refund:1", "amount=50", now=101)
        self.assertEqual(first[0], "created")
        self.assertEqual(retry, ("replayed", first[1]))
        self.assertEqual(len(self.provider.effects()), 1)

    def test_same_key_with_changed_payload_is_rejected(self):
        first = self.provider.perform("k-1", "refund:1", "amount=50", now=100)
        retry = self.provider.perform("k-1", "refund:1", "amount=75", now=101)
        self.assertEqual(retry, ("conflict", first[1]))
        self.assertEqual(len(self.provider.effects()), 1)

    def test_new_key_after_lost_reply_can_duplicate_effect(self):
        self.provider.perform("k-1", "refund:1", "amount=50", now=100)  # reply lost
        self.provider.perform("k-2", "refund:1", "amount=50", now=101)
        self.assertEqual(len(self.provider.effects()), 2)

    def test_retry_after_key_retention_expires_can_duplicate_effect(self):
        self.provider.perform("k-1", "refund:1", "amount=50", now=100)  # reply lost
        replay = self.provider.perform("k-1", "refund:1", "amount=50", now=110)
        self.assertEqual(replay[0], "created")
        self.assertEqual(len(self.provider.effects()), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
