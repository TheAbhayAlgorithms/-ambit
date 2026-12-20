"""Integration test for build_default_registry with ScanPipeline."""

from __future__ import annotations

from pathlib import Path

from ambit.core import ScanPipeline
from ambit.privacy import output_guard
from ambit.registry_factory import build_default_registry


def test_build_default_registry_runs_detectors_and_sources(tmp_path: Path) -> None:
    """Verify build_default_registry extracts both uses and declarations."""
    project = tmp_path / "full_fake"
    project.mkdir()
    (project / "app.py").write_text('import os\nDB = os.getenv("DATABASE_URL")\n', encoding="utf-8")
    (project / ".env").write_text("DATABASE_URL=CANARY_FULL_9f3a\n", encoding="utf-8")

    output_guard.clear()
    try:
        pipeline = ScanPipeline(registry=build_default_registry())
        result = pipeline.run(project)
        assert [u.name for u in result.uses] == ["DATABASE_URL"]
        assert [d.name for d in result.declarations] == ["DATABASE_URL"]
        assert "CANARY_FULL_9f3a" not in result.report.model_dump_json()
    finally:
        output_guard.clear()
