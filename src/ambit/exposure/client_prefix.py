"""Rule R008: client-exposed prefix on a secret-looking variable name."""

from __future__ import annotations

from ambit.analysis.frameworks import is_client_exposed_name
from ambit.core.findings import Finding, Severity, VariableDeclaration, VariableUse
from ambit.exposure.secrets import is_secret_looking_name


def check_r008_client_prefix_exposure(
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R008: Flag secret-looking variables prefixed with client-bundled prefixes."""
    seen: set[tuple[str, str]] = set()
    findings: list[Finding] = []

    for decl in declarations:
        if not (is_client_exposed_name(decl.name) and is_secret_looking_name(decl.name)):
            continue
        key = (decl.file_path, decl.name)
        if key in seen:
            continue
        seen.add(key)
        findings.append(
            Finding(
                variable_name=decl.name,
                rule_id="R008",
                severity=Severity.CRITICAL,
                file_path=decl.file_path,
                line_number=decl.line_number,
                message="Client-exposed prefix on a secret-looking variable name.",
                suggestion="Rename without the client prefix and keep this secret server-only.",
                confidence=0.95,
            )
        )

    for use in uses:
        if use.is_dynamic:
            continue
        if not (is_client_exposed_name(use.name) and is_secret_looking_name(use.name)):
            continue
        key = (use.file_path, use.name)
        if key in seen:
            continue
        seen.add(key)
        findings.append(
            Finding(
                variable_name=use.name,
                rule_id="R008",
                severity=Severity.CRITICAL,
                file_path=use.file_path,
                line_number=use.line_number,
                message="Client-exposed prefix on a secret-looking variable name.",
                suggestion="Rename without the client prefix and keep this secret server-only.",
                confidence=0.95,
            )
        )

    return tuple(findings)
