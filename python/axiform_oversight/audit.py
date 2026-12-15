"""Append-only, fsynced HMAC chain. Keep the key outside the log and agents."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import stat
import threading
import time
from pathlib import Path
from typing import Any, Callable


class AuditIntegrityError(RuntimeError):
    pass


class AuditLog:
    def __init__(self, path: str | Path, key: bytes, *, clock: Callable[[], float] = time.time) -> None:
        if len(key) < 32:
            raise ValueError("audit key must contain at least 32 bytes")
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._key = bytes(key)
        self._clock = clock
        self._lock = threading.Lock()
        self._last_hash = self.verify()

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        try:
            json.dumps(event, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError("audit event must be finite JSON data") from exc
        with self._lock:
            # Detect external edits before extending the chain.
            verified_tip = self.verify()
            if verified_tip != self._last_hash:
                raise AuditIntegrityError("audit log changed after it was opened")
            record = {"time": self._clock(), "event": event, "previous": self._last_hash}
            body = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
            record["mac"] = hmac.new(self._key, body.encode("utf-8"), hashlib.sha256).hexdigest()
            line = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n"
            fd = os.open(
                self.path,
                os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0),
                0o600,
            )
            try:
                info = os.fstat(fd)
                expected_uid = getattr(os, "getuid", lambda: info.st_uid)()
                if not stat.S_ISREG(info.st_mode) or info.st_uid != expected_uid:
                    raise AuditIntegrityError("audit target must be a regular file owned by this user")
                os.fchmod(fd, 0o600)
                pending = memoryview(line.encode("utf-8"))
                while pending:
                    written = os.write(fd, pending)
                    if written <= 0:
                        raise OSError("short audit write")
                    pending = pending[written:]
                os.fsync(fd)
            finally:
                os.close(fd)
            self._last_hash = record["mac"]
            return record

    def verify(self) -> str:
        previous = "genesis"
        try:
            fd = os.open(self.path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        except FileNotFoundError:
            return previous
        except OSError as exc:
            raise AuditIntegrityError("audit log cannot be opened safely") from exc
        try:
            info = os.fstat(fd)
            expected_uid = getattr(os, "getuid", lambda: info.st_uid)()
            if not stat.S_ISREG(info.st_mode) or info.st_uid != expected_uid:
                raise AuditIntegrityError("audit target must be a regular file owned by this user")
            with os.fdopen(fd, "rb") as stream:
                fd = -1
                for number, raw in enumerate(stream, 1):
                    record = json.loads(raw)
                    mac = record.pop("mac")
                    if record.get("previous") != previous:
                        raise AuditIntegrityError(f"broken audit link at line {number}")
                    body = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
                    expected = hmac.new(self._key, body.encode("utf-8"), hashlib.sha256).hexdigest()
                    if not hmac.compare_digest(str(mac), expected):
                        raise AuditIntegrityError(f"invalid audit authentication at line {number}")
                    previous = str(mac)
        except AuditIntegrityError:
            raise
        except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
            raise AuditIntegrityError("audit log is unreadable or malformed") from exc
        finally:
            if fd >= 0:
                os.close(fd)
        return previous
