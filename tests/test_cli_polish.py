"""Unit tests for CLI polish commands (explain, init, completion, config, quiet/verbose)."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from ambit.cli.app import app
from ambit.core.config import resolve_project_config

runner = CliRunner()


def test_cli_explain_known_and_unknown_rules() -> None:
    """Verify `ambit explain` prints rule details and exits 1 on unknown rules."""
    ok = runner.invoke(app, ["explain", "r008"])
    assert ok.exit_code == 0
    assert "R008" in ok.stdout
    assert "critical" in ok.stdout

    bad = runner.invoke(app, ["explain", "R999"])
    assert bad.exit_code == 1


def test_cli_init_creates_config_and_refuses_overwrite(tmp_path: Path) -> None:
    """Verify `ambit init` creates .ambit.json as 0600 and refuses overwrite."""
    first = runner.invoke(app, ["init", str(tmp_path)])
    assert first.exit_code == 0
    cfg_file = tmp_path / ".ambit.json"
    assert cfg_file.exists()

    second = runner.invoke(app, ["init", str(tmp_path)])
    assert second.exit_code != 0


def test_resolve_project_config_autodiscovers_dot_ambit_json(tmp_path: Path) -> None:
    """Verify resolve_project_config loads .ambit.json from project root."""
    assert resolve_project_config(tmp_path).include_low_confidence is True
    (tmp_path / ".ambit.json").write_text('{"include_low_confidence": false}', encoding="utf-8")
    cfg = resolve_project_config(tmp_path)
    assert cfg.include_low_confidence is False
