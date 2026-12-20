"""Unit tests for the Markdown docs table declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.sources.docs_table import DocsTableSource


def test_docs_table_source_extracts_documented_variables(tmp_path: Path) -> None:
    """Verify DocsTableSource extracts documented env names from Markdown tables."""
    readme = tmp_path / "README.md"
    readme.write_text(
        "# Config\n\n"
        "| Variable | Description | Default |\n"
        "| --- | --- | --- |\n"
        "| `DATABASE_URL` | Postgres DSN | none |\n"
        "| PORT | Listen port | 8080 |\n"
        "| not_an_env | Ignored lowercase | - |\n",
        encoding="utf-8",
    )

    decls = DocsTableSource().extract(
        ScannedFile(path=readme, relative_path="README.md", kind=FileKind.DOCS),
        AmbitConfig(),
    )
    assert [d.name for d in decls] == ["DATABASE_URL", "PORT"]
    assert all(d.source_kind == "docs_table" for d in decls)
