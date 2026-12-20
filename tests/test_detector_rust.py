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
