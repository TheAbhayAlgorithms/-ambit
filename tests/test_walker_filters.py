"""Unit tests for symlink safety, ignore rules, and file size/binary limits."""

from __future__ import annotations

from pathlib import Path

from ambit.core import IgnoreMatcher, check_file_readable, is_safe_path


def test_is_safe_path_rejects_escaping_symlinks(tmp_path: Path) -> None:
    """Verify symlinks pointing outside the project root are always rejected."""
    project = tmp_path / "project"
    project.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("CANARY_OUTSIDE", encoding="utf-8")

    escape_link = project / "escape.txt"
    escape_link.symlink_to(outside)

    internal = project / "local.py"
    internal.write_text("x = 1\n", encoding="utf-8")
    internal_link = project / "local_link.py"
    internal_link.symlink_to(internal)

    assert is_safe_path(project, internal, follow_symlinks=False) is True
    assert is_safe_path(project, escape_link, follow_symlinks=False) is False
    assert is_safe_path(project, escape_link, follow_symlinks=True) is False
    assert is_safe_path(project, internal_link, follow_symlinks=False) is False
    assert is_safe_path(project, internal_link, follow_symlinks=True) is True


def test_ignore_matcher_respects_gitignore_and_keeps_env_files(tmp_path: Path) -> None:
    """Verify IgnoreMatcher skips ignored files while retaining .env declarations."""
    (tmp_path / ".gitignore").write_text("*.log\nbuild/\n.env\n", encoding="utf-8")
    matcher = IgnoreMatcher.from_root(tmp_path, extra_patterns=("*.tmp",))

    assert matcher.should_skip_dir("node_modules", "node_modules") is True
    assert matcher.should_skip_dir("build", "build") is True
    assert matcher.should_skip_file("app.log") is True
    assert matcher.should_skip_file("scratch.tmp") is True
    assert matcher.should_skip_file(".env", keep_env_files=True) is False
    assert matcher.matches_gitignore(".env") is True


def test_check_file_readable_enforces_size_and_binary_checks(tmp_path: Path) -> None:
    """Verify oversized and binary files are rejected."""
    small = tmp_path / "small.py"
    small.write_text("print('ok')\n", encoding="utf-8")
    assert check_file_readable(small, max_bytes=1024) == (True, None)

    large = tmp_path / "large.py"
    large.write_text("x" * 200, encoding="utf-8")
    assert check_file_readable(large, max_bytes=100) == (False, "too_large")

    binary = tmp_path / "image.bin"
    binary.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00")
    assert check_file_readable(binary, max_bytes=1024) == (False, "binary")
