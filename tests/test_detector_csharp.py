"""Unit tests for the C# environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.csharp import CSharpDetector


def _make_cs_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "Program.cs"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="Program.cs",
        kind=FileKind.SOURCE,
        language="csharp",
        size_bytes=target.stat().st_size,
    )


def test_csharp_detector_get_environment_variable(tmp_path: Path) -> None:
    """Verify CSharpDetector detects Environment.GetEnvironmentVariable."""
    code = (
        "using System;\n"
        "class Program {\n"
        "  static void Main() {\n"
        '    var db = Environment.GetEnvironmentVariable("DATABASE_URL");\n'
        '    var host = System.Environment.GetEnvironmentVariable("HOST");\n'
        "  }\n"
        "}\n"
    )
    uses = CSharpDetector().detect(_make_cs_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "HOST"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["HOST"].has_default is False
