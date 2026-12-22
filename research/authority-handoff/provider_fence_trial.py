"""Synthetic test of provider-side fencing for stale recovery dispatches."""
from dataclasses import dataclass
from threading import Event, Lock, Thread
import unittest


@dataclass(frozen=True)
class Ticket:
    action: str
    epoch: int


class SyntheticProvider:
    """A provider that atomically checks its active fence with each effect."""
    def __init__(self):
        self._lock = Lock()
        self._fences = {}
        self.effects = []

    def fence(self, action, epoch):
        with self._lock:
            self._fences[action] = max(epoch, self._fences.get(action, 0))

    def perform(self, ticket):
        with self._lock:
            if ticket.epoch != self._fences.get(ticket.action, ticket.epoch):
                return False
            self.effects.append((ticket.action, ticket.epoch))
            return True


class Coordinator:
    """Local authority state; provider fence acknowledgement is explicit."""
    def __init__(self, provider):
        self.provider = provider
        self.epochs = {}
        self.stopped = set()

    def authorize(self, action):
        epoch = self.epochs.get(action, 1)
        if action in self.stopped:
            raise PermissionError("stopped")
        return Ticket(action, epoch)

    def revoke_and_fence(self, action):
        epoch = self.epochs.get(action, 1) + 1
        self.epochs[action] = epoch
        self.stopped.add(action)
        # Return means the provider fence is acknowledged and serialized with effects.
        self.provider.fence(action, epoch)
        return epoch


def dispatch_after_preflight(coordinator, ticket, checked, resume):
    """Model a process paused after local check, before provider dispatch."""
    if ticket.action in coordinator.stopped or coordinator.epochs.get(ticket.action, 1) != ticket.epoch:
        return False
    checked.set()
    resume.wait()
    return coordinator.provider.perform(ticket)


class ProviderFenceTests(unittest.TestCase):
    def test_normal_action_is_positive_control(self):
        p = SyntheticProvider(); c = Coordinator(p)
        ticket = c.authorize("refund:42")
        self.assertTrue(p.perform(ticket))
        self.assertEqual(p.effects, [("refund:42", 1)])

    def test_acknowledged_provider_fence_blocks_prechecked_stale_dispatch(self):
        p = SyntheticProvider(); c = Coordinator(p)
        ticket = c.authorize("refund:42")
        checked, resume = Event(), Event()
        result = []
        worker = Thread(target=lambda: result.append(dispatch_after_preflight(c, ticket, checked, resume)))
        worker.start(); self.assertTrue(checked.wait(2))
        c.revoke_and_fence("refund:42")
        resume.set(); worker.join(2)
        self.assertFalse(worker.is_alive())
        self.assertEqual(result, [False])
        self.assertEqual(p.effects, [])

    def test_unacknowledged_fence_leaves_stale_effect_possible(self):
        p = SyntheticProvider(); c = Coordinator(p)
        ticket = c.authorize("refund:42")
        checked, resume = Event(), Event()
        result = []
        worker = Thread(target=lambda: result.append(dispatch_after_preflight(c, ticket, checked, resume)))
        worker.start(); self.assertTrue(checked.wait(2))
        # Local revoke without provider acknowledgement: deliberately model a lost fence.
        c.epochs["refund:42"] = 2; c.stopped.add("refund:42")
        resume.set(); worker.join(2)
        self.assertEqual(result, [True])
        self.assertEqual(p.effects, [("refund:42", 1)])

    def test_effect_that_wins_provider_order_precedes_revoke_ack(self):
        p = SyntheticProvider(); c = Coordinator(p)
        ticket = c.authorize("refund:42")
        self.assertTrue(p.perform(ticket))
        c.revoke_and_fence("refund:42")
        self.assertEqual(p.effects, [("refund:42", 1)])
        self.assertFalse(p.perform(ticket))

    def test_fence_is_scoped_to_action(self):
        p = SyntheticProvider(); c = Coordinator(p)
        stale = c.authorize("refund:42")
        other = c.authorize("refund:43")
        c.revoke_and_fence("refund:42")
        self.assertFalse(p.perform(stale))
        self.assertTrue(p.perform(other))


if __name__ == "__main__":
    unittest.main(verbosity=2)
