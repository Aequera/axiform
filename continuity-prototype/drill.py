"""A synthetic support workflow demonstrating outage and reconciliation.

All state is in memory. This is a simulation, not an integration or security boundary.
"""

from dataclasses import dataclass, field


@dataclass
class Ticket:
    subject: str
    status: str
    revision: int


@dataclass
class Change:
    ticket_id: str
    base_revision: int
    status: str
    result: str = "pending"


@dataclass
class Drill:
    tickets: dict[str, Ticket]
    identity_available: bool = True
    changes: list[Change] = field(default_factory=list)
    events: list[str] = field(default_factory=list)

    def interrupt_identity(self):
        self.identity_available = False
        self.events.append("Identity provider unavailable")

    def stage_status(self, ticket_id: str, status: str):
        if self.identity_available:
            raise ValueError("Start the simulated outage before staging emergency work")
        if ticket_id not in self.tickets:
            raise ValueError("Ticket is absent from the simulated snapshot")
        if status not in {"open", "investigating", "resolved"}:
            raise ValueError("Unsupported ticket status")
        if any(change.ticket_id == ticket_id and change.result == "pending" for change in self.changes):
            raise ValueError("A pending change already exists for this ticket")
        self.changes.append(Change(ticket_id, self.tickets[ticket_id].revision, status))
        self.events.append(f"Staged status change for {ticket_id}")

    def reconcile(self, restored_tickets: dict[str, Ticket]):
        if not self.identity_available:
            raise ValueError("Restore the simulated identity service before reconciliation")
        for change in self.changes:
            if change.result != "pending":
                continue
            restored = restored_tickets.get(change.ticket_id)
            if restored is None or restored.revision != change.base_revision:
                change.result = "conflict"
                self.events.append(f"Review required for {change.ticket_id}")
                continue
            restored.status = change.status
            restored.revision += 1
            change.result = "applied"
            self.events.append(f"Applied staged status for {change.ticket_id}")

    def restore_identity(self):
        self.identity_available = True
        self.events.append("Identity provider restored")


def main():
    print("SIMULATION: no external systems are accessed")
    drill = Drill({"T-1": Ticket("Customer access", "open", 1), "T-2": Ticket("Billing question", "open", 1)})
    drill.interrupt_identity()
    drill.stage_status("T-1", "investigating")
    drill.stage_status("T-2", "resolved")
    restored = {"T-1": Ticket("Customer access", "open", 1), "T-2": Ticket("Billing question", "investigating", 2)}
    drill.restore_identity()
    drill.reconcile(restored)
    for event in drill.events:
        print(event)
    for change in drill.changes:
        print(f"{change.ticket_id}: {change.result}")


if __name__ == "__main__":
    main()
