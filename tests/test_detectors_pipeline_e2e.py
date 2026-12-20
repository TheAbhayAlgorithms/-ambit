"""End-to-end pipeline test across multiple languages."""

from __future__ import annotations

from pathlib import Path

from ambit.core import PluginRegistry, ScanPipeline
from ambit.detectors import register_default_detectors


def test_pipeline_detects_env_uses_across_languages(tmp_path: Path) -> None:
    """Verify ScanPipeline extracts variable uses across Python, TS, Go, and Shell."""
    project = tmp_path / "polyglot_fake"
    project.mkdir()
    (project / "api.py").write_text('import os\nDB = os.getenv("PY_DB")\n', encoding="utf-8")
    (project / "web.ts").write_text("export const x = process.env.TS_URL;\n", encoding="utf-8")
    (project / "svc.go").write_text(
        'package main\nfunc f(){ _ = os.Getenv("GO_KEY") }\n',
        encoding="utf-8",
    )
    (project / "run.sh").write_text('echo "$SH_TOKEN"\n', encoding="utf-8")

    registry = register_default_detectors(PluginRegistry())
    result = ScanPipeline(registry=registry).run(project)

    names = {u.name for u in result.uses}
    assert names == {"PY_DB", "TS_URL", "GO_KEY", "SH_TOKEN"}
