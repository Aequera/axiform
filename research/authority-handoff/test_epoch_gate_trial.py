import threading
import unittest

from epoch_gate_trial import ToyGate, blindly_dispatch
from axiform_continuity_store.action_workflow import SyntheticAction
from axiform_continuity_store.recovery_decision import (
    Context, KeyGuarantee, Recommendation, Scope, Signal, decide,
)


class EpochGateTrial(unittest.TestCase):
    def setUp(self):
        self.gate = ToyGate()
        self.gate.authorize()
        self.effects = []

    def test_positive_control(self):
        ticket = self.gate.ticket('send')
        self.assertTrue(self.gate.dispatch(ticket, 'send', self.effects.append))
        self.assertEqual(self.effects, ['send'])

    def test_stop_after_review_invalidates_ticket(self):
        ticket = self.gate.ticket('send')
        self.gate.stop()
        self.assertFalse(self.gate.dispatch(ticket, 'send', self.effects.append))
        self.assertEqual(self.effects, [])
        self.assertTrue(blindly_dispatch(True, 'send', self.effects.append))
        self.assertEqual(self.effects, ['send'])

    def test_real_recovery_recommendation_is_stale_after_stop(self):
        action = SyntheticAction('run-1', 'op-1', 'fake_bank.pay', 'alice', 50, 'USD', 'test')
        scope = Scope('fake', 'test', 'v1', 'test-region')
        guarantee = KeyGuarantee(scope, action, 'key-1', 'key-1', Signal.YES, Signal.YES,
                                 Signal.YES, 200, 100, 150)
        context = Context(scope, action, action, Signal.NO, Signal.YES, key_guarantee=guarantee)
        prior = decide(context)
        ticket = self.gate.ticket('send')
        self.assertEqual(prior.recommendation, Recommendation.RETRY_SAME_KEY)
        self.gate.stop()
        # The independent recommendation object does not change when stop changes.
        self.assertEqual(prior.recommendation, Recommendation.RETRY_SAME_KEY)
        self.assertFalse(self.gate.dispatch(ticket, 'send', self.effects.append))
        self.assertEqual(self.effects, [])

    def test_revoke_then_reauthorize_does_not_reuse_old_ticket(self):
        old = self.gate.ticket('send')
        self.gate.revoke()
        self.gate.authorize()
        self.assertFalse(self.gate.dispatch(old, 'send', self.effects.append))
        self.assertTrue(self.gate.dispatch(self.gate.ticket('send'), 'send', self.effects.append))
        self.assertEqual(self.effects, ['send'])

    def test_ticket_for_one_action_cannot_execute_another(self):
        self.assertFalse(self.gate.dispatch(self.gate.ticket('send'), 'delete', self.effects.append))
        self.assertEqual(self.effects, [])

    def test_stop_waits_for_started_handler_then_prevents_new_action(self):
        entered, release, stop_started, stopped = (threading.Event() for _ in range(4))
        results = []
        def handler(action):
            entered.set()
            if not release.wait(5):
                raise TimeoutError('fixture handler timed out')
            self.effects.append(action)
        def stop():
            stop_started.set()
            self.gate.stop()
            stopped.set()
        ticket = self.gate.ticket('send')
        worker = threading.Thread(target=lambda: results.append(self.gate.dispatch(ticket, 'send', handler)))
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
        self.assertEqual(results, [True])
        self.assertEqual(self.effects, ['send'])
        self.assertTrue(stopped.is_set())
        self.assertFalse(self.gate.dispatch(ticket, 'send', self.effects.append))


if __name__ == '__main__':
    unittest.main()
