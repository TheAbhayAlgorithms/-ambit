"""Tests for Windows path normalization and drive/system root refusal."""

from __future__ import annotations

from pathlib import PureWindowsPath

from ambit.core.file_model import classify_file_kind
from ambit.core.scope import is_windows_system_or_root


def test_windows_system_and_drive_roots_are_flagged() -> None:
    """Verify Windows drive roots and system folders are rejected."""
    assert is_windows_system_or_root("C:") is True
    assert is_windows_system_or_root("C:\\Windows\\System32") is True
    assert is_windows_system_or_root("C:/Program Files/App") is True
    assert is_windows_system_or_root("D:\\Users\\dev\\project") is False


def test_classify_file_kind_handles_windows_style_paths() -> None:
    """Verify classify_file_kind works on PureWindowsPath inputs."""
    wf = PureWindowsPath(".github\\workflows\\ci.yml")
    assert ".github/workflows/" in wf.as_posix()
    k8s = PureWindowsPath("k8s\\deployment.yaml")
    assert classify_file_kind(k8s).value == "kubernetes"  # type: ignore[arg-type]
