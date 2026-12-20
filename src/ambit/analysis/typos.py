"""Near-miss typo detection (R007) using rapidfuzz."""

from __future__ import annotations

from rapidfuzz import fuzz

from ambit.analysis.frameworks import is_runtime_builtin
from ambit.core.findings import Finding, Severity, VariableDeclaration, VariableUse


def check_r007_near_miss_typos(
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
    *,
    min_score: float = 80.0,
) -> tuple[Finding, ...]:
    """R007: Flag undeclared variable uses that closely resemble a declared name."""
    declared = sorted({d.name for d in declarations})
    if not declared:
        return ()
    declared_set = set(declared)
    seen: set[tuple[str, str, int]] = set()
    findings: list[Finding] = []

    for use in uses:
        if use.is_dynamic or use.name in declared_set or is_runtime_builtin(use.name):
            continue
        best_match: str | None = None
        best_score = 0.0
        for candidate in declared:
            score = float(fuzz.ratio(use.name.upper(), candidate.upper()))
            if score >= min_score and score > best_score:
                best_score = score
                best_match = candidate
            elif use.name.lower() == candidate.lower() and use.name != candidate:
                best_score = 99.0
                best_match = candidate
        if best_match is not None:
            key = (use.name, use.file_path, use.line_number)
            if key in seen:
                continue
            seen.add(key)
            findings.append(
                Finding(
                    variable_name=use.name,
                    rule_id="R007",
                    severity=Severity.WARNING,
                    file_path=use.file_path,
                    line_number=use.line_number,
                    message=f"Possible typo of declared variable {best_match}.",
                    suggestion=f"Did you mean {best_match}?",
                    confidence=round(min(0.95, best_score / 100.0), 2),
                )
            )
    return tuple(findings)
