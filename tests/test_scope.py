"""Unit tests for scope confinement and the credential-location denylist."""

from __future__ import annotations

from pathlib import Path

import pytest

from ambit.core import (
    ScopeViolationError,
    ensure_within_root,
    is_credential_location,
    validate_scan_root,
)


def test_validate_scan_root_refuses_home_root_and_system_dirs() -> None:
    """Verify filesystem roots, home directory, and system folders are refused."""
    with pytest.raises(ScopeViolationError):
        validate_scan_root(Path("/"))

    with pytest.raises(ScopeViolationError):
        validate_scan_root(Path.home())

    if Path("/etc").exists():
        with pytest.raises(ScopeViolationError):
            validate_scan_root(Path("/etc"))


def test_validate_scan_root_refuses_credential_locations(tmp_path: Path) -> None:
    """Verify fake credential and browser directories are refused."""
    for name in (".ssh", ".aws", ".gnupg", ".kube"):
        fake_cred = tmp_path / name
        fake_cred.mkdir()
        assert is_credential_location(fake_cred)
        with pytest.raises(ScopeViolationError):
            validate_scan_root(fake_cred)

    chrome_dir = tmp_path / "Google" / "Chrome" / "Default"
    chrome_dir.mkdir(parents=True)
    assert is_credential_location(chrome_dir)


def test_ensure_within_root_blocks_escapes(tmp_path: Path) -> None:
    """Verify paths escaping the project root are rejected."""
    project = tmp_path / "fake_project"
    project.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("x", encoding="utf-8")

    inside = project / "app.py"
    inside.write_text("x = 1\n", encoding="utf-8")

    assert ensure_within_root(project, inside) == inside.resolve()
    with pytest.raises(ScopeViolationError):
        ensure_within_root(project, outside)
