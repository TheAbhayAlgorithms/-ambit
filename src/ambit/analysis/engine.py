"""Reconciliation engine combining all Phase 6 analysis rules."""

from __future__ import annotations

from ambit.analysis.confidence import filter_by_confidence
from ambit.analysis.drift import check_r015_environment_drift
from ambit.analysis.rules_basic import (
    check_r001_used_not_declared,
    check_r002_declared_not_used,
    check_r003_undocumented,
    check_r004_example_missing_from_env,
)
from ambit.analysis.rules_env import check_r014_empty_required
from ambit.analysis.rules_infra import check_r017_undeclared_infra_refs
from ambit.analysis.rules_quality import (
    check_r005_duplicate_keys,
    check_r006_naming_convention,
)
from ambit.analysis.typos import check_r007_near_miss_typos
from ambit.core.config import AmbitConfig
from ambit.core.findings import Finding, Severity, VariableDeclaration, VariableUse

_SEVERITY_ORDER: dict[Severity, int] = {
    Severity.CRITICAL: 0,
    Severity.ERROR: 1,
    Severity.WARNING: 2,
    Severity.INFO: 3,
}


def sort_findings(findings: list[Finding]) -> tuple[Finding, ...]:
    """Sort findings deterministically by severity, rule_id, file, line, and name."""
    return tuple(
        sorted(
            findings,
            key=lambda f: (
                _SEVERITY_ORDER[f.severity],
                f.rule_id,
                f.file_path,
                f.line_number,
                f.variable_name,
            ),
        )
    )


def analyze_project(
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
    *,
    config: AmbitConfig | None = None,
) -> tuple[Finding, ...]:
    """Run all reconciliation rules and return sorted, confidence-filtered findings."""
    cfg = config if config is not None else AmbitConfig()
    raw: list[Finding] = []
    raw.extend(check_r001_used_not_declared(uses, declarations))
    raw.extend(check_r002_declared_not_used(uses, declarations))
    raw.extend(check_r003_undocumented(declarations))
    raw.extend(check_r004_example_missing_from_env(declarations))
    raw.extend(check_r005_duplicate_keys(declarations))
    raw.extend(check_r006_naming_convention(declarations))
    raw.extend(check_r007_near_miss_typos(uses, declarations))
    raw.extend(check_r014_empty_required(uses, declarations))
    raw.extend(check_r015_environment_drift(declarations))
    raw.extend(check_r017_undeclared_infra_refs(declarations))

    filtered = list(filter_by_confidence(raw, cfg))
    return sort_findings(filtered)


def summarize_findings(findings: tuple[Finding, ...]) -> dict[str, int]:
    """Return counts of findings grouped by severity level."""
    counts = {sev.value: 0 for sev in Severity}
    for finding in findings:
        counts[finding.severity.value] += 1
    return counts
