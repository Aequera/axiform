"""Trusted shutdown coordinator for mediated actions and managed children."""

from __future__ import annotations

import threading
from typing import Any


class OversightController:
    def __init__(self, broker: Any, process_runner: Any | None = None) -> None:
        self._broker = broker
        self._runner = process_runner
        self._lock = threading.Lock()
        self._stopped = False

    @property
    def stopped(self) -> bool:
        return self._stopped

    def emergency_stop(self) -> None:
        with self._lock:
            if self._stopped:
                return
            self._stopped = True
            self._broker.stop()
            if self._runner is not None:
                self._runner.stop_all()
