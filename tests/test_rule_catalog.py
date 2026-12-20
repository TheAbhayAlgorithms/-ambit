"""Unit tests for the Ambit rule metadata catalog."""

from __future__ import annotations

from ambit.analysis.catalog import RULE_CATALOG, get_rule_spec


def test_rule_catalog_covers_r001_through_r018() -> None:
    """Verify RULE_CATALOG defines all 18 rules R001-R018."""
    expected = {f"R{i:03d}" for i in range(1, 19)}
    assert set(RULE_CATALOG) == expected
    spec = get_rule_spec("r001")
    assert spec is not None
    assert spec.rule_id == "R001"
