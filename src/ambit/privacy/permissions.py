"""Owner-only file permission and safe new-file creation helpers."""

from __future__ import annotations

import os
import stat
from pathlib import Path

OWNER_ONLY_FILE_MODE = 0o600


class UnsafeTargetError(ValueError):
    """Raised when a target output path violates Ambit safety rules."""


def validate_safe_output_path(path: Path) -> None:
    """Refuse existing files, ``.env`` targets, and paths inside ``.git``."""
    name = path.name
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        raise UnsafeTargetError("Refusing to write to a .env target.")
    if ".git" in path.parts:
        raise UnsafeTargetError("Refusing to write inside a .git directory.")
    if path.exists() or path.is_symlink():
        raise UnsafeTargetError("Refusing to overwrite an existing path.")


def enforce_owner_only(path: Path) -> None:
    """Set POSIX permissions on ``path`` to owner read/write only (0600)."""
    os.chmod(path, OWNER_ONLY_FILE_MODE)


def is_owner_only(path: Path) -> bool:
    """Return True if ``path`` has no group or world permission bits."""
    mode = stat.S_IMODE(path.stat().st_mode)
    return (mode & (stat.S_IRWXG | stat.S_IRWXO)) == 0


def write_owner_only_new(path: Path, content: str) -> None:
    """Write ``content`` to a brand new file with 0600 permissions."""
    validate_safe_output_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, OWNER_ONLY_FILE_MODE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
    finally:
        enforce_owner_only(path)
