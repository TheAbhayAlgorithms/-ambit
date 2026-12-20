"""Factory for a fully wired PluginRegistry with default detectors and sources."""

from __future__ import annotations

from ambit.analysis import analyze_project
from ambit.core.pipeline import ScanPipeline
from ambit.core.registry import PluginRegistry
from ambit.detectors import register_default_detectors
from ambit.exposure import run_exposure_checks
from ambit.sources import register_default_sources


def build_default_registry() -> PluginRegistry:
    """Create a ``PluginRegistry`` populated with all built-in plugins."""
    registry = PluginRegistry()
    register_default_detectors(registry)
    register_default_sources(registry)
    return registry


def build_default_pipeline() -> ScanPipeline:
    """Create a ``ScanPipeline`` wired with default plugins, analyzer, and exposure checks."""
    return ScanPipeline(
        registry=build_default_registry(),
        analyzer=analyze_project,
        exposure_checker=run_exposure_checks,
    )
