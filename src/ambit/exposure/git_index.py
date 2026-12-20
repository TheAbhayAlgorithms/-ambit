"""Safe git index file lister (never uses shell=True or reads git objects)."""

from __future__ import annotations

import subprocess
from pathlib import Path


def list_git_tracked_files(root: Path, *, timeout_seconds: float = 5.0) -> frozenset[str]:
    """Return tracked relative POSIX paths from the git index via ``git ls-files``."""
    if not (root / ".git").exists():
        return frozenset()
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            capture_output=True,
            check=False,
            shell=False,
            timeout=timeout_seconds,
        )
    except (OSError, subprocess.SubprocessError):
        return frozenset()
    if proc.returncode != 0:
        return frozenset()
    raw = proc.stdout.decode("utf-8", errors="ignore")
    return frozenset(entry for entry in raw.split("\x00") if entry)
