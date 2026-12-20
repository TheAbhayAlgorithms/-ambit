"""Factory for a fully wired PluginRegistry with default detectors and sources."""

from __future__ import annotations

from ambit.core.registry import PluginRegistry
from ambit.detectors import register_default_detectors
from ambit.sources import register_default_sources


def build_default_registry() -> PluginRegistry:
    """Create a ``PluginRegistry`` populated with all built-in plugins."""
    registry = PluginRegistry()
    register_default_detectors(registry)
    register_default_sources(registry)
    return registry
