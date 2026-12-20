"""Core reconciliation rules R001 through R004."""

from __future__ import annotations

from ambit.analysis.frameworks import is_runtime_builtin
from ambit.analysis.requirement import group_uses_by_name, is_variable_required
from ambit.core.findings import Finding, Severity, VariableDeclaration, VariableUse


def check_r001_used_not_declared(
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R001: Variable is used in code but not declared in any config or dotenv."""
    declared_names = {d.name for d in declarations}
    grouped = group_uses_by_name(uses)
    findings: list[Finding] = []

    for name, var_uses in grouped.items():
        if name in declared_names or is_runtime_builtin(name):
            continue
        first = var_uses[0]
        required = is_variable_required(var_uses)
        findings.append(
            Finding(
                variable_name=name,
                rule_id="R001",
                severity=Severity.ERROR if required else Severity.WARNING,
                file_path=first.file_path,
                line_number=first.line_number,
                message="Used in code, not declared anywhere.",
                suggestion=f"Declare {name} in .env and .env.example.",
                confidence=min(u.confidence for u in var_uses),
            )
        )
    return tuple(findings)
