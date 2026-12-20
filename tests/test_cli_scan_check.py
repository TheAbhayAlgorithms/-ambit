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
