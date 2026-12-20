"""Unit tests for placeholder inference."""

from __future__ import annotations

from ambit.generate.placeholders import infer_placeholder
from ambit.valueblind import classify_value


def test_infer_placeholder_uses_names_and_shapes_only() -> None:
    """Verify placeholders are generic and never echo input secrets."""
    assert "postgresql://" in infer_placeholder("DATABASE_URL")
    assert infer_placeholder("PORT") == "8080"
    assert infer_placeholder("ENABLE_CACHE") == "false"
    assert infer_placeholder("STRIPE_SECRET_KEY") == "your_stripe_secret_key_here"
    assert infer_placeholder("CUSTOM_COUNT", classify_value("42")) == "0"
    assert infer_placeholder("CUSTOM_FLAG", classify_value("true")) == "false"
