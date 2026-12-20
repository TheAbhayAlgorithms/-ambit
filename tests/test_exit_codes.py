"""Unit tests for CI exit-code and --fail-on threshold evaluation."""

from __future__ import annotations

import pytest

from ambit.analysis.exit_codes import evaluate_exit_code, parse_severity
from ambit.core import Finding, Severity


def _finding(sev: Severity) -> Finding:
    return Finding(
        variable_name="X",
        rule_id="R001",
        severity=sev,
        file_path="a.py",
        line_number=1,
        message="m",
        suggestion="s",
    )


def test_evaluate_exit_code_respects_fail_on_threshold() -> None:
    """Verify evaluate_exit_code returns 1 only when findings meet threshold."""
    warn = (_finding(Severity.WARNING),)
    err = (_finding(Severity.ERROR),)
    crit = (_finding(Severity.CRITICAL),)

    assert evaluate_exit_code((), fail_on="info") == 0
    assert evaluate_exit_code(warn, fail_on="error") == 0
    assert evaluate_exit_code(warn, fail_on="warning") == 1
    assert evaluate_exit_code(err, fail_on="error") == 1
    assert evaluate_exit_code(crit, fail_on="critical") == 1

    with pytest.raises(ValueError):
        parse_severity("invalid")
