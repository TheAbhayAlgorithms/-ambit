"""Single output chokepoint and in-memory leak tripwire.

All stdout, stderr, and file writes in Ambit route through ``OutputGuard``.
It maintains a non-loggable, non-picklable in-memory set of raw values seen
during a run and aborts with a generic error if any output contains one.
"""

from __future__ import annotations

import atexit
import os
import sys
import threading
from pathlib import Path
from typing import NoReturn, TextIO


class SecretLeakDetectedError(RuntimeError):
    """Raised when the output guard detects a seen value in outgoing text."""

    def __init__(self) -> None:
        super().__init__("Output blocked: sensitive value detected by leak tripwire.")


class OutputGuard:
    """Single output chokepoint with an in-memory leak tripwire."""

    __slots__ = ("_lock", "_min_length", "_seen")

    def __init__(self, *, min_length: int = 4) -> None:
        """Initialize the output guard.

        Args:
            min_length: Minimum value length tracked by the tripwire.
        """
        self._seen: set[str] = set()
        self._min_length = min_length
        self._lock = threading.Lock()

    def __repr__(self) -> str:
        """Return a non-informative representation."""
        return "<OutputGuard>"

    def __str__(self) -> str:
        """Return a non-informative string."""
        return "<OutputGuard>"

    def __reduce__(self) -> NoReturn:
        """Refuse pickling so tracked values cannot be serialized."""
        raise TypeError("OutputGuard is non-picklable")

    def __reduce_ex__(self, protocol: object) -> NoReturn:
        """Refuse pickling under any protocol."""
        raise TypeError("OutputGuard is non-picklable")

    def register_seen(self, value: str) -> None:
        """Record a seen value in memory for leak detection only."""
        if len(value) < self._min_length:
            return
        with self._lock:
            self._seen.add(value)

    def seen_count(self) -> int:
        """Return the number of tracked values without exposing any of them."""
        with self._lock:
            return len(self._seen)

    def check_text(self, text: str) -> None:
        """Abort with a generic error if ``text`` contains any tracked value."""
        with self._lock:
            snapshot = tuple(self._seen)
        for secret in snapshot:
            if secret in text:
                raise SecretLeakDetectedError()

    def emit_stdout(self, text: str, *, stream: TextIO | None = None) -> None:
        """Check and write ``text`` to stdout (or an explicit stream)."""
        self.check_text(text)
        target = sys.stdout if stream is None else stream
        target.write(text)
        target.flush()

    def emit_stderr(self, text: str, *, stream: TextIO | None = None) -> None:
        """Check and write ``text`` to stderr (or an explicit stream)."""
        self.check_text(text)
        target = sys.stderr if stream is None else stream
        target.write(text)
        target.flush()

    def write_file(self, path: Path, text: str, *, mode: int = 0o600) -> None:
        """Check ``text`` and write it to ``path`` with owner-only permissions."""
        self.check_text(text)
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(text)
        finally:
            os.chmod(path, mode)

    def clear(self) -> None:
        """Clear all tracked values from memory."""
        with self._lock:
            self._seen.clear()


output_guard = OutputGuard()
atexit.register(output_guard.clear)
