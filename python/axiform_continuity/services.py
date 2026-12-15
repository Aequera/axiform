"""Synthetic services. Fixture setup and out-of-band edits bypass simulated outages."""

from __future__ import annotations

from copy import deepcopy
from threading import Lock
from typing import Any


class Unavailable(RuntimeError):
    """The simulated service rejected the call before applying it."""


class UnknownOutcome(RuntimeError):
    """A request timed out and the caller must check the remote receipt."""


class Conflict(RuntimeError):
    """Stale state or reuse of an idempotency key for a different request."""


class _Service:
    def __init__(self) -> None:
        self.state = "up"
        self._lock = Lock()

    def _check(self) -> None:
        # A compromised service still responds during the simulated incident.
        if self.state not in ("up", "compromised"):
            raise Unavailable("service unavailable")


class Helpdesk(_Service):
    def __init__(self) -> None:
        super().__init__()
        self.tickets: dict[str, dict[str, Any]] = {}
        self._receipts: dict[str, tuple[tuple[str, int, str], dict[str, Any]]] = {}

    def add(self, ticket_id: str) -> dict[str, Any]:
        with self._lock:
            if ticket_id in self.tickets:
                raise Conflict("ticket already exists")
            ticket = {"id": ticket_id, "status": "open", "assignee": "support",
                      "notes": [], "version": 1}
            self.tickets[ticket_id] = ticket
            return deepcopy(ticket)

    def read(self, ticket_id: str) -> dict[str, Any]:
        with self._lock:
            self._check()
            return deepcopy(self.tickets[ticket_id])

    def edit(self, ticket_id: str, note: str) -> None:
        with self._lock:
            ticket = self.tickets[ticket_id]
            ticket["notes"].append(note)
            ticket["version"] += 1

    def close(self, ticket_id: str, expected_version: int, note: str, key: str) -> dict[str, Any]:
        with self._lock:
            self._check()
            request = (ticket_id, expected_version, note)
            if key in self._receipts:
                previous, receipt = self._receipts[key]
                if previous != request:
                    raise Conflict("closure key already bound to another request")
                return deepcopy(receipt)
            ticket = self.tickets[ticket_id]
            if ticket["version"] != expected_version or ticket["status"] != "open":
                raise Conflict("ticket changed before closure")
            ticket["status"] = "closed"
            ticket["notes"].append(note)
            ticket["version"] += 1
            self._receipts[key] = (request, deepcopy(ticket))
            return deepcopy(ticket)


class Payments(_Service):
    """One refund per synthetic ticket. Amounts are integer cents."""

    def __init__(self) -> None:
        super().__init__()
        self.refunds: dict[str, dict[str, Any]] = {}
        self._reversals: dict[str, str] = {}
        self.lose_next_response = False

    def issue(self, ticket_id: str, amount: int, key: str) -> dict[str, Any]:
        with self._lock:
            self._check()
            if type(amount) is not int or amount <= 0:
                raise ValueError("expected a positive amount in cents")
            if key in self.refunds:
                receipt = self.refunds[key]
                if (receipt["ticket_id"], receipt["amount"]) != (ticket_id, amount):
                    raise Conflict("refund key already bound to another request")
                return receipt.copy()
            if key in self._reversals or any(r["ticket_id"] == ticket_id for r in self.refunds.values()):
                raise Conflict("payment key or ticket already used")
            receipt = {"id": f"R-{len(self.refunds) + 1}", "ticket_id": ticket_id,
                       "amount": amount, "status": "issued"}
            self.refunds[key] = receipt
            if self.lose_next_response:
                self.lose_next_response = False
                raise UnknownOutcome("lost payment response")
            return receipt.copy()

    def lookup(self, key: str) -> dict[str, Any] | None:
        with self._lock:
            self._check()
            receipt = self.refunds.get(key)
            return receipt.copy() if receipt else None

    def reverse(self, key: str, reversal_key: str) -> dict[str, Any]:
        with self._lock:
            self._check()
            receipt = self.refunds[key]
            if reversal_key in self._reversals:
                if self._reversals[reversal_key] != key:
                    raise Conflict("reversal key already bound to another refund")
                return receipt.copy()
            if reversal_key in self.refunds or receipt["status"] != "issued":
                raise Conflict("refund cannot be reversed")
            receipt["status"] = "reversed"
            self._reversals[reversal_key] = key
            return receipt.copy()

    def edit(self, key: str, amount: int) -> None:
        """Simulate a separate operator changing a payment record."""
        with self._lock:
            self.refunds[key]["amount"] = amount
