"""Infrastructure reference rule R017 (undeclared CI/Compose/Kubernetes vars)."""

from __future__ import annotations

from ambit.analysis.frameworks import is_runtime_builtin
from ambit.core.findings import Finding, Severity, VariableDeclaration

_INFRA_REFERENCE_KINDS = frozenset(
    {
        "compose",
        "kubernetes_env",
        "github_actions_env",
        "github_actions_secrets",
        "github_actions_vars",
        "gitlab_ci",
        "circleci",
    }
)

_CANONICAL_DECLARATION_KINDS = frozenset(
    {
        "dotenv",
        "dotenv_example",
        "kubernetes_configmap",
        "kubernetes_secret",
        "docs_table",
    }
)


def check_r017_undeclared_infra_refs(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R017: Flag CI, Compose, or Kubernetes references absent from env declarations."""
    canonical = {
        d.name for d in declarations if d.source_kind in _CANONICAL_DECLARATION_KINDS
    }
    if not canonical:
        return ()

    seen: set[tuple[str, str]] = set()
    findings: list[Finding] = []
    for decl in declarations:
        if decl.source_kind not in _INFRA_REFERENCE_KINDS:
            continue
        if decl.name in canonical or is_runtime_builtin(decl.name):
            continue
        key = (decl.file_path, decl.name)
        if key in seen:
            continue
        seen.add(key)
        findings.append(
            Finding(
                variable_name=decl.name,
                rule_id="R017",
                severity=Severity.WARNING,
                file_path=decl.file_path,
                line_number=decl.line_number,
                message=(
                    f"Infrastructure config ({decl.source_kind}) "
                    "references undeclared variable."
                ),
                suggestion=f"Declare {decl.name} in .env.example or Kubernetes ConfigMap/Secret.",
                confidence=0.85,
            )
        )
    return tuple(findings)
