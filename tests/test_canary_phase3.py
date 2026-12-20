"""Canary tests for Phase 3 scanner, walker, and pipeline."""

from __future__ import annotations

from pathlib import Path

from ambit.core import (
    AmbitConfig,
    FileKind,
    PluginRegistry,
    ScannedFile,
    ScanPipeline,
    VariableDeclaration,
)
from ambit.privacy import output_guard
from ambit.valueblind import tokenize_dotenv
from canary import assert_no_canary_in_text, create_canary_project


class _ValueBlindDotenvSource:
    def extract(
        self, scanned_file: ScannedFile, config: AmbitConfig
    ) -> tuple[VariableDeclaration, ...]:
        raw_text = scanned_file.path.read_text(encoding="utf-8", errors="ignore")
        entries = tokenize_dotenv(raw_text, on_raw_value=output_guard.register_seen)
        return tuple(
            VariableDeclaration(
                name=entry.key,
                source_kind="dotenv",
                file_path=scanned_file.relative_path,
                line_number=entry.line_number,
                meta=entry.meta,
            )
            for entry in entries
        )


def test_phase3_pipeline_never_leaks_canary_secrets(tmp_path: Path) -> None:
    """Verify ScanPipeline and ScanReport never contain planted canary values."""
    project = create_canary_project(tmp_path, suffix="phase3_9f3a")
    registry = PluginRegistry()
    registry.register_source(FileKind.DOTENV, _ValueBlindDotenvSource())

    output_guard.clear()
    try:
        pipeline = ScanPipeline(registry=registry)
        result = pipeline.run(project.root)

        assert result.report.scanned_files >= 5
        assert [d.name for d in result.declarations] == ["API_KEY", "PORT"]
        assert_no_canary_in_text(result.report.model_dump_json(), project.canaries)
        assert_no_canary_in_text(repr(result), project.canaries)
    finally:
        output_guard.clear()
