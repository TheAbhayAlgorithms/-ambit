"""Key-only dotenv tokenizer.

This module is the only code in Ambit permitted to touch raw dotenv value text.
Every parsed value is immediately reduced to ``ValueMeta`` and dropped before
returning.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from ambit.valueblind.classify import classify_value
from ambit.valueblind.models import TokenEntry

_KEY_RE = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$")


def _strip_inline_comment(text: str) -> str:
    """Strip an unquoted inline ``#`` comment preceded by whitespace or start."""
    for idx, ch in enumerate(text):
        if ch == "#" and (idx == 0 or text[idx - 1].isspace()):
            return text[:idx].strip()
    return text.strip()


def _read_quoted(
    lines: list[str],
    start_idx: int,
    initial_after_eq: str,
    quote: str,
) -> tuple[str, int, bool]:
    """Read a single- or double-quoted value, supporting multi-line spans."""
    chunk = initial_after_eq[1:]
    idx = start_idx
    multiline = False
    collected: list[str] = []

    while True:
        pos = 0
        escaped = False
        while pos < len(chunk):
            ch = chunk[pos]
            if quote == '"' and ch == "\\" and not escaped:
                escaped = True
                pos += 1
                continue
            if ch == quote and not escaped:
                collected.append(chunk[:pos])
                return "".join(collected), idx, multiline
            escaped = False
            pos += 1

        collected.append(chunk)
        idx += 1
        if idx >= len(lines):
            return "".join(collected), idx - 1, multiline
        multiline = True
        collected.append("\n")
        chunk = lines[idx]


def tokenize_dotenv(
    content: str,
    *,
    on_raw_value: Callable[[str], None] | None = None,
) -> list[TokenEntry]:
    """Parse dotenv text into key-only ``TokenEntry`` records.

    Args:
        content: Full text of a dotenv file.
        on_raw_value: Optional callback used solely to register non-empty raw
            values with the in-memory leak tripwire.

    Returns:
        A list of ``TokenEntry`` objects containing keys, line numbers, and
        harmless ``ValueMeta`` flags. Raw values are never returned.
    """
    lines = content.splitlines()
    entries: list[TokenEntry] = []
    idx = 0

    while idx < len(lines):
        raw_line = lines[idx]
        stripped = raw_line.lstrip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue

        match = _KEY_RE.match(stripped)
        if not match:
            idx += 1
            continue

        key = match.group(1)
        after_eq = match.group(2).lstrip()
        line_number = idx + 1

        if after_eq.startswith(("'", '"')):
            quote = after_eq[0]
            raw_val, end_idx, multiline = _read_quoted(lines, idx, after_eq, quote)
            if on_raw_value is not None and raw_val.strip():
                on_raw_value(raw_val)
            meta = classify_value(
                raw_val,
                is_quoted=True,
                is_multiline=multiline,
                allow_interpolation=(quote == '"'),
            )
            idx = end_idx + 1
        else:
            raw_val = _strip_inline_comment(after_eq)
            if on_raw_value is not None and raw_val:
                on_raw_value(raw_val)
            meta = classify_value(
                raw_val,
                is_quoted=False,
                is_multiline=False,
                allow_interpolation=True,
            )
            idx += 1

        entries.append(TokenEntry(key=key, line_number=line_number, meta=meta))

    return entries
