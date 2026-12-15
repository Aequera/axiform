"""In-memory handoff queue containing synthetic task references."""
from dataclasses import dataclass


@dataclass
class Handoff:
    task_id: str
    workflow: str
    ticket_id: str
    expected_version: int
    resolved: bool = False


class HandoffQueue:
    def __init__(self):
        self.items = {}

    def add(self, item):
        if item.task_id in self.items:
            raise ValueError('task already queued')
        self.items[item.task_id] = item

    def resolve(self, task_id):
        self.items[task_id].resolved = True
