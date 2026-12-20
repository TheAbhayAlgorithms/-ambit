"""Unit tests for the PHP environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.php import PhpDetector


def _make_php_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "config.php"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="config.php",
        kind=FileKind.SOURCE,
        language="php",
        size_bytes=target.stat().st_size,
    )


def test_php_detector_getenv_and_superglobal(tmp_path: Path) -> None:
    """Verify PhpDetector detects getenv() and $_ENV[] reads."""
    code = (
        "<?php\n"
        "$db = getenv('DATABASE_URL');\n"
        "$port = $_ENV['PORT'] ?? '8080';\n"
    )
    uses = PhpDetector().detect(_make_php_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "PORT"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["PORT"].has_default is True
