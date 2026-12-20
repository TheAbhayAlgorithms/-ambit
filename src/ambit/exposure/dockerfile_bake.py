"""Rule R016: Dockerfile ENV or ARG bakes a secret-looking variable name."""

from __future__ import annotations

from ambit.core.findings import Finding, Severity, VariableDeclaration
from ambit.exposure.secrets import is_secret_looking_name


def check_r016_dockerfile_secret_baking(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R016: Flag Dockerfile ENV/ARG instructions on secret-looking names."""
    seen: set[tuple[str, str]] = set()
    findings: list[Finding] = []
    for decl in declarations:
        if decl.source_kind not in {"dockerfile_env", "dockerfile_arg"}:
            continue
        if not is_secret_looking_name(decl.name):
            continue
        key = (decl.file_path, decl.name)
        if key in seen:
            continue
        seen.add(key)
        findings.append(
            Finding(
                variable_name=decl.name,
                rule_id="R016",
                severity=Severity.ERROR,
                file_path=decl.file_path,
                line_number=decl.line_number,
                message="Dockerfile ENV or ARG bakes a secret-looking variable.",
                suggestion="Inject secrets at runtime instead of baking them into image layers.",
                confidence=0.9,
            )
        )
    return tuple(findings)
