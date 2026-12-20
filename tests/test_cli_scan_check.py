"""Unit tests for ``ambit scan``, ``ambit check``, and ``ambit baseline``."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from ambit.cli.app import app

runner = CliRunner()


def test_cli_scan_check_and_baseline_workflow(tmp_path: Path) -> None:
    """Verify scan, baseline, and check with --fail-on and --baseline."""
    project = tmp_path / "fake_ci_proj"
    project.mkdir()
    (project / "app.py").write_text(
        'import os\nDB = os.environ["DATABASE_URL"]\n',
        encoding="utf-8",
    )

    scan_json = runner.invoke(app, ["scan", str(project), "--format", "json"])
    assert scan_json.exit_code == 0
    parsed = json.loads(scan_json.stdout)
    assert parsed["findings"][0]["rule_id"] == "R001"

    fail_check = runner.invoke(app, ["check", str(project), "--fail-on", "error"])
    assert fail_check.exit_code == 1

    base_file = tmp_path / "baseline.json"
    base_res = runner.invoke(app, ["baseline", str(project), "--output", str(base_file)])
    assert base_res.exit_code == 0
    assert base_file.exists()

    pass_check = runner.invoke(
        app,
        ["check", str(project), "--fail-on", "error", "--baseline", str(base_file)],
    )
    assert pass_check.exit_code == 0


def test_cli_scan_hide_low_confidence(tmp_path: Path) -> None:
    """Verify --hide-low-confidence excludes low-confidence findings."""
    project = tmp_path / "fake_low_conf"
    project.mkdir()
    (project / "app.py").write_text(
        'import os\nDB = os.environ["DATABASE_URL"]\n',
        encoding="utf-8",
    )
    res = runner.invoke(app, ["scan", str(project), "--hide-low-confidence", "--format", "json"])
    assert res.exit_code == 0
    assert '"DATABASE_URL"' in res.stdout


def test_cli_diff_compares_keys_only(tmp_path: Path) -> None:
    """Verify `ambit diff` compares key names without printing values."""
    a = tmp_path / ".env.dev"
    a.write_text("COMMON=CANARY_A\nDEV_ONLY=CANARY_B\n", encoding="utf-8")
    b = tmp_path / ".env.prod"
    b.write_text("COMMON=CANARY_C\nPROD_ONLY=CANARY_D\n", encoding="utf-8")

    res = runner.invoke(app, ["diff", str(a), str(b)])
    assert res.exit_code == 0
    assert "DEV_ONLY" in res.stdout
    assert "PROD_ONLY" in res.stdout
    assert "CANARY_" not in res.stdout
