"""Rule R011: real-looking value in an example file (shape check only)."""

from __future__ import annotations

from ambit.core.findings import Finding, Severity, VariableDeclaration
from ambit.valueblind import ValueShape


def check_r011_example_real_values(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R011: Flag example-file entries whose metadata shape looks like a real token."""
    findings: list[Finding] = []
    for decl in declarations:
        if decl.source_kind != "dotenv_example" or decl.meta is None:
            continue
        if decl.meta.looks_like_placeholder:
            continue
        if decl.meta.shape == ValueShape.TOKEN_LIKE:
            findings.append(
                Finding(
                    variable_name=decl.name,
                    rule_id="R011",
                    severity=Severity.ERROR,
                    file_path=decl.file_path,
                    line_number=decl.line_number,
                    message="Example file entry has a token-like value shape.",
                    suggestion=f"Replace the value for {decl.name} with a clear placeholder.",
                    confidence=0.85,
                )
            )
    return tuple(findings)
