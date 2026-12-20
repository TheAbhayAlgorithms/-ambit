"""Unit tests for the Java environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.java import JavaDetector


def _make_java_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "App.java"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="App.java",
        kind=FileKind.SOURCE,
        language="java",
        size_bytes=target.stat().st_size,
    )


def test_java_detector_system_getenv_and_dynamic(tmp_path: Path) -> None:
    """Verify JavaDetector detects literal and dynamic System.getenv calls."""
    code = (
        "public class App {\n"
        "  void run(String key) {\n"
        '    String db = System.getenv("DATABASE_URL");\n'
        "    String dyn = System.getenv(key);\n"
        "  }\n"
        "}\n"
    )
    uses = JavaDetector().detect(_make_java_file(tmp_path, code), AmbitConfig())
    literals = [u for u in uses if not u.is_dynamic]
    dynamics = [u for u in uses if u.is_dynamic]

    assert [u.name for u in literals] == ["DATABASE_URL"]
    assert literals[0].has_default is False
    assert len(dynamics) == 1
    assert dynamics[0].confidence < 0.5
