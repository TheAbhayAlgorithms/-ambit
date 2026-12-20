"""Baseline support for accepting existing findings and failing only on new ones."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ambit.core.findings import Finding
from ambit.privacy import OWNER_ONLY_FILE_MODE, output_guard, validate_safe_output_path


def finding_fingerprint(finding: Finding) -> str:
    """Compute a stable SHA-256 fingerprint from rule, variable, file, and line."""
    raw = f"{finding.rule_id}|{finding.variable_name}|{finding.file_path}|{finding.line_number}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class BaselineFile(BaseModel):
    """Serialized baseline containing only finding fingerprints (no values)."""

    model_config = ConfigDict(frozen=True)

    version: int = 1
    fingerprints: tuple[str, ...] = ()


def build_baseline(findings: tuple[Finding, ...]) -> BaselineFile:
    """Create a ``BaselineFile`` from ``findings``."""
    fps = tuple(sorted({finding_fingerprint(f) for f in findings}))
    return BaselineFile(fingerprints=fps)


def save_baseline(baseline: BaselineFile, path: Path) -> None:
    """Write ``baseline`` to a new path with 0600 permissions."""
    validate_safe_output_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(baseline.model_dump(mode="json"), indent=2) + "\n"
    output_guard.write_file(path, rendered, mode=OWNER_ONLY_FILE_MODE)


def load_baseline(path: Path) -> BaselineFile:
    """Load a ``BaselineFile`` from ``path``."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return BaselineFile.model_validate(data)


def filter_baselined_findings(
    findings: tuple[Finding, ...],
    baseline: BaselineFile,
) -> tuple[Finding, ...]:
    """Return only findings not present in ``baseline``."""
    accepted = set(baseline.fingerprints)
    return tuple(f for f in findings if finding_fingerprint(f) not in accepted)
