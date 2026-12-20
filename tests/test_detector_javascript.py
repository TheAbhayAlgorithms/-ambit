"""Unit tests for the JavaScript environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.javascript import JavaScriptDetector


def _make_js_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "app.js"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="app.js",
        kind=FileKind.SOURCE,
        language="javascript",
        size_bytes=target.stat().st_size,
    )


def test_js_detector_process_env_and_destructuring(tmp_path: Path) -> None:
    """Verify process.env member, bracket, and destructuring reads."""
    code = (
        "const db = process.env.DATABASE_URL;\n"
        "const port = process.env['PORT'] || '3000';\n"
        "const { HOST, DEBUG = 'false' } = process.env;\n"
    )
    uses = JavaScriptDetector().detect(_make_js_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "PORT", "HOST", "DEBUG"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["PORT"].has_default is True
    assert by_name["HOST"].has_default is False
    assert by_name["DEBUG"].has_default is True
