"""Unit tests for the TypeScript and TSX environment variable detector."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors.typescript import TypeScriptDetector


def _make_ts_file(tmp_path: Path, name: str, code: str) -> ScannedFile:
    target = tmp_path / name
    target.write_text(code, encoding="utf-8")
    return ScannedFile(
        path=target,
        relative_path=name,
        kind=FileKind.SOURCE,
        language="typescript",
        size_bytes=target.stat().st_size,
    )


def test_ts_detector_process_env_and_casts(tmp_path: Path) -> None:
    """Verify TypeScriptDetector handles process.env, non-null, and casts."""
    code = (
        "const db: string = process.env.DATABASE_URL!;\n"
        "const port = (process.env.PORT as string) ?? '3000';\n"
        "const api = import.meta.env.VITE_API;\n"
    )
    uses = TypeScriptDetector().detect(_make_ts_file(tmp_path, "config.ts", code), AmbitConfig())
    by_name = {u.name: u for u in uses}

    assert set(by_name) == {"DATABASE_URL", "PORT", "VITE_API"}
    assert by_name["DATABASE_URL"].has_default is False
    assert by_name["PORT"].has_default is True
    assert by_name["VITE_API"].has_default is False


def test_tsx_detector_reads_env_inside_jsx(tmp_path: Path) -> None:
    """Verify TypeScriptDetector parses .tsx files using the TSX grammar."""
    code = (
        "export function Banner() {\n"
        "  const title = process.env.NEXT_PUBLIC_TITLE || 'Ambit';\n"
        "  return <h1>{title}</h1>;\n"
        "}\n"
    )
    uses = TypeScriptDetector().detect(_make_ts_file(tmp_path, "Banner.tsx", code), AmbitConfig())
    assert len(uses) == 1
    assert uses[0].name == "NEXT_PUBLIC_TITLE"
    assert uses[0].has_default is True
