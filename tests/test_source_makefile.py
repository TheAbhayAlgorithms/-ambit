"""Unit tests for the Makefile declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.makefile import MakefileSource


def test_makefile_source_extracts_assignments_without_values(tmp_path: Path) -> None:
    """Verify MakefileSource extracts assignments and drops secret values."""
    mf = tmp_path / "Makefile"
    mf.write_text(
        "SHELL := /bin/bash\n"
        "APP_PORT ?= 8080\n"
        "export API_TOKEN := CANARY_MAKE_9f3a\n"
        "test:\n"
        "\tpytest\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        decls = MakefileSource().extract(
            ScannedFile(path=mf, relative_path="Makefile", kind=FileKind.MAKEFILE),
            AmbitConfig(),
        )
        assert [d.name for d in decls] == ["APP_PORT", "API_TOKEN"]
        assert "CANARY_MAKE_9f3a" not in repr(decls)
    finally:
        output_guard.clear()
