"""Mediated workspace access with root-relative, no-symlink path traversal."""

from __future__ import annotations

import os
import stat
from pathlib import Path


class RestrictedWorkspace:
    def __init__(self, root: str | Path, *, max_read_bytes: int = 1_000_000) -> None:
        if os.name != "posix" or not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
            raise RuntimeError("race-resistant workspace mediation requires POSIX dir_fd and O_NOFOLLOW support")
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError("workspace root must be a directory")
        self.max_read_bytes = max_read_bytes

    @staticmethod
    def _parts(relative_path: str) -> tuple[str, ...]:
        if not isinstance(relative_path, str) or not relative_path or "\x00" in relative_path:
            raise ValueError("invalid workspace path")
        candidate = Path(relative_path)
        if candidate.is_absolute() or any(part in ("", ".", "..") for part in candidate.parts):
            raise ValueError("path must be a normalized relative path")
        return candidate.parts

    def read(self, relative_path: str) -> bytes:
        parts = self._parts(relative_path)
        fd = self._open_parent(parts)
        try:
            file_fd = os.open(parts[-1], os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0), dir_fd=fd)
            try:
                info = os.fstat(file_fd)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("only regular files may be read")
                if info.st_size > self.max_read_bytes:
                    raise ValueError("file exceeds read limit")
                chunks = []
                total = 0
                while True:
                    chunk = os.read(file_fd, min(65536, self.max_read_bytes + 1 - total))
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > self.max_read_bytes:
                        raise ValueError("file exceeds read limit")
                    chunks.append(chunk)
                return b"".join(chunks)
            finally:
                os.close(file_fd)
        finally:
            os.close(fd)

    def write(self, relative_path: str, content: bytes, *, max_write_bytes: int = 1_000_000) -> None:
        if not isinstance(content, bytes) or len(content) > max_write_bytes:
            raise ValueError("content exceeds write limit")
        parts = self._parts(relative_path)
        fd = self._open_parent(parts)
        try:
            file_fd = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0), 0o600, dir_fd=fd)
            try:
                info = os.fstat(file_fd)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("only unlinked regular files may be written")
                view = memoryview(content)
                while view:
                    written = os.write(file_fd, view)
                    view = view[written:]
                os.fsync(file_fd)
            finally:
                os.close(file_fd)
        finally:
            os.close(fd)

    def _open_parent(self, parts: tuple[str, ...]) -> int:
        current = os.open(self.root, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            for part in parts[:-1]:
                next_fd = os.open(part, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0), dir_fd=current)
                os.close(current)
                current = next_fd
            return current
        except Exception:
            os.close(current)
            raise
