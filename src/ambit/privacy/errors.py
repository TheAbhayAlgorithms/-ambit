"""Exception and traceback sanitisation helpers."""

from __future__ import annotations

import re

from ambit.privacy.outputguard import SecretLeakDetectedError, output_guard

_PATH_RE = re.compile(r"(?:[A-Za-z]:\\|/)[^\s:\"'`]+")
_ASSIGNMENT_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*\s*=\s*)([^\s,;]+)")


class AmbitError(Exception):
    """Base error carrying a machine-readable code and sanitised message."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(sanitise_text(message))


def sanitise_text(text: str, *, debug: bool = False) -> str:
    """Scrub any tracked secrets and optional file paths from error text."""
    try:
        output_guard.check_text(text)
    except SecretLeakDetectedError:
        return "<redacted>"

    cleaned = _ASSIGNMENT_RE.sub(r"\1***", text)
    if not debug:
        cleaned = _PATH_RE.sub("<path>", cleaned)
    return cleaned


def sanitise_exception(exc: BaseException, *, debug: bool = False) -> str:
    """Format an exception type and sanitised message without traceback values."""
    exc_name = type(exc).__name__
    raw_msg = str(exc)
    if not raw_msg:
        return exc_name
    safe_msg = sanitise_text(raw_msg, debug=debug)
    return f"{exc_name}: {safe_msg}"
