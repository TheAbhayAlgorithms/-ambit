"""Unit tests for R017 (undeclared CI, Compose, and Kubernetes references)."""

from __future__ import annotations

from ambit.analysis.rules_infra import check_r017_undeclared_infra_refs
from ambit.core import VariableDeclaration


def test_r017_flags_undeclared_ci_and_compose_refs() -> None:
    """Verify R017 flags CI/Compose/K8s references missing from canonical declarations."""
    decls = (
        VariableDeclaration(
            name="DATABASE_URL",
            source_kind="dotenv_example",
            file_path=".env.example",
            line_number=1,
        ),
        VariableDeclaration(
            name="DATABASE_URL",
            source_kind="compose",
            file_path="docker-compose.yml",
            line_number=5,
        ),
        VariableDeclaration(
            name="MISSING_CI_SECRET",
            source_kind="github_actions_secrets",
            file_path=".github/workflows/ci.yml",
            line_number=12,
        ),
    )
    findings = check_r017_undeclared_infra_refs(decls)
    assert [f.variable_name for f in findings] == ["MISSING_CI_SECRET"]
    assert findings[0].rule_id == "R017"
