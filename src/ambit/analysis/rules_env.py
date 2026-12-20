"""Environment value-metadata rule R014 (empty required value)."""

from __future__ import annotations

from ambit.analysis.requirement import group_uses_by_name, is_variable_required
from ambit.core.findings import Finding, Severity, VariableDeclaration, VariableUse


def check_r014_empty_required(
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R014: Flag required variables whose dotenv entry has an empty value."""
    grouped = group_uses_by_name(uses)
    findings: list[Finding] = []
    for decl in declarations:
        if decl.source_kind != "dotenv" or decl.meta is None or not decl.meta.is_empty:
            continue
        var_uses = grouped.get(decl.name, [])
        if var_uses and is_variable_required(var_uses):
            findings.append(
                Finding(
                    variable_name=decl.name,
                    rule_id="R014",
                    severity=Severity.ERROR,
                    file_path=decl.file_path,
                    line_number=decl.line_number,
                    message="Required variable has an empty value in .env.",
                    suggestion=f"Set a non-empty value for {decl.name} in {decl.file_path}.",
                    confidence=0.95,
                )
            )
    return tuple(findings)
