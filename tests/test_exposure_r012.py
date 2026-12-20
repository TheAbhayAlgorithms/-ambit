"""Unit tests for R012 (hard-coded secret-looking defaults in code)."""

from __future__ import annotations

from ambit.core import VariableUse
from ambit.exposure.defaults import check_r012_hardcoded_secret_defaults


def test_r012_flags_secret_default_and_ignores_benign_default() -> None:
    """Verify R012 flags secret-looking defaults without echoing any value."""
    uses = (
        VariableUse(
            name="JWT_SECRET",
            file_path="auth.py",
            line_number=10,
            access_style="os.getenv",
            has_default=True,
        ),
        VariableUse(
            name="PORT",
            file_path="server.py",
            line_number=3,
            access_style="os.getenv",
            has_default=True,
        ),
        VariableUse(
            name="API_KEY",
            file_path="client.py",
            line_number=5,
            access_style="os.environ[]",
            has_default=False,
        ),
    )
    findings = check_r012_hardcoded_secret_defaults(uses)
    assert [f.variable_name for f in findings] == ["JWT_SECRET"]
    assert findings[0].rule_id == "R012"
