"""Safe, scope-confined project file walker."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile, classify_file_kind, classify_language
from ambit.core.ignores import IgnoreMatcher
from ambit.core.limits import check_file_readable
from ambit.core.scope import is_credential_location, validate_scan_root
from ambit.core.symlinks import is_safe_path


@dataclass(frozen=True)
class WalkResult:
    """Summary of files discovered and skipped during a project walk."""

    root: Path
    files: tuple[ScannedFile, ...]
    skipped_count: int


def walk_project(root: Path, config: AmbitConfig | None = None) -> WalkResult:
    """Walk ``root`` safely, enforcing scope, symlinks, ignores, and size limits."""
    cfg = config if config is not None else AmbitConfig()
    resolved_root = validate_scan_root(root)
    matcher = IgnoreMatcher.from_root(resolved_root, extra_patterns=cfg.ignore_patterns)

    discovered: list[ScannedFile] = []
    skipped = 0

    for current_dir, dirnames, filenames in os.walk(
        resolved_root,
        topdown=True,
        followlinks=False,
    ):
        dir_path = Path(current_dir)
        kept_dirs: list[str] = []
        for dname in sorted(dirnames):
            candidate_dir = dir_path / dname
            rel_dir = candidate_dir.relative_to(resolved_root).as_posix()
            if (
                is_credential_location(candidate_dir)
                or not is_safe_path(
                    resolved_root, candidate_dir, follow_symlinks=cfg.follow_symlinks
                )
                or matcher.should_skip_dir(dname, rel_dir)
            ):
                skipped += 1
                continue
            kept_dirs.append(dname)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            candidate_file = dir_path / fname
            rel_path = candidate_file.relative_to(resolved_root)
            rel_posix = rel_path.as_posix()

            if (
                is_credential_location(candidate_file)
                or not is_safe_path(
                    resolved_root, candidate_file, follow_symlinks=cfg.follow_symlinks
                )
                or matcher.should_skip_file(rel_posix)
            ):
                skipped += 1
                continue

            readable, _reason = check_file_readable(candidate_file, max_bytes=cfg.max_file_bytes)
            if not readable:
                skipped += 1
                continue

            discovered.append(
                ScannedFile(
                    path=candidate_file,
                    relative_path=rel_posix,
                    kind=classify_file_kind(rel_path),
                    language=classify_language(rel_path),
                    size_bytes=candidate_file.stat().st_size,
                )
            )

    return WalkResult(root=resolved_root, files=tuple(discovered), skipped_count=skipped)
