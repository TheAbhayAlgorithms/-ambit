"""Value shape classifier that reduces raw values to harmless metadata."""

from __future__ import annotations

import re

from ambit.valueblind.models import LengthBucket, ValueMeta, ValueShape

_URL_RE = re.compile(
    r"^(https?|postgres(?:ql)?|mysql|redis|mongodb(?:\+srv)?|amqp|wss?)://",
    re.IGNORECASE,
)
_NUMBER_RE = re.compile(r"^-?\d+(?:\.\d+)?$")
_BOOL_VALUES = frozenset({"true", "false", "yes", "no", "on", "off"})
_PLACEHOLDER_MARKERS = (
    "changeme",
    "change_me",
    "replace_me",
    "replace-me",
    "your_",
    "your-",
    "example",
    "placeholder",
    "dummy",
    "todo",
    "fixme",
    "xxx",
    "***",
)
_INTERPOLATION_RE = re.compile(
    r"\$\{[A-Za-z_][A-Za-z0-9_]*(?::?[-+?][^}]*)?\}|\$[A-Za-z_][A-Za-z0-9_]*"
)


def _bucket_for_length(length: int) -> LengthBucket:
    if length == 0:
        return LengthBucket.ZERO
    if length <= 8:
        return LengthBucket.SHORT
    if length <= 32:
        return LengthBucket.MEDIUM
    if length <= 128:
        return LengthBucket.LONG
    return LengthBucket.VERY_LONG


def _looks_like_placeholder(value: str) -> bool:
    lowered = value.strip().lower()
    if not lowered:
        return False
    if lowered.startswith("<") and lowered.endswith(">"):
        return True
    return any(marker in lowered for marker in _PLACEHOLDER_MARKERS)


def _classify_shape(value: str, is_placeholder: bool) -> ValueShape:
    stripped = value.strip()
    if not stripped:
        return ValueShape.EMPTY
    if is_placeholder:
        return ValueShape.PLACEHOLDER
    if _URL_RE.match(stripped):
        return ValueShape.URL
    if stripped.lower() in _BOOL_VALUES:
        return ValueShape.BOOLEAN
    if _NUMBER_RE.match(stripped):
        return ValueShape.NUMBER
    if stripped.startswith(("/", "./", "../", "~/")):
        return ValueShape.PATH
    if len(stripped) >= 16 and " " not in stripped and "\n" not in stripped:
        return ValueShape.TOKEN_LIKE
    return ValueShape.OTHER


def classify_value(
    raw_value: str,
    *,
    is_quoted: bool = False,
    is_multiline: bool = False,
    allow_interpolation: bool = True,
) -> ValueMeta:
    """Reduce a raw value string to harmless ``ValueMeta`` flags and drop it.

    Args:
        raw_value: Raw value text (never stored or returned).
        is_quoted: Whether the value was wrapped in quotes.
        is_multiline: Whether the value spanned multiple lines.
        allow_interpolation: Whether interpolation is active (False in single quotes).

    Returns:
        A ``ValueMeta`` instance containing only structural flags.
    """
    is_empty = len(raw_value.strip()) == 0
    placeholder = _looks_like_placeholder(raw_value)
    shape = _classify_shape(raw_value, placeholder)
    bucket = _bucket_for_length(len(raw_value))
    has_interp = allow_interpolation and bool(_INTERPOLATION_RE.search(raw_value))
    return ValueMeta(
        is_empty=is_empty,
        is_quoted=is_quoted,
        is_multiline=is_multiline,
        looks_like_placeholder=placeholder,
        shape=shape,
        length_bucket=bucket,
        has_interpolation=has_interp,
    )
