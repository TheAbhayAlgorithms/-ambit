"""Unit tests for the Ruby environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.ruby import RubyDetector


def _make_rb_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "app.rb"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="app.rb",
        kind=FileKind.SOURCE,
        language="ruby",
        size_bytes=target.stat().st_size,
    )


def test_ruby_detector_env_subscript_and_fetch(tmp_path: Path) -> None:
    """Verify RubyDetector detects ENV[] and ENV.fetch with default flags."""
    code = (
        'db = ENV["DATABASE_URL"]\n'
        'port = ENV.fetch("PORT", "3000")\n'
        'token = ENV.fetch("SECRET_TOKEN")\n'
    )
    uses = RubyDetector().detect(_make_rb_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "PORT", "SECRET_TOKEN"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["PORT"].has_default is True
    assert by_name["SECRET_TOKEN"].has_default is False
