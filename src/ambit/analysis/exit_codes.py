"""CI exit-code evaluation based on finding severities and --fail-on threshold."""

from __future__ import annotations

from collections.abc import Iterable

from ambit.core.findings import Finding, Severity

_SEVERITY_RANK: dict[Severity, int] = {
    Severity.INFO: 0,
    Severity.WARNING: 1,
    Severity.ERROR: 2,
    Severity.CRITICAL: 3,
}


def parse_severity(value: str) -> Severity:
    """Parse a case-insensitive severity threshold string."""
    normalized = value.strip().lower()
    for sev in Severity:
        if sev.value == normalized:
            return sev
    raise ValueError(f"Unknown severity threshold: {value}")


def evaluate_exit_code(
    findings: Iterable[Finding],
    *,
    fail_on: Severity | str = Severity.ERROR,
) -> int:
    """Return 1 if any finding meets or exceeds ``fail_on``, else 0."""
    threshold = parse_severity(fail_on) if isinstance(fail_on, str) else fail_on
    min_rank = _SEVERITY_RANK[threshold]
    for finding in findings:
        if _SEVERITY_RANK[finding.severity] >= min_rank:
            return 1
    return 0
