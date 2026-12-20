"""Redacted wrapper type that always renders as three asterisks."""

from __future__ import annotations

from typing import Any

REDACTED_TEXT = "***"


class Redacted:
    """Opaque wrapper whose string, repr, format, pickle, and JSON forms are ``***``.

    Any accidental formatting, logging, or serialization of a ``Redacted``
    instance produces ``***`` and never exposes the underlying value.
    """

    __slots__ = ("_raw",)

    def __init__(self, value: object = REDACTED_TEXT) -> None:
        """Wrap a value while preventing accidental display.

        Args:
            value: The sensitive value to hide.
        """
        object.__setattr__(self, "_raw", value)

    def __str__(self) -> str:
        """Return three asterisks."""
        return REDACTED_TEXT

    def __repr__(self) -> str:
        """Return three asterisks."""
        return REDACTED_TEXT

    def __format__(self, format_spec: str) -> str:
        """Return three asterisks regardless of format specification."""
        return REDACTED_TEXT

    def __reduce__(self) -> tuple[type[Redacted], tuple[str]]:
        """Serialize as a redacted placeholder during pickling."""
        return (Redacted, (REDACTED_TEXT,))

    def __reduce_ex__(self, protocol: object) -> tuple[type[Redacted], tuple[str]]:
        """Serialize as a redacted placeholder for any pickle protocol."""
        return (Redacted, (REDACTED_TEXT,))

    def to_json(self) -> str:
        """Return the JSON-safe redacted representation."""
        return REDACTED_TEXT

    def __eq__(self, other: object) -> bool:
        """Compare only by Redacted identity without revealing contents."""
        return isinstance(other, Redacted)

    def __hash__(self) -> int:
        """Return a constant hash independent of the wrapped value."""
        return hash(REDACTED_TEXT)


def redacted_json_default(obj: Any) -> str:
    """JSON ``default`` hook that serializes ``Redacted`` as ``***``."""
    if isinstance(obj, Redacted):
        return obj.to_json()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")
