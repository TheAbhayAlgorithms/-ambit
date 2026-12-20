"""Confidence classification and low-confidence finding filtering."""

from __future__ import annotations

from collections.abc import Iterable

from ambit.core.config import AmbitConfig
from ambit.core.findings import Finding

LOW_CONFIDENCE_THRESHOLD = 0.6


def is_low_confidence(finding: Finding) -> bool:
    """Return True if ``finding`` confidence is below the standard threshold."""
    return finding.confidence < LOW_CONFIDENCE_THRESHOLD


def filter_by_confidence(
    findings: Iterable[Finding],
    config: AmbitConfig,
) -> tuple[Finding, ...]:
    """Filter findings according to ``config.include_low_confidence`` and ``min_confidence``."""
    kept: list[Finding] = []
    for finding in findings:
        if finding.confidence < config.min_confidence:
            continue
        if not config.include_low_confidence and is_low_confidence(finding):
            continue
        kept.append(finding)
    return tuple(kept)
