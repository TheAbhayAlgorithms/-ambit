"""Unit tests for the Shell/Bash environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.shell import ShellDetector


def _make_sh_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "run.sh"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="run.sh",
        kind=FileKind.SOURCE,
        language="shell",
        size_bytes=target.stat().st_size,
    )


def test_shell_detector_env_refs_and_defaults(tmp_path: Path) -> None:
    """Verify ShellDetector detects $VAR and ${VAR:-default} references."""
    code = (
        "#!/usr/bin/env bash\n"
        'echo "$API_TOKEN"\n'
        'PORT="${APP_PORT:-8080}"\n'
    )
    uses = ShellDetector().detect(_make_sh_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"API_TOKEN", "APP_PORT"}
    assert by_name["API_TOKEN"].has_default is False
    assert by_name["APP_PORT"].has_default is True


def test_shell_detector_ignores_local_vars_and_builtins(tmp_path: Path) -> None:
    """Verify locally assigned variables and $HOME/$PATH are not reported."""
    code = (
        "#!/usr/bin/env bash\n"
        "local_dir=/tmp/work\n"
        'echo "$local_dir" "$HOME" "$EXTERNAL_KEY"\n'
    )
    uses = ShellDetector().detect(_make_sh_file(tmp_path, code), AmbitConfig())
    assert [u.name for u in uses] == ["EXTERNAL_KEY"]
