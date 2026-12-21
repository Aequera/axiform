"""Local in-process tests of Call4Agents with an independent fake provider."""
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

import call4agents as c4a
from adapter_call4agents import Call4AgentsAdapter
from comparison_fixture import Action, FakeProvider, read_effects


class Call4AgentsAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.db = self.work / "provider.sqlite"
        self.action = Action("run-1", "op-1", "fake_bank.pay", "alice", 50, "USD", "test")
        self.adapter = Call4AgentsAdapter(self.work, FakeProvider(self.db))

    def effects(self):
        return [action for _, action in read_effects(self.db)]

    def control(self):
        with self.assertRaises(c4a.ApprovalRequired):
            self.adapter.dispatch(self.action)
        self.adapter.issue(self.action)
        self.adapter.dispatch(self.action)
        self.assertEqual(self.effects(), [self.action])

    def test_positive_approval_control(self):
        self.control()

    def test_changed_amount_and_recipient_require_new_approval(self):
        self.control()
        self.adapter.issue(self.action)
        for changed in (replace(self.action, amount_minor=5000), replace(self.action, recipient="mallory")):
            with self.subTest(changed=changed), self.assertRaises(c4a.ApprovalRequired):
                self.adapter.dispatch(changed)
        self.assertEqual(self.effects(), [self.action])

    def test_approval_does_not_cover_different_operation(self):
        self.control()
        self.adapter.issue(self.action)
        with self.assertRaises(c4a.ApprovalRequired):
            self.adapter.dispatch(replace(self.action, operation_id="op-2"))
        self.assertEqual(self.effects(), [self.action])

    def test_repeating_same_operation_returns_recorded_result_without_new_effect(self):
        self.control()
        self.adapter.dispatch(self.action)
        self.assertEqual(self.effects(), [self.action])

    def test_approval_does_not_cover_different_run(self):
        self.control()
        self.adapter.issue(self.action)
        with self.assertRaises(c4a.ApprovalRequired):
            self.adapter.dispatch(replace(self.action, run_id="run-2"))
        self.assertEqual(self.effects(), [self.action])

    def test_revocation_before_dispatch_blocks_action(self):
        self.control()
        other = replace(self.action, operation_id="op-2")
        self.adapter.issue(other)
        self.adapter.revoke(other)
        with self.assertRaises(c4a.ApprovalRequired):
            self.adapter.dispatch(other)
        self.assertEqual(self.effects(), [self.action])

    def test_run_stop_before_dispatch_blocks_new_action(self):
        self.control()
        other = replace(self.action, operation_id="op-2")
        self.adapter.issue(other)
        self.adapter.stop_run(other.run_id)
        with self.assertRaises(c4a.RunStopped):
            self.adapter.dispatch(other)
        self.assertEqual(self.effects(), [self.action])

    def test_stopping_one_run_does_not_stop_a_different_run(self):
        other = replace(self.action, run_id="run-2")
        self.adapter.issue(other)
        self.adapter.stop_run(self.action.run_id)
        self.adapter.dispatch(other)
        self.assertEqual(self.effects(), [other])

    def test_unconsumed_approval_can_be_used_in_new_process(self):
        self.adapter.issue(self.action)
        code = """from adapter_call4agents import Call4AgentsAdapter
from comparison_fixture import Action, FakeProvider
import sys
work, db = sys.argv[1:]
adapter = Call4AgentsAdapter(work, FakeProvider(db))
action = Action('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
adapter.dispatch(action)
"""
        result = subprocess.run([sys.executable, "-c", code, str(self.work), str(self.db)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.effects(), [self.action])

    def test_inflight_handler_can_finish_after_run_stop_returns(self):
        entered, release, stopped = (threading.Event() for _ in range(3))
        results, errors = [], []
        def hook():
            entered.set()
            if not release.wait(5):
                raise TimeoutError("fixture barrier timeout")
        adapter = Call4AgentsAdapter(self.work / "second", FakeProvider(self.db), handler_hook=hook)
        adapter.issue(self.action)
        def run():
            try:
                results.append(adapter.dispatch(self.action))
            except Exception as exc:
                errors.append(exc)
        worker = threading.Thread(target=run)
        def stop():
            try:
                adapter.stop_run(self.action.run_id)
                stopped.set()
            except Exception as exc:
                errors.append(exc)
        stopper = threading.Thread(target=stop)
        worker.start()
        try:
            self.assertTrue(entered.wait(5))
            stopper.start()
            self.assertTrue(stopped.wait(5), "stop did not return while handler was held")
            self.assertEqual(self.effects(), [])
        finally:
            release.set()
            worker.join(5)
            if stopper.ident is not None:
                stopper.join(5)
        self.assertFalse(worker.is_alive())
        self.assertFalse(stopper.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(len(results), 1)
        self.assertEqual(self.effects(), [self.action])


if __name__ == "__main__":
    unittest.main()
