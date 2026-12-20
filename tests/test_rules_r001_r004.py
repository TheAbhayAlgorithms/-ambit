"""Unit tests for reconciliation rules R001 through R004."""

from __future__ import annotations

from ambit.analysis.rules_basic import (
    check_r001_used_not_declared,
    check_r002_declared_not_used,
    check_r003_undocumented,
    check_r004_example_missing_from_env,
)
from ambit.core import Severity, VariableDeclaration, VariableUse


def test_r001_to_r004_reconciliation() -> None:
    """Verify R001, R002, R003, and R004 detect expected gaps."""
    uses = (
        VariableUse(
            name="DATABASE_URL",
            file_path="db.py",
            line_number=5,
            access_style="os.environ[]",
            has_default=False,
        ),
        VariableUse(
            name="ACTIVE_KEY",
            file_path="app.py",
            line_number=2,
            access_style="os.getenv",
            has_default=True,
        ),
    )
    decls = (
        VariableDeclaration(
            name="ACTIVE_KEY",
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
        ),
        VariableDeclaration(
            name="UNUSED_KEY",
            source_kind="dotenv",
            file_path=".env",
            line_number=2,
        ),
        VariableDeclaration(
            name="EXAMPLE_ONLY",
            source_kind="dotenv_example",
            file_path=".env.example",
            line_number=1,
        ),
    )

    r001 = check_r001_used_not_declared(uses, decls)
    assert [f.variable_name for f in r001] == ["DATABASE_URL"]
    assert r001[0].severity == Severity.ERROR

    r002 = check_r002_declared_not_used(uses, decls)
    assert {f.variable_name for f in r002} == {"UNUSED_KEY", "EXAMPLE_ONLY"}

    r003 = check_r003_undocumented(decls)
    assert {f.variable_name for f in r003} == {"ACTIVE_KEY", "UNUSED_KEY"}

    r004 = check_r004_example_missing_from_env(decls)
    assert [f.variable_name for f in r004] == ["EXAMPLE_ONLY"]


def test_dynamic_accesses_do_not_trigger_false_r001() -> None:
    """Verify dynamic placeholder uses (<dynamic>) are excluded from R001."""
    dyn_uses = (
        VariableUse(
            name="<dynamic>",
            file_path="dyn.py",
            line_number=3,
            access_style="os.getenv",
            is_dynamic=True,
            confidence=0.3,
        ),
    )
    assert check_r001_used_not_declared(dyn_uses, ()) == ()
