"""Unit tests for R005 (duplicate keys) and R006 (naming convention)."""

from __future__ import annotations

from ambit.analysis.rules_quality import (
    check_r005_duplicate_keys,
    check_r006_naming_convention,
)
from ambit.core import VariableDeclaration


def test_r005_and_r006_quality_checks() -> None:
    """Verify R005 detects duplicates and R006 flags non-UPPER_SNAKE_CASE names."""
    decls = (
        VariableDeclaration(name="API_KEY", source_kind="dotenv", file_path=".env", line_number=1),
        VariableDeclaration(name="API_KEY", source_kind="dotenv", file_path=".env", line_number=4),
        VariableDeclaration(name="badName", source_kind="dotenv", file_path=".env", line_number=5),
    )
    r005 = check_r005_duplicate_keys(decls)
    assert len(r005) == 1
    assert r005[0].variable_name == "API_KEY"
    assert r005[0].line_number == 4

    r006 = check_r006_naming_convention(decls)
    assert len(r006) == 1
    assert r006[0].variable_name == "badName"
