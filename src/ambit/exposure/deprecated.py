"""Rule R018: deprecated or expired variable annotations in comments."""

from __future__ import annotations

import re

from ambit.core.config import AmbitConfig
from ambit.core.file_model import FileKind, ScannedFile
from ambit.core.findings import Finding, Severity
from ambit.sources.yaml_utils import read_bounded_text

_DEPRECATED_COMMENT_RE = re.compile(
    r"#.*\b(?:deprecated|expired|sunset)\b.*\b([A-Z][A-Z0-9_]{2,})\b",
    re.IGNORECASE,
)


def check_r018_deprecated_annotations(
    files: tuple[ScannedFile, ...],
    config: AmbitConfig | None = None,
) -> tuple[Finding, ...]:
    """R018: Flag variables marked as deprecated or expired in dotenv comments."""
    cfg = config if config is not None else AmbitConfig()
    findings: list[Finding] = []
    for sf in files:
        if sf.kind != FileKind.DOTENV:
            continue
        text = read_bounded_text(sf, cfg)
        if text is None:
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            match = _DEPRECATED_COMMENT_RE.search(line)
            if match:
                var_name = match.group(1)
                findings.append(
                    Finding(
                        variable_name=var_name,
                        rule_id="R018",
                        severity=Severity.INFO,
                        file_path=sf.relative_path,
                        line_number=line_no,
                        message="Variable is annotated as deprecated or expired.",
                        suggestion=f"Plan removal or migration of {var_name}.",
                        confidence=0.75,
                    )
                )
    return tuple(findings)
