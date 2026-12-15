"""Synthetic continuity drill. No real services, storage, or network access."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    name: str
    dependencies: frozenset[str]


TASKS = (
    Task("View cached support request", frozenset({"local_snapshot"})),
    Task("Record a local triage decision", frozenset({"local_snapshot"})),
    Task("Send customer response", frozenset({"email", "identity"})),
    Task("Issue refund", frozenset({"payments", "identity"})),
)


def classify(unavailable: set[str]) -> list[tuple[str, str]]:
    """Describe sample tasks allowed by the declared simulated dependencies."""
    return [
        (task.name, "pending" if task.dependencies & unavailable else "available")
        for task in TASKS
    ]


def main() -> None:
    print("SIMULATION — identity provider unavailable")
    for name, status in classify({"identity"}):
        print(f"{status.upper():9} {name}")
    print("No integrations, persistence, enforcement, or recovery are implemented.")


if __name__ == "__main__":
    main()
