"""Tests for default declaration source registration."""

from __future__ import annotations

from ambit.core import FileKind, PluginRegistry
from ambit.sources import register_default_sources


def test_register_default_sources_covers_all_file_kinds() -> None:
    """Verify all declaration FileKinds have registered source parsers."""
    registry = register_default_sources(PluginRegistry())
    assert len(registry.get_sources(FileKind.DOTENV)) == 1
    assert len(registry.get_sources(FileKind.COMPOSE)) == 1
    assert len(registry.get_sources(FileKind.DOCKERFILE)) == 1
    assert len(registry.get_sources(FileKind.KUBERNETES)) == 1
    assert len(registry.get_sources(FileKind.CI)) == 3
    assert len(registry.get_sources(FileKind.TERRAFORM)) == 1
    assert len(registry.get_sources(FileKind.MAKEFILE)) == 1
    assert len(registry.get_sources(FileKind.PACKAGE_JSON)) == 1
    assert len(registry.get_sources(FileKind.DOCS)) == 1
