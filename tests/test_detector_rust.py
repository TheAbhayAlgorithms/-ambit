"""Unit tests for the Rust environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.rust import RustDetector


def _make_rs_file(tmp_path: Path, code: str) -> ScannedFile:
    target = tmp_path / "main.rs"
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path="main.rs",
        kind=FileKind.SOURCE,
        language="rust",
        size_bytes=target.stat().st_size,
    )


def test_rust_detector_var_and_macros(tmp_path: Path) -> None:
    """Verify RustDetector detects std::env::var, env!, and option_env!."""
    code = (
        "fn main() {\n"
        '  let db = std::env::var("DATABASE_URL").unwrap();\n'
        '  let ver = env!("APP_VERSION");\n'
        '  let opt = option_env!("OPTIONAL_TAG");\n'
        "}\n"
    )
    uses = RustDetector().detect(_make_rs_file(tmp_path, code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "APP_VERSION", "OPTIONAL_TAG"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["APP_VERSION"].has_default is False
    assert by_name["OPTIONAL_TAG"].has_default is True


def test_rust_detector_unwrap_or_and_dynamic(tmp_path: Path) -> None:
    """Verify unwrap_or defaults and dynamic std::env::var keys."""
    code = (
        "fn read(k: &str) {\n"
        '  let port = std::env::var("PORT").unwrap_or("8080".to_string());\n'
        "  let dyn_val = std::env::var(k);\n"
        "}\n"
    )
    uses = RustDetector().detect(_make_rs_file(tmp_path, code), AmbitConfig())
    literals = [u for u in uses if not u.is_dynamic]
    dynamics = [u for u in uses if u.is_dynamic]

    assert [u.name for u in literals] == ["PORT"]
    assert literals[0].has_default is True
    assert len(dynamics) == 1
    assert dynamics[0].confidence < 0.5
