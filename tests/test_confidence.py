"""Unit tests for confidence classification and filtering."""

from __future__ import annotations

from ambit.analysis.confidence import filter_by_confidence, is_low_confidence
from ambit.core import AmbitConfig, Finding, Severity


def test_confidence_filtering_and_labelling() -> None:
    """Verify low-confidence findings are labelled and can be hidden."""
    high = Finding(
        variable_name="A",
        rule_id="R001",
        severity=Severity.ERROR,
        file_path="a.py",
        line_number=1,
        message="msg",
        suggestion="fix",
        confidence=0.95,
    )
    low = Finding(
        variable_name="B",
        rule_id="R007",
        severity=Severity.WARNING,
        file_path="b.py",
        line_number=2,
        message="msg",
        suggestion="fix",
        confidence=0.45,
    )

    assert is_low_confidence(high) is False
    assert is_low_confidence(low) is True

    all_kept = filter_by_confidence((high, low), AmbitConfig(include_low_confidence=True))
    assert len(all_kept) == 2

    only_high = filter_by_confidence((high, low), AmbitConfig(include_low_confidence=False))
    assert [f.variable_name for f in only_high] == ["A"]
