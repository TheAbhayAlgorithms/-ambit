"""Canary tests proving Phase 6 analysis never leaks secret values."""

from __future__ import annotations

from pathlib import Path

from ambit.analysis import analyze_project
from ambit.core import ScanPipeline
from ambit.privacy import output_guard
from ambit.registry_factory import build_default_registry
from canary import assert_no_canary_in_text, create_canary_project


def test_phase6_analysis_never_leaks_canaries(tmp_path: Path) -> None:
    """Verify findings and JSON reports from canary projects contain zero secrets."""
    project = create_canary_project(tmp_path, suffix="phase6_9f3a")
    output_guard.clear()
    try:
        pipeline = ScanPipeline(
            registry=build_default_registry(),
            analyzer=analyze_project,
        )
        result = pipeline.run(project.root)
        assert len(result.report.findings) >= 1
        assert_no_canary_in_text(result.report.model_dump_json(), project.canaries)
        assert_no_canary_in_text(repr(result.report), project.canaries)
    finally:
        output_guard.clear()
