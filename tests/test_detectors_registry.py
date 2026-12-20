"""Tests for default language detector registration."""

from __future__ import annotations

from ambit.core import PluginRegistry
from ambit.detectors import register_default_detectors


def test_register_default_detectors_covers_all_eleven_languages() -> None:
    """Verify all 11 supported languages are registered by default."""
    registry = register_default_detectors(PluginRegistry())
    assert registry.registered_languages() == (
        "csharp",
        "go",
        "java",
        "javascript",
        "kotlin",
        "php",
        "python",
        "ruby",
        "rust",
        "shell",
        "typescript",
    )
