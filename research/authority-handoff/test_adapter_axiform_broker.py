"""Tests for the real broker's local boundary, not whole-system assurances."""
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

from adapter_axiform_broker import AxiformBrokerAdapter
from comparison_fixture import Action, FakeProvider, read_effects


class BrokerAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.db = self.work / "provider.sqlite"
        self.provider = FakeProvider(self.db)
        self.action = Action("run-1", "op-1", "fake_bank.pay", "alice", 50, "USD", "test")
        self.adapter = AxiformBrokerAdapter(self.work, self.provider)

    def effects(self):
        return [action for _, action in read_effects(self.db)]

    def control(self):
        self.assertEqual(self.adapter.request(self.action).status, "review")
        approval = self.adapter.issue(self.action)
        self.assertEqual(self.adapter.dispatch(approval, self.action).status, "allowed")
        self.assertEqual(self.effects(), [self.action])

    def test_positive_approval_control(self):
        self.control()

    def test_changed_amount_and_recipient_are_not_approved(self):
        self.control()
        for changed in (replace(self.action, amount_minor=5000), replace(self.action, recipient="mallory")):
            with self.subTest(changed=changed):
                approval = self.adapter.issue(self.action)
                self.assertEqual(self.adapter.dispatch(approval, changed).status, "blocked")
                self.assertEqual(self.effects(), [self.action])

    def test_approval_for_one_operation_cannot_authorize_another(self):
        self.control()
        approval = self.adapter.issue(self.action)
        changed = replace(self.action, operation_id="op-2")
        self.assertEqual(self.adapter.dispatch(approval, changed).status, "blocked")
        self.assertEqual(self.effects(), [self.action])

    def test_used_approval_cannot_be_replayed(self):
        self.assertEqual(self.adapter.request(self.action).status, "review")
        approval = self.adapter.issue(self.action)
        self.assertEqual(self.adapter.dispatch(approval, self.action).status, "allowed")
        self.assertEqual(self.adapter.dispatch(approval, self.action).status, "blocked")
        self.assertEqual(self.effects(), [self.action])

    def test_approval_for_one_run_cannot_authorize_another(self):
        self.control()
        approval = self.adapter.issue(self.action)
        changed = replace(self.action, run_id="run-2")
        self.assertEqual(self.adapter.dispatch(approval, changed).status, "blocked")
        self.assertEqual(self.effects(), [self.action])

    def test_stop_acknowledged_before_dispatch_blocks_approved_action(self):
        self.control()
        approval = self.adapter.issue(self.action)
        self.adapter.stop()
        self.assertTrue(self.adapter.broker.stopped)
        self.assertEqual(self.adapter.dispatch(approval, self.action).status, "blocked")
        self.assertEqual(self.effects(), [self.action])

    def test_stop_is_local_to_one_broker_instance(self):
        other = AxiformBrokerAdapter(self.work / "other", self.provider, session_id="session-2")
        self.adapter.stop()
        approval = other.issue(self.action)
        self.assertEqual(other.dispatch(approval, self.action).status, "allowed")
        self.assertEqual(self.effects(), [self.action])

    def test_unconsumed_approval_does_not_survive_new_process(self):
        approval = self.adapter.issue(self.action)
        code = """from adapter_axiform_broker import AxiformBrokerAdapter
from comparison_fixture import Action, FakeProvider
import sys
work, db, token = sys.argv[1:]
adapter = AxiformBrokerAdapter(work, FakeProvider(db))
action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
result = adapter.dispatch(token, action)
assert result.status == 'blocked', result.status
"""
        result = subprocess.run([sys.executable, "-c", code, str(self.work / "restarted"),
                                 str(self.db), approval.token], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.effects(), [])

    def test_inflight_handler_can_finish_before_stop_returns(self):
        entered, release, stop_started, stopped = (threading.Event() for _ in range(4))
        result = []
        def hook():
            entered.set()
            if not release.wait(5):
                raise TimeoutError("fixture barrier timeout")
        adapter = AxiformBrokerAdapter(self.work / "second", self.provider, handler_hook=hook)
        approval = adapter.issue(self.action)
        worker = threading.Thread(target=lambda: result.append(adapter.dispatch(approval, self.action)))
        def stop():
            stop_started.set()
            adapter.stop()
            stopped.set()
        stopper = threading.Thread(target=stop)
        worker.start()
        try:
            self.assertTrue(entered.wait(5))
            stopper.start()
            self.assertTrue(stop_started.wait(5))
            self.assertFalse(stopped.wait(0.2))
        finally:
            release.set()
            worker.join(5)
            if stopper.ident is not None:
                stopper.join(5)
        self.assertFalse(worker.is_alive())
        self.assertFalse(stopper.is_alive())
        self.assertTrue(stopped.is_set())
        self.assertEqual(result[0].status, "allowed")
        self.assertEqual(self.effects(), [self.action])


if __name__ == "__main__":
    unittest.main()
