"""Rule R013: detect code that dumps or serializes the whole environment."""

from __future__ import annotations

import re

from ambit.core.config import AmbitConfig
from ambit.core.file_model import FileKind, ScannedFile
from ambit.core.findings import Finding, Severity
from ambit.sources.yaml_utils import read_bounded_text

_ENV_DUMP_PATTERNS: dict[str, tuple[re.Pattern[str], ...]] = {
    "python": (
        re.compile(r"\b(?:dict|print|pprint)\(\s*os\.environ\s*\)"),
        re.compile(r"\bjson\.dumps\(\s*(?:dict\()?\s*os\.environ\s*\)?"),
    ),
    "javascript": (
        re.compile(r"\bJSON\.stringify\(\s*process\.env\s*\)"),
        re.compile(r"\bconsole\.(?:log|dir|info)\(\s*process\.env\s*\)"),
        re.compile(r"\{\s*\.\.\.process\.env\s*\}"),
    ),
    "typescript": (
        re.compile(r"\bJSON\.stringify\(\s*process\.env\s*\)"),
        re.compile(r"\bconsole\.(?:log|dir|info)\(\s*process\.env\s*\)"),
        re.compile(r"\{\s*\.\.\.process\.env\s*\}"),
    ),
    "go": (
        re.compile(r"\bos\.Environ\(\s*\)"),
    ),
    "ruby": (
        re.compile(r"\bENV\.to_h\b"),
        re.compile(r"\b(?:p|puts|pp)\s+ENV\b"),
    ),
    "php": (
        re.compile(r"\b(?:print_r|var_dump|json_encode)\(\s*\$_ENV\s*\)"),
    ),
    "shell": (
        re.compile(r"^\s*(?:printenv|env)\s*$"),
    ),
}


def check_r013_env_dumps(
    files: tuple[ScannedFile, ...],
    config: AmbitConfig | None = None,
) -> tuple[Finding, ...]:
    """R013: Flag source lines that dump or serialize the entire environment."""
    cfg = config if config is not None else AmbitConfig()
    findings: list[Finding] = []
    for sf in files:
        if sf.kind != FileKind.SOURCE or sf.language is None:
            continue
        patterns = _ENV_DUMP_PATTERNS.get(sf.language)
        if not patterns:
            continue
        text = read_bounded_text(sf, cfg)
        if text is None:
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            if any(pat.search(line) for pat in patterns):
                findings.append(
                    Finding(
                        variable_name="*",
                        rule_id="R013",
                        severity=Severity.WARNING,
                        file_path=sf.relative_path,
                        line_number=line_no,
                        message="Code dumps or serializes the entire environment.",
                        suggestion=(
                            "Read only specific required keys instead of dumping all env vars."
                        ),
                        confidence=0.85,
                    )
                )
    return tuple(findings)
