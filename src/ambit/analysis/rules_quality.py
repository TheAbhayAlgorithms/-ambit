"""Quality rules R005 (duplicate keys) and R006 (naming conventions)."""

from __future__ import annotations

from ambit.core.findings import Finding, Severity, VariableDeclaration


def check_r005_duplicate_keys(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R005: Detect duplicate variable keys within the same file."""
    seen: dict[tuple[str, str], int] = {}
    findings: list[Finding] = []
    for decl in declarations:
        key = (decl.file_path, decl.name)
        if key in seen:
            findings.append(
                Finding(
                    variable_name=decl.name,
                    rule_id="R005",
                    severity=Severity.WARNING,
                    file_path=decl.file_path,
                    line_number=decl.line_number,
                    message=f"Duplicate key {decl.name} (first declared at line {seen[key]}).",
                    suggestion=f"Remove the duplicate {decl.name} entry in {decl.file_path}.",
                    confidence=1.0,
                )
            )
        else:
            seen[key] = decl.line_number
    return tuple(findings)
