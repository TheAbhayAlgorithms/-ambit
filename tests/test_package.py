"""Smoke tests for the ambit package root."""

from __future__ import annotations

import ambit


def test_package_exposes_version() -> None:
    """Verify that ambit exposes a non-empty semantic version string."""
    assert isinstance(ambit.__version__, str)
    assert ambit.__version__ == "0.1.0"
