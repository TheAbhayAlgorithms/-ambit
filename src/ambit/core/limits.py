"""File size limit and binary-file detection helpers."""

from __future__ import annotations

from pathlib import Path

DEFAULT_MAX_FILE_BYTES = 1_048_576  # 1 MiB


def is_within_size_limit(path: Path, max_bytes: int = DEFAULT_MAX_FILE_BYTES) -> bool:
    """Return True if ``path`` size is at or below ``max_bytes``."""
    try:
        return path.stat().st_size <= max_bytes
    except OSError:
        return False


def is_binary_file(path: Path, sample_bytes: int = 8192) -> bool:
    """Return True if the leading bytes of ``path`` contain NUL bytes."""
    try:
        with path.open("rb") as handle:
            chunk = handle.read(sample_bytes)
    except OSError:
        return True
    return b"\x00" in chunk


def check_file_readable(
    path: Path,
    max_bytes: int = DEFAULT_MAX_FILE_BYTES,
) -> tuple[bool, str | None]:
    """Check whether ``path`` is within size limits and non-binary."""
    if not is_within_size_limit(path, max_bytes=max_bytes):
        return False, "too_large"
    if is_binary_file(path):
        return False, "binary"
    return True, None
