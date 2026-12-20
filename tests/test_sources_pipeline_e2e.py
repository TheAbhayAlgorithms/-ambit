"""End-to-end pipeline test for declaration source extraction."""

from __future__ import annotations

from pathlib import Path

from ambit.core import PluginRegistry, ScanPipeline
from ambit.privacy import output_guard
from ambit.sources import register_default_sources


def test_pipeline_extracts_declarations_across_all_sources(tmp_path: Path) -> None:
    """Verify ScanPipeline extracts keys from all supported config formats."""
    project = tmp_path / "fake_infra"
    project.mkdir()
    (project / ".env").write_text("ENV_KEY=CANARY_E2E_1\n", encoding="utf-8")
    (project / "docker-compose.yml").write_text(
        "services:\n  web:\n    environment:\n      COMPOSE_KEY: val\n",
        encoding="utf-8",
    )
    (project / "Dockerfile").write_text("FROM python:3.11\nENV DOCKER_KEY=1\n", encoding="utf-8")
    (project / "Makefile").write_text("MAKE_KEY := 1\n", encoding="utf-8")
    (project / "package.json").write_text('{"scripts":{"build":"PKG_KEY=1 tsc"}}', encoding="utf-8")
    (project / "README.md").write_text(
        "| Var | Desc |\n| --- | --- |\n| DOC_KEY | x |\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        registry = register_default_sources(PluginRegistry())
        result = ScanPipeline(registry=registry).run(project)
        names = {d.name for d in result.declarations}
        assert {"ENV_KEY", "COMPOSE_KEY", "DOCKER_KEY", "MAKE_KEY", "PKG_KEY", "DOC_KEY"} <= names
        assert "CANARY_E2E_1" not in result.report.model_dump_json()
    finally:
        output_guard.clear()
