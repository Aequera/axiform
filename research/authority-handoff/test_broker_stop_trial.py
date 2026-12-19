"""Controlled observations of the repository's existing ToolBroker.

The side effect is an in-memory list append. No external services are contacted.
Run from the repository root with PYTHONPATH=python python3 -m unittest discover
    -s research/authority-handoff -p test_broker_stop_trial.py -v
"""
import tempfile
import threading
import unittest
from pathlib import Path

from axiform_oversight import Action, ApprovalAuthority, AuditLog, Decision, Policy, PolicyRule, ToolBroker


class BrokerStopTrial(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.audit = AuditLog(Path(self.directory.name) / 'audit.jsonl', b'a' * 32)
        self.approvals = ApprovalAuthority(b'b' * 32, lambda name, credential: name == 'test' and credential == 'yes')
        self.broker = ToolBroker(Policy((PolicyRule('send_mock', Decision.REVIEW),)), self.audit, self.approvals)
        self.action = Action('send_mock', {'recipient': 'sam@example.com', 'body': 'Approved'})
        self.effects = []

    def tearDown(self):
        self.directory.cleanup()

    def issue(self):
        return self.approvals.issue(self.action, 'test', 'yes', session_id=self.broker.session_id,
                                    policy_version=self.broker.policy_version)

    def test_completed_stop_blocks_previously_approved_action(self):
        self.broker.register_tool('send_mock', lambda args: self.effects.append(args))
        approval = self.issue()
        self.broker.stop()
        result = self.broker.approve_and_execute(approval, self.action)
        self.assertEqual(result.status, 'blocked')
        self.assertEqual(self.effects, [])

    def test_changed_body_is_not_covered_by_original_approval(self):
        self.broker.register_tool('send_mock', lambda args: self.effects.append(args))
        approval = self.issue()
        changed = Action('send_mock', {'recipient': 'sam@example.com', 'body': 'Changed'})
        result = self.broker.approve_and_execute(approval, changed)
        self.assertEqual(result.status, 'blocked')
        self.assertEqual(self.effects, [])

    def test_stop_waits_for_already_running_handler(self):
        entered, release, stop_started, stop_returned = (threading.Event() for _ in range(4))
        results = []

        def handler(args):
            entered.set()
            if not release.wait(5):
                raise TimeoutError('test timed out waiting for handler release')
            self.effects.append(args)
            return 'simulated effect'

        self.broker.register_tool('send_mock', handler)
        approval = self.issue()
        action_thread = threading.Thread(target=lambda: results.append(self.broker.approve_and_execute(approval, self.action)))

        def request_stop():
            stop_started.set()
            self.broker.stop()
            stop_returned.set()

        stop_thread = threading.Thread(target=request_stop)
        action_thread.start()
        try:
            self.assertTrue(entered.wait(5), 'handler did not begin')
            stop_thread.start()
            self.assertTrue(stop_started.wait(5), 'stop thread did not begin')
            self.assertFalse(stop_returned.wait(0.2), 'stop returned while handler was held')
        finally:
            release.set()
            action_thread.join(5)
            if stop_thread.ident is not None:
                stop_thread.join(5)
        self.assertFalse(action_thread.is_alive())
        self.assertFalse(stop_thread.is_alive())
        self.assertTrue(stop_returned.is_set())
        self.assertEqual(results[0].status, 'allowed')
        self.assertEqual(len(self.effects), 1)
        self.assertTrue(self.broker.stopped)


if __name__ == '__main__':
    unittest.main()
