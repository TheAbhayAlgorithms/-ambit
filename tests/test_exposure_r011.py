"""Unit tests for R011 (real-looking value in example file, shape-only)."""

from __future__ import annotations

from ambit.core import VariableDeclaration
from ambit.exposure.example_values import check_r011_example_real_values
from ambit.valueblind import classify_value


def test_r011_flags_token_like_value_in_example_without_showing_it() -> None:
    """Verify R011 flags token-like example values via ValueMeta only."""
    canary = "sk_live_CANARY_9f3a_not_real_12345"
    decls = (
        VariableDeclaration(
            name="STRIPE_KEY",
            source_kind="dotenv_example",
            file_path=".env.example",
            line_number=1,
            meta=classify_value(canary),
        ),
        VariableDeclaration(
            name="SAFE_KEY",
            source_kind="dotenv_example",
            file_path=".env.example",
            line_number=2,
            meta=classify_value("your_api_key_here"),
        ),
    )
    findings = check_r011_example_real_values(decls)
    assert [f.variable_name for f in findings] == ["STRIPE_KEY"]
    assert canary not in findings[0].model_dump_json()
