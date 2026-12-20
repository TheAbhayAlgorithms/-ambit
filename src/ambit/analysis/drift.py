"""Environment drift detection (R015) across dotenv files (key names only)."""

from __future__ import annotations

from ambit.core.findings import Finding, Severity, VariableDeclaration


def check_r015_environment_drift(
    declarations: tuple[VariableDeclaration, ...],
) -> tuple[Finding, ...]:
    """R015: Detect key-name drift between multiple dotenv environment files."""
    by_file: dict[str, dict[str, int]] = {}
    for decl in declarations:
        if decl.source_kind != "dotenv":
            continue
        by_file.setdefault(decl.file_path, {}).setdefault(decl.name, decl.line_number)

    if len(by_file) < 2:
        return ()

    all_keys = sorted({name for keys in by_file.values() for name in keys})
    sorted_files = sorted(by_file)
    findings: list[Finding] = []

    for fpath in sorted_files:
        present = by_file[fpath]
        for key in all_keys:
            if key not in present:
                findings.append(
                    Finding(
                        variable_name=key,
                        rule_id="R015",
                        severity=Severity.WARNING,
                        file_path=fpath,
                        line_number=1,
                        message=(
                            f"Key {key} is declared in another env file "
                            f"but missing from {fpath}."
                        ),
                        suggestion=f"Align {key} across environment files (key names only).",
                        confidence=0.95,
                    )
                )
    return tuple(findings)
