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


def check_r002_declared_not_used(
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R002: Variable is declared in .env/config but never used in code."""
    used_names = {u.name for u in uses if not u.is_dynamic}
    seen_unused: set[str] = set()
    findings: list[Finding] = []

    for decl in declarations:
        if decl.name in used_names or decl.name in seen_unused:
            continue
        seen_unused.add(decl.name)
        findings.append(
            Finding(
                variable_name=decl.name,
                rule_id="R002",
                severity=Severity.WARNING,
                file_path=decl.file_path,
                line_number=decl.line_number,
                message="Declared in project config, never used in code.",
                suggestion=f"Remove {decl.name} if obsolete, or wire it into code.",
                confidence=0.85,
            )
        )
    return tuple(findings)


def check_r003_undocumented(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R003: Variable in .env is missing from .env.example and docs tables."""
    documented = {
        d.name for d in declarations if d.source_kind in {"dotenv_example", "docs_table"}
    }
    seen: set[str] = set()
    findings: list[Finding] = []
    for decl in declarations:
        if decl.source_kind != "dotenv" or decl.name in documented or decl.name in seen:
            continue
        seen.add(decl.name)
        findings.append(
            Finding(
                variable_name=decl.name,
                rule_id="R003",
                severity=Severity.INFO,
                file_path=decl.file_path,
                line_number=decl.line_number,
                message="Declared in .env but missing from .env.example or docs.",
                suggestion=f"Document {decl.name} with a placeholder in .env.example.",
                confidence=0.95,
            )
        )
    return tuple(findings)


def check_r004_example_missing_from_env(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R004: Variable in .env.example is missing from .env (key names only)."""
    env_decls = [d for d in declarations if d.source_kind == "dotenv"]
    if not env_decls:
        return ()
    env_names = {d.name for d in env_decls}
    seen: set[str] = set()
    findings: list[Finding] = []
    for decl in declarations:
        if decl.source_kind != "dotenv_example" or decl.name in env_names or decl.name in seen:
            continue
        seen.add(decl.name)
        findings.append(
            Finding(
                variable_name=decl.name,
                rule_id="R004",
                severity=Severity.WARNING,
                file_path=decl.file_path,
                line_number=decl.line_number,
                message="Present in .env.example but missing from .env.",
                suggestion=f"Add {decl.name} to your local .env if needed.",
                confidence=0.95,
            )
        )
    return tuple(findings)
