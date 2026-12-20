"""Unit tests for the Kotlin environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.kotlin import KotlinDetector


def _make_kt_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "App.kt"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="App.kt",
        kind=FileKind.SOURCE,
        language="kotlin",
        size_bytes=target.stat().st_size,
    )


def test_kotlin_detector_getenv_and_elvis_default(tmp_path: Path) -> None:
    """Verify KotlinDetector detects System.getenv and Elvis ?: defaults."""
    code = (
        "fun main() {\n"
        '  val db = System.getenv("DATABASE_URL")\n'
        '  val port = System.getenv("PORT") ?: "8080"\n'
        "}\n"
    )
    uses = KotlinDetector().detect(_make_kt_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "PORT"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["PORT"].has_default is True


def test_kotlin_detector_spring_and_dynamic(tmp_path: Path) -> None:
    """Verify Kotlin Spring @Value placeholders and dynamic System.getenv."""
    code = (
        "class Config {\n"
        '  @Value("${API_SECRET}")\n'
        '  var secret: String = ""\n'
        "  fun read(k: String): String? = System.getenv(k)\n"
        "}\n"
    )
    uses = KotlinDetector().detect(_make_kt_file(tmp_path, code), AmbitConfig())
    literals = [u for u in uses if not u.is_dynamic]
    dynamics = [u for u in uses if u.is_dynamic]

    assert [u.name for u in literals] == ["API_SECRET"]
    assert len(dynamics) == 1
    assert dynamics[0].confidence < 0.5
