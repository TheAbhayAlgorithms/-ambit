"""Unit tests for variable grouping."""

from __future__ import annotations

from ambit.generate.grouping import classify_variable_group


def test_classify_variable_group_assigns_expected_categories() -> None:
    """Verify variables are grouped logically by name."""
    assert classify_variable_group("DATABASE_URL") == "Database & Cache"
    assert classify_variable_group("JWT_SECRET") == "Authentication & Secrets"
    assert classify_variable_group("APP_PORT") == "Server & Network"
    assert classify_variable_group("NEXT_PUBLIC_SITE") == "Client / Public"
    assert classify_variable_group("ENABLE_METRICS") == "Feature Flags & App"
    assert classify_variable_group("CUSTOM_LABEL") == "Other"
