"""A deterministic in-process coordination toy, not a security boundary.

No external actions, durable stop, identity, provider verification or real
approval. Compare an old decision used blindly with revalidation under a lock.
"""
from dataclasses import dataclass
from threading import RLock


@dataclass(frozen=True)
class Ticket:
    epoch: int
    action: str


class ToyGate:
    def __init__(self):
        self._lock = RLock()
        self._epoch = 0
        self._stopped = False
        self._allowed = False

    def authorize(self):
        with self._lock:
            self._epoch += 1
            self._allowed = True

    def revoke(self):
        with self._lock:
            self._epoch += 1
            self._allowed = False

    def stop(self):
        with self._lock:
            self._epoch += 1
            self._stopped = True

    def ticket(self, action):
        with self._lock:
            if self._stopped or not self._allowed:
                return None
            return Ticket(self._epoch, action)

    def dispatch(self, ticket, action, handler):
        """The lock spans the handler: stop waits for an in-flight handler."""
        with self._lock:
            if (not isinstance(ticket, Ticket) or self._stopped or not self._allowed
                    or ticket.epoch != self._epoch or ticket.action != action):
                return False
            handler(action)
            return True


def blindly_dispatch(previously_allowed, action, handler):
    """Deliberately flawed comparison: acts on an earlier decision."""
    if previously_allowed:
        handler(action)
        return True
    return False
