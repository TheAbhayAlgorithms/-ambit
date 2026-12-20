"""Unit tests for key-only dotenv diff helper."""

from __future__ import annotations

from pathlib import Path

from ambit.analysis.diff import diff_env_keys
from ambit.privacy import output_guard


def test_diff_env_keys_compares_keys_without_leaking_values(tmp_path: Path) -> None:
    """Verify diff_env_keys returns only key sets and never exposes values."""
    a = tmp_path / ".env.dev"
    a.write_text("COMMON=CANARY_A\nDEV_ONLY=CANARY_B\n", encoding="utf-8")
    b = tmp_path / ".env.prod"
    b.write_text("COMMON=CANARY_C\nPROD_ONLY=CANARY_D\n", encoding="utf-8")

    output_guard.clear()
    try:
        diff = diff_env_keys(a, b)
        assert diff.only_in_a == ("DEV_ONLY",)
        assert diff.only_in_b == ("PROD_ONLY",)
        assert diff.in_both == ("COMMON",)
        assert "CANARY_" not in repr(diff)
    finally:
        output_guard.clear()
