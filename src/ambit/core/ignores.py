"""Ignore-rule matching using pathspec and default vendor exclusions."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pathspec

DEFAULT_IGNORE_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        ".venv",
        "venv",
        "__pycache__",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
        "dist",
        "build",
    }
)


class IgnoreMatcher:
    """Matches project-relative paths against .gitignore and custom rules."""

    def __init__(
        self,
        gitignore_lines: Iterable[str] = (),
        extra_patterns: Iterable[str] = (),
    ) -> None:
        """Initialize the ignore matcher from gitignore and config patterns."""
        self._gitignore_spec = pathspec.PathSpec.from_lines(
            "gitwildmatch", list(gitignore_lines)
        )
        self._extra_spec = pathspec.PathSpec.from_lines(
            "gitwildmatch", list(extra_patterns)
        )

    @classmethod
    def from_root(
        cls,
        root: Path,
        extra_patterns: Iterable[str] = (),
    ) -> IgnoreMatcher:
        """Load ``.gitignore`` from ``root`` if present and combine with extras."""
        gitignore_path = root / ".gitignore"
        lines: list[str] = []
        if gitignore_path.is_file() and not gitignore_path.is_symlink():
            lines = gitignore_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        return cls(gitignore_lines=lines, extra_patterns=extra_patterns)

    def matches_gitignore(self, relative_posix: str) -> bool:
        """Return True if ``relative_posix`` is matched by ``.gitignore``."""
        return self._gitignore_spec.match_file(relative_posix)

    def should_skip_dir(self, dir_name: str, relative_posix: str) -> bool:
        """Return True if a directory should not be traversed."""
        if dir_name in DEFAULT_IGNORE_DIRS:
            return True
        target = relative_posix.rstrip("/") + "/"
        return self._gitignore_spec.match_file(target) or self._extra_spec.match_file(target)

    def should_skip_file(self, relative_posix: str, *, keep_env_files: bool = True) -> bool:
        """Return True if a file should be excluded from scanning."""
        if self._extra_spec.match_file(relative_posix):
            return True
        if keep_env_files and Path(relative_posix).name.startswith(".env"):
            return False
        return self._gitignore_spec.match_file(relative_posix)
