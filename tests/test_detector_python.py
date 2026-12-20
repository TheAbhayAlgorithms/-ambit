"""Unit tests for the Python environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.python import PythonDetector


def _make_py_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "sample.py"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="sample.py",
        kind=FileKind.SOURCE,
        language="python",
        size_bytes=target.stat().st_size,
    )


def test_python_detector_literal_reads_and_defaults(tmp_path: Path) -> None:
    """Verify PythonDetector finds literal reads and records has_default only."""
    code = (
        "import os\n"
        'db = os.environ["DATABASE_URL"]\n'
        'port = os.getenv("PORT", "8000")\n'
        'host = os.environ.get("HOST")\n'
        'mode = os.environ.setdefault("MODE", "dev")\n'
    )
    uses = PythonDetector().detect(_make_py_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "PORT", "HOST", "MODE"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["PORT"].has_default is True
    assert by_name["HOST"].has_default is False
    assert by_name["MODE"].has_default is True
