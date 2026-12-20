"""Unit tests for the DotenvSource declaration parser."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.dotenv import DotenvSource


def test_dotenv_source_extracts_keys_and_distinguishes_examples(tmp_path: Path) -> None:
    """Verify DotenvSource uses key-only tokenizer and tags example files."""
    env_file = tmp_path / ".env"
    env_file.write_text("API_KEY=CANARY_DOTENV_9f3a\nPORT=8080\n", encoding="utf-8")

    ex_file = tmp_path / ".env.example"
    ex_file.write_text("API_KEY=your_api_key_here\n", encoding="utf-8")

    output_guard.clear()
    try:
        src = DotenvSource()
        env_decls = src.extract(
            ScannedFile(path=env_file, relative_path=".env", kind=FileKind.DOTENV),
            AmbitConfig(),
        )
        ex_decls = src.extract(
            ScannedFile(path=ex_file, relative_path=".env.example", kind=FileKind.DOTENV),
            AmbitConfig(),
        )

        assert [d.name for d in env_decls] == ["API_KEY", "PORT"]
        assert all(d.source_kind == "dotenv" for d in env_decls)
        assert [d.name for d in ex_decls] == ["API_KEY"]
        assert ex_decls[0].source_kind == "dotenv_example"
        assert "CANARY_DOTENV_9f3a" not in repr(env_decls)
    finally:
        output_guard.clear()
