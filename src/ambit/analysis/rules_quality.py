"""Quality rules R005 (duplicate keys) and R006 (naming conventions)."""

from __future__ import annotations

import re

from ambit.core.findings import Finding, Severity, VariableDeclaration

_VALID_ENV_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")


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


def check_r006_naming_convention(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R006: Flag variable names that do not follow UPPER_SNAKE_CASE."""
    seen: set[tuple[str, str]] = set()
    findings: list[Finding] = []
    for decl in declarations:
        if _VALID_ENV_NAME_RE.match(decl.name):
            continue
        key = (decl.file_path, decl.name)
        if key in seen:
            continue
        seen.add(key)
        findings.append(
            Finding(
                variable_name=decl.name,
                rule_id="R006",
                severity=Severity.INFO,
                file_path=decl.file_path,
                line_number=decl.line_number,
                message="Variable name does not follow UPPER_SNAKE_CASE convention.",
                suggestion=f"Rename {decl.name} to {decl.name.upper().replace('-', '_')}.",
                confidence=0.9,
            )
        )
    return tuple(findings)
