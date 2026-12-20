"""Value-blind tests for Phase 7 exposure findings."""

from __future__ import annotations

from ambit.core import VariableDeclaration, VariableUse
from ambit.exposure import check_r011_example_real_values, check_r012_hardcoded_secret_defaults
from ambit.valueblind import classify_value


def test_exposure_findings_contain_no_source_lines_or_defaults() -> None:
    """Verify R011 and R012 findings never echo default values or raw lines."""
    secret_ex = "tok_CANARY_EX_9f3a_1234567890"
    r011 = check_r011_example_real_values(
        (
            VariableDeclaration(
                name="API_KEY",
                source_kind="dotenv_example",
                file_path=".env.example",
                line_number=1,
                meta=classify_value(secret_ex),
            ),
        )
    )
    r012 = check_r012_hardcoded_secret_defaults(
        (
            VariableUse(
                name="SIGNING_SECRET",
                file_path="app.py",
                line_number=7,
                access_style="os.getenv",
                has_default=True,
            ),
        )
    )
    assert len(r011) == 1
    assert len(r012) == 1
    assert secret_ex not in r011[0].model_dump_json()
    assert r012[0].message == "Hard-coded default on a secret-looking variable."
