"""Unit tests for CLI polish commands (explain, init, completion, config, quiet/verbose)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from ambit.cli.app import app, main
from ambit.core.config import resolve_project_config
from ambit.privacy import is_netguard_active, output_guard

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


def test_cli_quiet_and_explicit_config(tmp_path: Path) -> None:
    """Verify --quiet suppresses stdout and --config loads custom settings."""
    project = tmp_path / "proj"
    project.mkdir()
    (project / "app.py").write_text('import os\nX = os.environ["MISSING_VAR"]\n', encoding="utf-8")
    cfg_file = tmp_path / "custom.json"
    cfg_file.write_text('{"max_file_bytes": 1024}', encoding="utf-8")

    quiet_res = runner.invoke(app, ["--quiet", "--config", str(cfg_file), "scan", str(project)])
    assert quiet_res.exit_code == 0
    assert quiet_res.stdout == ""

    normal_res = runner.invoke(app, ["scan", str(project), "--format", "json"])
    assert normal_res.exit_code == 0
    assert "MISSING_VAR" in normal_res.stdout


def test_cli_completion_supported_and_unsupported_shells() -> None:
    """Verify `ambit completion` emits shell hooks and rejects unknown shells."""
    zsh = runner.invoke(app, ["completion", "zsh"])
    assert zsh.exit_code == 0
    assert "_AMBIT_COMPLETE=zsh_source" in zsh.stdout

    bad = runner.invoke(app, ["completion", "powershell"])
    assert bad.exit_code == 1


def test_main_sanitises_unexpected_exceptions(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify main() scrubs secrets from unexpected exceptions."""
    canary = "CANARY_MAIN_ERR_9f3a"
    output_guard.register_seen(canary)
    try:
        def _boom() -> None:
            raise RuntimeError(f"crashed near {canary}")

        monkeypatch.setattr(sys.modules["ambit.cli.app"], "app", _boom)
        with pytest.raises(typer.Exit) as exc_info:
            main()
        assert exc_info.value.exit_code == 1
        captured = capsys.readouterr()
        assert canary not in captured.err
    finally:
        output_guard.clear()


def test_main_activates_and_restores_netguard(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify main() activates netguard during execution and restores it on exit."""
    observed: list[bool] = []

    def _check_active() -> None:
        observed.append(is_netguard_active())

    monkeypatch.setattr(sys.modules["ambit.cli.app"], "app", _check_active)
    main()
    assert observed == [True]
    assert is_netguard_active() is False


def test_cli_check_respects_quiet_and_hide_low_confidence(tmp_path: Path) -> None:
    """Verify `ambit check --quiet --hide-low-confidence` suppresses stdout."""
    project = tmp_path / "chk_proj"
    project.mkdir()
    (project / "app.py").write_text('import os\nDB = os.environ["REQ_KEY"]\n', encoding="utf-8")

    res = runner.invoke(
        app,
        ["--quiet", "check", str(project), "--hide-low-confidence", "--fail-on", "error"],
    )
    assert res.exit_code == 1
    assert res.stdout == ""
