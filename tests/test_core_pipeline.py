"""Unit tests for AmbitConfig, PluginRegistry, and ScanPipeline."""

from __future__ import annotations

from pathlib import Path

from ambit.core import (
    AmbitConfig,
    FileKind,
    Finding,
    PluginRegistry,
    ScannedFile,
    ScanPipeline,
    Severity,
    VariableDeclaration,
    VariableUse,
    load_config,
)


class _StubPythonDetector:
    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        return (
            VariableUse(
                name="DATABASE_URL",
                file_path=scanned_file.relative_path,
                line_number=2,
                access_style="os.getenv",
                has_default=False,
            ),
        )


class _StubEnvSource:
    def extract(
        self, scanned_file: ScannedFile, config: AmbitConfig
    ) -> tuple[VariableDeclaration, ...]:
        return (
            VariableDeclaration(
                name="LEGACY_FLAG",
                source_kind="dotenv",
                file_path=scanned_file.relative_path,
                line_number=1,
            ),
        )


def test_load_config_from_json_and_defaults(tmp_path: Path) -> None:
    """Verify load_config returns defaults or parses a JSON config file."""
    default_cfg = load_config(None)
    assert default_cfg.follow_symlinks is False

    cfg_path = tmp_path / "ambit.json"
    cfg_path.write_text('{"max_file_bytes": 4096, "debug": true}', encoding="utf-8")
    loaded = load_config(cfg_path)
    assert loaded.max_file_bytes == 4096
    assert loaded.debug is True


def test_scan_pipeline_runs_registered_plugins_and_analyzer(tmp_path: Path) -> None:
    """Verify ScanPipeline dispatches detectors, sources, and analyzer."""
    project = tmp_path / "fake_app"
    project.mkdir()
    (project / "main.py").write_text("import os\n", encoding="utf-8")
    (project / ".env").write_text("LEGACY_FLAG=true\n", encoding="utf-8")

    registry = PluginRegistry()
    registry.register_detector("python", _StubPythonDetector())
    registry.register_source(FileKind.DOTENV, _StubEnvSource())
    assert registry.registered_languages() == ("python",)

    def _stub_analyzer(
        uses: tuple[VariableUse, ...],
        decls: tuple[VariableDeclaration, ...],
    ) -> tuple[Finding, ...]:
        declared = {d.name for d in decls}
        return tuple(
            Finding(
                variable_name=u.name,
                rule_id="R001",
                severity=Severity.ERROR,
                file_path=u.file_path,
                line_number=u.line_number,
                message="Used in code, not declared.",
                suggestion="Add variable to .env and .env.example.",
            )
            for u in uses
            if u.name not in declared
        )

    pipeline = ScanPipeline(registry=registry, analyzer=_stub_analyzer)
    result = pipeline.run(project)

    assert len(result.uses) == 1
    assert len(result.declarations) == 1
    assert result.report.scanned_files == 2
    assert len(result.report.findings) == 1
    assert result.report.findings[0].rule_id == "R001"
    assert result.report.findings[0].variable_name == "DATABASE_URL"
