"""Unit tests for baseline fingerprinting, save/load, and filtering."""

from __future__ import annotations

from pathlib import Path

from ambit.core import Finding, Severity
from ambit.core.baseline import (
    build_baseline,
    filter_baselined_findings,
    load_baseline,
    save_baseline,
)
from ambit.privacy import is_owner_only


def test_baseline_save_load_and_filter_new_findings(tmp_path: Path) -> None:
    """Verify baselined findings are suppressed while new findings are kept."""
    old_finding = Finding(
        variable_name="LEGACY_KEY",
        rule_id="R002",
        severity=Severity.WARNING,
        file_path=".env",
        line_number=1,
        message="Unused",
        suggestion="Remove",
    )
    new_finding = Finding(
        variable_name="NEW_SECRET",
        rule_id="R001",
        severity=Severity.ERROR,
        file_path="app.py",
        line_number=5,
        message="Missing",
        suggestion="Declare",
    )

    baseline = build_baseline((old_finding,))
    out = tmp_path / ".ambit-baseline.json"
    save_baseline(baseline, out)
    assert is_owner_only(out)

    loaded = load_baseline(out)
    remaining = filter_baselined_findings((old_finding, new_finding), loaded)
    assert [f.variable_name for f in remaining] == ["NEW_SECRET"]
