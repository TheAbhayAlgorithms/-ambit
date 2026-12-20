"""Rule R012: hard-coded secret-looking default in source code (never shown)."""

from __future__ import annotations

from ambit.core.findings import Finding, Severity, VariableUse
from ambit.exposure.secrets import is_secret_looking_name


def check_r012_hardcoded_secret_defaults(
    uses: tuple[VariableUse, ...],
) -> tuple[Finding, ...]:
    """R012: Flag secret-looking variables that supply a default in code."""
    seen: set[tuple[str, str, int]] = set()
    findings: list[Finding] = []
    for use in uses:
        if use.is_dynamic or not use.has_default:
            continue
        if not is_secret_looking_name(use.name):
            continue
        key = (use.file_path, use.name, use.line_number)
        if key in seen:
            continue
        seen.add(key)
        findings.append(
            Finding(
                variable_name=use.name,
                rule_id="R012",
                severity=Severity.ERROR,
                file_path=use.file_path,
                line_number=use.line_number,
                message="Hard-coded default on a secret-looking variable.",
                suggestion=(
                    f"Remove the default fallback for {use.name} "
                    "and require it from the environment."
                ),
                confidence=0.85,
            )
        )
    return tuple(findings)
