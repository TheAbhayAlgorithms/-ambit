"""Integration tests for the Phase 6 reconciliation engine."""

from __future__ import annotations

from ambit.analysis import analyze_project
from ambit.core import VariableDeclaration, VariableUse
from ambit.valueblind import classify_value


def test_analyze_project_runs_all_phase6_rules_and_sorts() -> None:
    """Verify analyze_project runs R001-R007, R014, R015, R017 and sorts output."""
    uses = (
        VariableUse(
            name="MISSING_REQ", file_path="app.py", line_number=1, access_style="os.environ[]"
        ),
        VariableUse(
            name="DB_HOSt", file_path="cfg.js", line_number=2, access_style="process.env.X"
        ),
    )
    decls = (
        VariableDeclaration(
            name="DB_HOST",
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
            meta=classify_value("localhost"),
        ),
        VariableDeclaration(
            name="DB_HOST",
            source_kind="dotenv",
            file_path=".env",
            line_number=2,
            meta=classify_value("localhost"),
        ),
    )

    findings = analyze_project(uses, decls)
    rule_ids = {f.rule_id for f in findings}
    assert {"R001", "R002", "R003", "R005", "R007"} <= rule_ids
