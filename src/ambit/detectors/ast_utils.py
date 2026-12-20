"""Safe AST traversal and literal-extraction helpers for detectors."""

from __future__ import annotations

import time
from collections.abc import Iterator

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.limits import check_file_readable


def read_bounded_bytes(scanned_file: ScannedFile, config: AmbitConfig) -> bytes | None:
    """Read file bytes only if the file passes size and binary checks."""
    ok, _reason = check_file_readable(scanned_file.path, max_bytes=config.max_file_bytes)
    if not ok:
        return None
    try:
        return scanned_file.path.read_bytes()
    except OSError:
        return None


def iter_nodes(
    root: Node,
    *,
    max_depth: int = 256,
    timeout_seconds: float = 5.0,
) -> Iterator[Node]:
    """Iterate AST nodes iteratively with bounded syntax depth and timeout."""
    deadline = time.monotonic() + timeout_seconds
    stack: list[tuple[Node, int]] = [(root, 0)]
    while stack:
        if time.monotonic() > deadline:
            break
        node, depth = stack.pop()
        if depth > max_depth:
            continue
        yield node
        for child in reversed(node.children):
            stack.append((child, depth + 1))


def node_text(node: Node, source_bytes: bytes) -> str:
    """Decode the slice of ``source_bytes`` covered by ``node``."""
    return source_bytes[node.start_byte : node.end_byte].decode("utf-8", errors="ignore")


def unquote_literal(raw: str) -> str | None:
    """Return unquoted string literal text, or ``None`` if dynamic/interpolated."""
    stripped = raw.strip()
    if len(stripped) < 2:
        return None
    if stripped[0] in {"'", '"', "`"} and stripped[-1] == stripped[0]:
        inner = stripped[1:-1]
        if "${" in inner or ("{" in inner and stripped[0] in {'"', "'"}):
            return None
        return inner
    return None
