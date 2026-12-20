"""Canary tests for all Phase 9 reporters, CLI commands, and crash paths."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from ambit.cli.app import app
from ambit.privacy import output_guard, sanitise_exception
from ambit.registry_factory import build_default_pipeline
from ambit.reporters import get_reporter
from canary import assert_no_canary_in_text, create_canary_project

runner = CliRunner()


def test_canary_all_report_formats(tmp_path: Path) -> None:
    """Verify terminal, JSON, Markdown, and SARIF reporters never leak canaries."""
    project = create_canary_project(tmp_path, suffix="rep_9f3a")
    output_guard.clear()
    try:
        result = build_default_pipeline().run(project.root)
        for fmt in ("terminal", "json", "markdown", "sarif"):
            rendered = get_reporter(fmt).render(result.report)
            assert_no_canary_in_text(rendered, project.canaries)
    finally:
        output_guard.clear()


def test_canary_cli_scan_check_and_baseline(tmp_path: Path) -> None:
    """Verify scan, check, and baseline CLI outputs never leak canaries."""
    project = create_canary_project(tmp_path, suffix="cli_9f3b")
    output_guard.clear()
    try:
        for fmt in ("terminal", "json", "markdown", "sarif"):
            r_scan = runner.invoke(app, ["scan", str(project.root), "--format", fmt])
            assert r_scan.exit_code == 0
            assert_no_canary_in_text(r_scan.stdout, project.canaries)

        r_check = runner.invoke(app, ["check", str(project.root), "--fail-on", "error"])
        assert_no_canary_in_text(r_check.stdout, project.canaries)

        base_path = tmp_path / "base.json"
        r_base = runner.invoke(app, ["baseline", str(project.root), "--output", str(base_path)])
        assert r_base.exit_code == 0
        assert_no_canary_in_text(base_path.read_text(encoding="utf-8"), project.canaries)
    finally:
        output_guard.clear()


def test_canary_forced_crash_and_malformed_inputs(tmp_path: Path) -> None:
    """Verify forced crashes and malformed inputs never leak planted canaries."""
    project = create_canary_project(tmp_path, suffix="crash_9f3c")
    (project.root / "bad.yml").write_text("services: [unclosed\n", encoding="utf-8")
    (project.root / "bad.py").write_text("def broken(:\n", encoding="utf-8")

    output_guard.clear()
    try:
        for canary in project.canaries:
            output_guard.register_seen(canary)
            forced = RuntimeError(f"unexpected failure near {canary}")
            safe_err = sanitise_exception(forced)
            assert_no_canary_in_text(safe_err, project.canaries)

        r_scan = runner.invoke(app, ["scan", str(project.root), "--format", "json"])
        assert r_scan.exit_code == 0
        assert_no_canary_in_text(r_scan.stdout, project.canaries)
    finally:
        output_guard.clear()
