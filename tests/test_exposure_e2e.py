"""End-to-end integration tests for Phase 7 exposure checks."""

from __future__ import annotations

from pathlib import Path

from ambit.privacy import output_guard
from ambit.registry_factory import build_default_pipeline


def test_default_pipeline_flags_exposure_rules_r008_r012_r013_r016(tmp_path: Path) -> None:
    """Verify build_default_pipeline detects exposure findings end to end."""
    project = tmp_path / "exposed_app"
    project.mkdir()
    (project / ".env").write_text("NEXT_PUBLIC_ADMIN_SECRET=CANARY_E2E_7\n", encoding="utf-8")
    (project / ".env.example").write_text(
        "STRIPE_KEY=sk_live_CANARY_E2E_7_token_12345\n",
        encoding="utf-8",
    )
    (project / "app.py").write_text(
        'import os\nKEY = os.getenv("JWT_SECRET", "CANARY_DEFAULT_7")\nprint(os.environ)\n',
        encoding="utf-8",
    )
    (project / "Dockerfile").write_text(
        "FROM alpine\nENV API_SECRET=CANARY_DOCK_7\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        result = build_default_pipeline().run(project)
        rules = {f.rule_id for f in result.report.findings}
        assert {"R008", "R011", "R012", "R013", "R016"} <= rules
        json_out = result.report.model_dump_json()
        for canary in ("CANARY_E2E_7", "CANARY_DEFAULT_7", "CANARY_DOCK_7"):
            assert canary not in json_out
    finally:
        output_guard.clear()
