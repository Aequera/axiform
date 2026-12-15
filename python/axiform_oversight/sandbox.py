"""Fail-closed Linux process launcher using bubblewrap plus POSIX rlimits.

The launcher deliberately refuses to run unsandboxed if bubblewrap is absent.
This first implementation targets Linux only; other platforms need reviewed
native sandboxes before they can run managed untrusted code.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


class SandboxUnavailable(RuntimeError):
    pass


class ManagedProcessError(RuntimeError):
    pass


@dataclass(frozen=True)
class ProcessLimits:
    wall_seconds: float = 10
    cpu_seconds: int = 5
    memory_bytes: int = 512 * 1024 * 1024
    output_bytes: int = 1_000_000
    max_processes: int = 16

    def __post_init__(self) -> None:
        if not (0.1 <= self.wall_seconds <= 3600):
            raise ValueError("wall time must be between 0.1 and 3600 seconds")
        if min(self.cpu_seconds, self.memory_bytes, self.output_bytes, self.max_processes) < 1:
            raise ValueError("process limits must be positive")


@dataclass(frozen=True)
class ProcessResult:
    returncode: int
    stdout: bytes
    stderr: bytes
    duration_seconds: float


class ManagedProcessRunner:
    def __init__(self, workspace: str | Path, limits: ProcessLimits = ProcessLimits()) -> None:
        self.workspace = Path(workspace).resolve(strict=True)
        if not self.workspace.is_dir():
            raise ValueError("workspace must be a directory")
        self.limits = limits
        self._lock = threading.RLock()
        self._processes: set[subprocess.Popen[bytes]] = set()
        self._stopped = False
        self._bwrap = shutil.which("bwrap")

    @property
    def available(self) -> bool:
        return os.name == "posix" and __import__("sys").platform.startswith("linux") and self._bwrap is not None

    def run(self, argv: Sequence[str]) -> ProcessResult:
        if not argv or any(not isinstance(arg, str) or "\x00" in arg for arg in argv):
            raise ValueError("argv must be a non-empty list of strings")
        if not self.available:
            raise SandboxUnavailable("managed execution requires Linux and bubblewrap; refusing unsandboxed execution")
        command = self._command(list(argv))
        started = time.monotonic()
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=stdout,
                stderr=stderr,
                cwd="/",
                close_fds=True,
                start_new_session=True,
                preexec_fn=self._set_limits,
            )
            with self._lock:
                if self._stopped:
                    self._kill(process)
                    raise ManagedProcessError("oversight shutdown is active")
                self._processes.add(process)
            try:
                try:
                    process.wait(timeout=self.limits.wall_seconds)
                except subprocess.TimeoutExpired:
                    self._kill(process)
                    raise ManagedProcessError("managed process exceeded wall time limit")
                if process.returncode is None:
                    raise ManagedProcessError("managed process did not exit")
                stdout.seek(0)
                stderr.seek(0)
                out = stdout.read(self.limits.output_bytes + 1)
                err = stderr.read(self.limits.output_bytes + 1)
                if len(out) > self.limits.output_bytes or len(err) > self.limits.output_bytes:
                    raise ManagedProcessError("managed process exceeded output limit")
                return ProcessResult(process.returncode, out, err, time.monotonic() - started)
            finally:
                with self._lock:
                    self._processes.discard(process)

    def stop_all(self) -> None:
        with self._lock:
            self._stopped = True
            processes = tuple(self._processes)
        for process in processes:
            self._kill(process)

    def _command(self, argv: list[str]) -> list[str]:
        assert self._bwrap is not None
        args = [self._bwrap, "--die-with-parent", "--new-session", "--unshare-all", "--clearenv", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp"]
        for directory in ("/usr", "/usr/local", "/bin", "/lib", "/lib64"):
            if os.path.exists(directory):
                args += ["--ro-bind", directory, directory]
        args += ["--dir", "/work", "--bind", str(self.workspace), "/work", "--chdir", "/work", "--"]
        return args + argv

    def _set_limits(self) -> None:
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (self.limits.cpu_seconds, self.limits.cpu_seconds))
        resource.setrlimit(resource.RLIMIT_AS, (self.limits.memory_bytes, self.limits.memory_bytes))
        resource.setrlimit(resource.RLIMIT_FSIZE, (self.limits.output_bytes, self.limits.output_bytes))
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
        if hasattr(resource, "RLIMIT_NPROC"):
            resource.setrlimit(resource.RLIMIT_NPROC, (self.limits.max_processes, self.limits.max_processes))

    @staticmethod
    def _kill(process: subprocess.Popen[bytes]) -> None:
        if process.poll() is not None:
            return
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
