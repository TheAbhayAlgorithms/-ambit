"""Unit tests for R014 (empty required value) and R015 (environment drift)."""

from __future__ import annotations

from ambit.analysis.drift import check_r015_environment_drift
from ambit.analysis.rules_env import check_r014_empty_required
from ambit.core import VariableDeclaration, VariableUse
from ambit.valueblind import classify_value


def test_r014_empty_required_value() -> None:
    """Verify R014 flags empty dotenv values only when the variable is required."""
    uses = (
        VariableUse(
            name="REQ_KEY", file_path="a.py", line_number=1, access_style="os.environ[]"
        ),
        VariableUse(
            name="OPT_KEY",
            file_path="a.py",
            line_number=2,
            access_style="os.getenv",
            has_default=True,
        ),
    )
    decls = (
        VariableDeclaration(
            name="REQ_KEY",
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
            meta=classify_value(""),
        ),
        VariableDeclaration(
            name="OPT_KEY",
            source_kind="dotenv",
            file_path=".env",
            line_number=2,
            meta=classify_value(""),
        ),
    )
    findings = check_r014_empty_required(uses, decls)
    assert [f.variable_name for f in findings] == ["REQ_KEY"]


def test_r015_environment_drift_across_env_files() -> None:
    """Verify R015 detects keys present in one env file and missing in another."""
    decls = (
        VariableDeclaration(
            name="DB_URL", source_kind="dotenv", file_path=".env.development", line_number=1
        ),
        VariableDeclaration(
            name="DEV_ONLY", source_kind="dotenv", file_path=".env.development", line_number=2
        ),
        VariableDeclaration(
            name="DB_URL", source_kind="dotenv", file_path=".env.production", line_number=1
        ),
    )
    findings = check_r015_environment_drift(decls)
    assert len(findings) == 1
    assert findings[0].variable_name == "DEV_ONLY"
    assert findings[0].file_path == ".env.production"
