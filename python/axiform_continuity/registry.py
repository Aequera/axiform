"""The scripted support agent's registered workflows."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Workflow:
    steps: tuple[str, ...]
    dependencies: tuple[str, ...]
    mode: str
    agent: str = "support"


WORKFLOWS = {
    "refund": Workflow(
        ("read_ticket", "issue_refund", "close_ticket"), ("helpdesk", "payments"), "pause"
    ),
    "reply": Workflow(("read_ticket", "reply_and_close"), ("helpdesk",), "queue"),
}


def step_key(task_id: str, index: int) -> str:
    """Retries must reuse the same task ID and workflow step."""
    if not task_id or type(index) is not int or index < 0:
        raise ValueError("a task ID and nonnegative step index are required")
    return f"{task_id}:{index}"
