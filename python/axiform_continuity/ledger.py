"""Single-process simulation ledger. Supply the same external key to reopen it."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from axiform_oversight.audit import AuditIntegrityError, AuditLog


class Ledger:
    """Keep synthetic workflow evidence and broker decisions on one audit chain.

    The demo owns the directory and has a single writer. An independent trusted
    checkpoint would be needed to establish completeness across restarts.
    """

    def __init__(self, path: str | Path, key: bytes) -> None:
        self.audit = AuditLog(path, key)

    def record(self, kind: str, task_id: str, **fields: Any) -> None:
        self.audit.append({"kind": kind, "task_id": task_id, **fields})

    def verify(self) -> str:
        return self.audit.verify()

    def events(self, task_id: str | None = None) -> list[dict[str, Any]]:
        """Read verified workflow events, excluding the broker's policy records."""
        tip = self.verify()
        if tip == "genesis":
            return []
        events = []
        with self.audit.path.open(encoding="utf-8") as stream:
            last = "genesis"
            for line in stream:
                entry = json.loads(line)
                last = entry["mac"]
                event = entry["event"]
                if "kind" in event and (task_id is None or event["task_id"] == task_id):
                    events.append(event)
        if last != tip:
            raise AuditIntegrityError("ledger changed while reading")
        return events
