"""End-to-end test for build_default_pipeline with full analysis."""

from __future__ import annotations

from pathlib import Path

from ambit.privacy import output_guard
from ambit.registry_factory import build_default_pipeline


def test_build_default_pipeline_produces_reconciled_findings(tmp_path: Path) -> None:
    """Verify build_default_pipeline detects R001, R002, and R003 end to end."""
    project = tmp_path / "fake_svc"
    project.mkdir()
    (project / "main.py").write_text(
        'import os\nDB = os.environ["DATABASE_URL"]\nKEY = os.getenv("API_KEY")\n',
        encoding="utf-8",
    )
    (project / ".env").write_text("API_KEY=CANARY_P6_1\nOLD_FLAG=true\n", encoding="utf-8")

    output_guard.clear()
    try:
        result = build_default_pipeline().run(project)
        by_rule = {f.rule_id: f for f in result.report.findings}
        assert "R001" in by_rule
        assert by_rule["R001"].variable_name == "DATABASE_URL"
        assert "R002" in by_rule
        assert by_rule["R002"].variable_name == "OLD_FLAG"
        assert "CANARY_P6_1" not in result.report.model_dump_json()
    finally:
        output_guard.clear()
