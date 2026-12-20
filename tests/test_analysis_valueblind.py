"""Value-blind tests for Phase 6 analysis findings and rule outputs."""

from __future__ import annotations

from ambit.analysis import analyze_project
from ambit.core import VariableDeclaration, VariableUse
from ambit.valueblind import classify_value


def test_findings_never_contain_raw_values_or_excerpts() -> None:
    """Verify Finding messages and suggestions never include raw env values."""
    canary = "CANARY_ANALYSIS_9f3a"
    uses = (
        VariableUse(
            name="EMPTY_REQ", file_path="app.py", line_number=1, access_style="os.environ[]"
        ),
    )
    decls = (
        VariableDeclaration(
            name="EMPTY_REQ",
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
            meta=classify_value(""),
        ),
        VariableDeclaration(
            name="SECRET_KEY",
            source_kind="dotenv",
            file_path=".env",
            line_number=2,
            meta=classify_value(canary),
        ),
    )
    findings = analyze_project(uses, decls)
    assert len(findings) >= 1
    for finding in findings:
        assert canary not in finding.model_dump_json()
