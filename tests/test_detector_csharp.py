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


def test_csharp_detector_coalescing_and_dynamic(tmp_path: Path) -> None:
    """Verify C# ?? defaults and dynamic Environment.GetEnvironmentVariable calls."""
    code = (
        "using System;\n"
        "class Program {\n"
        "  static void Read(string k) {\n"
        '    var port = Environment.GetEnvironmentVariable("PORT") ?? "5000";\n'
        "    var dyn = Environment.GetEnvironmentVariable(k);\n"
        "  }\n"
        "}\n"
    )
    uses = CSharpDetector().detect(_make_cs_file(tmp_path, code), AmbitConfig())
    literals = [u for u in uses if not u.is_dynamic]
    dynamics = [u for u in uses if u.is_dynamic]

    assert [u.name for u in literals] == ["PORT"]
    assert literals[0].has_default is True
    assert len(dynamics) == 1
    assert dynamics[0].confidence < 0.5
