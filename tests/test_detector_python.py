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


def test_python_detector_dynamic_keys_and_helpers(tmp_path: Path) -> None:
    """Verify dynamic keys are low-confidence and config helpers are detected."""
    code = (
        "import os\n"
        "key = 'DYNAMIC_NAME'\n"
        "val1 = os.environ[key]\n"
        "val2 = os.getenv(f'PREFIX_{key}')\n"
        'debug = config("DEBUG", default=False)\n'
        'redis_url = env.str("REDIS_URL")\n'
    )
    uses = PythonDetector().detect(_make_py_file(tmp_path, code), AmbitConfig())
    dynamics = [u for u in uses if u.is_dynamic]
    assert len(dynamics) == 2
    assert all(u.confidence < 0.5 for u in dynamics)

    by_name = {u.name: u for u in uses if not u.is_dynamic}
    assert set(by_name) == {"DEBUG", "REDIS_URL"}
    assert by_name["DEBUG"].has_default is True
    assert by_name["REDIS_URL"].has_default is False
