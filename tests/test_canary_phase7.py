"""Canary tests proving R008-R013 and R016 never print or store secret values."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ambit.privacy import output_guard
from ambit.registry_factory import build_default_pipeline
from canary import assert_no_canary_in_text


def test_canary_never_leaks_across_all_exposure_rules(tmp_path: Path) -> None:
    """Verify planted canaries in every exposure scenario never reach findings."""
    repo = tmp_path / "canary_exposed_repo"
    repo.mkdir()
    subprocess.run(["git", "-C", str(repo), "init"], check=True, capture_output=True)

    c_env = "CANARY_R009_9f3a"
    c_ex = "sk_live_CANARY_R011_9f3a_123456"
    c_def = "CANARY_R012_9f3a"
    c_dock = "CANARY_R016_9f3a"

    (repo / ".env").write_text(f"NEXT_PUBLIC_DB_SECRET={c_env}\n", encoding="utf-8")
    (repo / ".env.example").write_text(f"API_TOKEN={c_ex}\n", encoding="utf-8")
    (repo / "app.py").write_text(
        f'import os\nx = os.getenv("AUTH_SECRET", "{c_def}")\nprint(os.environ)\n',
        encoding="utf-8",
    )
    (repo / "Dockerfile").write_text(f"FROM alpine\nENV DB_PASSWORD={c_dock}\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", ".env"], check=True, capture_output=True)

    output_guard.clear()
    try:
        result = build_default_pipeline().run(repo)
        canaries = (c_env, c_ex, c_def, c_dock)
        assert_no_canary_in_text(result.report.model_dump_json(), canaries)
        assert_no_canary_in_text(repr(result.report), canaries)
    finally:
        output_guard.clear()
