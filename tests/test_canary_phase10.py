"""Canary tests for Phase 10 CLI polish commands (explain, init, completion, config)."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from ambit.cli.app import app
from ambit.privacy import output_guard
from canary import assert_no_canary_in_text, create_canary_project

runner = CliRunner()


def test_canary_cli_polish_commands(tmp_path: Path) -> None:
    """Verify explain, init, completion, and --config never leak planted canaries."""
    project = create_canary_project(tmp_path, suffix="p10_9f3a")
    output_guard.clear()
    try:
        r_init = runner.invoke(app, ["init", str(project.root)])
        assert r_init.exit_code == 0
        assert_no_canary_in_text(r_init.stdout, project.canaries)

        r_exp = runner.invoke(app, ["explain", "R001"])
        assert r_exp.exit_code == 0
        assert_no_canary_in_text(r_exp.stdout, project.canaries)

        r_comp = runner.invoke(app, ["completion", "bash"])
        assert r_comp.exit_code == 0
        assert_no_canary_in_text(r_comp.stdout, project.canaries)

        r_scan = runner.invoke(
            app,
            ["--config", str(project.root / ".ambit.json"), "scan", str(project.root)],
        )
        assert r_scan.exit_code == 0
        assert_no_canary_in_text(r_scan.stdout, project.canaries)
    finally:
        output_guard.clear()
