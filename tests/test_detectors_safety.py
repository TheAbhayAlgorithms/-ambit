"""Safety tests for detector file size limits and fallback invocation."""

from __future__ import annotations

from pathlib import Path

import pytest

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors import PythonDetector


def test_detector_skips_oversized_file(tmp_path: Path) -> None:
    """Verify detectors return empty tuple when file exceeds max_file_bytes."""
    target = tmp_path / "big.py"
    target.write_text('import os\nx = os.getenv("BIG_KEY")\n' * 20, encoding="utf-8")
    scanned = ScannedFile(
        path=target,
        relative_path="big.py",
        kind=FileKind.SOURCE,
        language="python",
        size_bytes=target.stat().st_size,
    )
    uses = PythonDetector().detect(scanned, AmbitConfig(max_file_bytes=50))
    assert uses == ()


def test_detector_falls_back_when_grammar_missing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify detector uses literal fallback when create_parser returns None."""
    target = tmp_path / "app.py"
    target.write_text('import os\nx = os.getenv("FALLBACK_KEY")\n', encoding="utf-8")
    scanned = ScannedFile(
        path=target,
        relative_path="app.py",
        kind=FileKind.SOURCE,
        language="python",
        size_bytes=target.stat().st_size,
    )
    monkeypatch.setattr("ambit.detectors.python.create_parser", lambda _name: None)
    uses = PythonDetector().detect(scanned, AmbitConfig())
    assert len(uses) == 1
    assert uses[0].name == "FALLBACK_KEY"
    assert uses[0].access_style.startswith("fallback:")
