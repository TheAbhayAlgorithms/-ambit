"""Symlink safety checks preventing escapes outside the project root."""

from __future__ import annotations

from pathlib import Path

from ambit.core.scope import ScopeViolationError, ensure_within_root


def is_safe_path(
    root: Path,
    candidate: Path,
    *,
    follow_symlinks: bool = False,
) -> bool:
    """Return True if ``candidate`` is safe to traverse or read within ``root``.

    Symlinks that point outside ``root``, point to credential locations, or
    form loops always return False. When ``follow_symlinks`` is False, all
    symlinks are skipped.
    """
    if candidate.is_symlink():
        if not follow_symlinks:
            return False
        try:
            resolved = candidate.resolve(strict=True)
            ensure_within_root(root, resolved)
        except (OSError, ScopeViolationError):
            return False
        return True

    try:
        ensure_within_root(root, candidate)
    except (OSError, ScopeViolationError):
        return False
    return True
