"""Unit tests for write_generated_file safety rules."""

from __future__ import annotations

from pathlib import Path

import pytest

from ambit.generate.models import GeneratedFile
from ambit.generate.writer import write_generated_file
from ambit.privacy import UnsafeTargetError, is_owner_only


def test_write_generated_file_defaults_to_dry_run_and_enforces_safe_paths(tmp_path: Path) -> None:
    """Verify dry-run default, 0600 new-file write, and refusal of .env/.git/existing."""
    gen = GeneratedFile(
        target_hint=".env.example",
        rendered_text="PORT=8080\n",
        variable_count=1,
    )

    # Dry-run writes nothing
    assert write_generated_file(gen, output_path=None) is False
    assert not (tmp_path / ".env.example").exists()

    # Refuses .env, .env.local, .git/*
    with pytest.raises(UnsafeTargetError):
        write_generated_file(gen, output_path=tmp_path / ".env")
    with pytest.raises(UnsafeTargetError):
        write_generated_file(gen, output_path=tmp_path / ".env.local")
    with pytest.raises(UnsafeTargetError):
        write_generated_file(gen, output_path=tmp_path / ".git" / "out.txt")

    # Writes new path with 0600 permissions
    out = tmp_path / ".env.example"
    assert write_generated_file(gen, output_path=out) is True
    assert out.read_text(encoding="utf-8") == "PORT=8080\n"
    assert is_owner_only(out)

    # Never overwrites existing file
    with pytest.raises(UnsafeTargetError):
        write_generated_file(gen, output_path=out)
