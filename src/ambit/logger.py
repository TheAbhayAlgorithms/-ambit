"""Value-safe structured logger for Ambit.

Logs only event codes and integer counts by default. File paths are emitted
only when debug mode is explicitly enabled. Raw variable values are never
accepted or logged.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping


class AmbitLogger:
    """Logger that restricts emitted fields to codes, counts, and debug paths."""

    def __init__(self, *, debug: bool = False, stream_level: int = logging.INFO) -> None:
        """Initialize the value-safe logger.

        Args:
            debug: Whether file paths may be included in log messages.
            stream_level: Minimum standard logging level.
        """
        self._debug = debug
        self._logger = logging.getLogger("ambit")
        self._logger.setLevel(logging.DEBUG if debug else stream_level)

    @property
    def debug_enabled(self) -> bool:
        """Return whether debug path logging is enabled."""
        return self._debug

    def log_event(
        self,
        code: str,
        *,
        counts: Mapping[str, int] | None = None,
        debug_path: str | None = None,
        level: int = logging.INFO,
    ) -> str:
        """Format and emit a value-safe log record.

        Args:
            code: Short machine-readable event or error code.
            counts: Optional mapping of metric names to integer counts.
            debug_path: Optional file path, emitted only when debug is enabled.
            level: Standard logging level for the record.

        Returns:
            The formatted log line.
        """
        parts = [f"code={code}"]
        if counts:
            formatted_counts = ",".join(
                f"{key}={int(value)}" for key, value in sorted(counts.items())
            )
            parts.append(f"counts=[{formatted_counts}]")
        if self._debug and debug_path is not None:
            parts.append(f"path={debug_path}")
        message = " ".join(parts)
        self._logger.log(level, message)
        return message
