"""Git exposure rules R009 (tracked env files) and R010 (ungitignored env files)."""

from __future__ import annotations

from pathlib import Path

from ambit.core.file_model import FileKind, ScannedFile
from ambit.core.findings import Finding, Severity
from ambit.core.ignores import IgnoreMatcher
from ambit.exposure.git_index import list_git_tracked_files
from ambit.sources.dotenv import classify_dotenv_source_kind


def check_r009_tracked_env_files(
    root: Path,
    files: tuple[ScannedFile, ...],
) -> tuple[Finding, ...]:
    """R009: Flag real .env files that are tracked in the git index."""
    tracked = list_git_tracked_files(root)
    if not tracked:
        return ()

    findings: list[Finding] = []
    for sf in files:
        if sf.kind != FileKind.DOTENV:
            continue
        if classify_dotenv_source_kind(sf.relative_path) != "dotenv":
            continue
        if sf.relative_path in tracked:
            findings.append(
                Finding(
                    variable_name=sf.path.name,
                    rule_id="R009",
                    severity=Severity.CRITICAL,
                    file_path=sf.relative_path,
                    line_number=1,
                    message="Real .env file is tracked by git.",
                    suggestion=f"Run `git rm --cached {sf.relative_path}` and rotate secrets.",
                    confidence=1.0,
                )
            )
    return tuple(findings)


def check_r010_ungitignored_env_files(
    root: Path,
    files: tuple[ScannedFile, ...],
) -> tuple[Finding, ...]:
    """R010: Flag real .env files not covered by .gitignore."""
    matcher = IgnoreMatcher.from_root(root)
    findings: list[Finding] = []
    for sf in files:
        if sf.kind != FileKind.DOTENV:
            continue
        if classify_dotenv_source_kind(sf.relative_path) != "dotenv":
            continue
        if not matcher.matches_gitignore(sf.relative_path):
            findings.append(
                Finding(
                    variable_name=sf.path.name,
                    rule_id="R010",
                    severity=Severity.ERROR,
                    file_path=sf.relative_path,
                    line_number=1,
                    message="Real .env file is not covered by .gitignore.",
                    suggestion=f"Add {sf.relative_path} to .gitignore.",
                    confidence=1.0,
                )
            )
    return tuple(findings)
