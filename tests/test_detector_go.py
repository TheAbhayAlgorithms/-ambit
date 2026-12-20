"""Unit tests for the Go environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.go import GoDetector


def _make_go_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "main.go"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="main.go",
        kind=FileKind.SOURCE,
        language="go",
        size_bytes=target.stat().st_size,
    )


def test_go_detector_getenv_and_lookupenv(tmp_path: Path) -> None:
    """Verify GoDetector detects os.Getenv and os.LookupEnv."""
    code = (
        "package main\n"
        'import "os"\n'
        "func main() {\n"
        '  db := os.Getenv("DATABASE_URL")\n'
        '  port, ok := os.LookupEnv("PORT")\n'
        "  _, _ = db, port\n"
        "  _ = ok\n"
        "}\n"
    )
    uses = GoDetector().detect(_make_go_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "PORT"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["PORT"].has_default is True


def test_go_detector_struct_tags_and_dynamic_keys(tmp_path: Path) -> None:
    """Verify Go struct tags and dynamic os.Getenv calls are detected."""
    code = (
        "package main\n"
        'import "os"\n'
        "type Config struct {\n"
        '  Token string `env:"API_TOKEN"`\n'
        '  Port  string `env:"APP_PORT" envDefault:"8080"`\n'
        "}\n"
        "func getDyn(k string) string { return os.Getenv(k) }\n"
    )
    uses = GoDetector().detect(_make_go_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses if not u.is_dynamic}
    assert set(by_name) == {"API_TOKEN", "APP_PORT"}
    assert by_name["API_TOKEN"].has_default is False
    assert by_name["APP_PORT"].has_default is True

    dynamics = [u for u in uses if u.is_dynamic]
    assert len(dynamics) == 1
    assert dynamics[0].confidence < 0.5
