"""Unit tests for the ``ambit doctor`` command."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner

from ambit.cli.app import app

runner = CliRunner()


def test_doctor_passes_under_normal_privileges(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify `ambit doctor` passes all privacy checks for a standard user."""
    monkeypatch.setattr("ambit.cli.doctor.is_elevated", lambda: False)
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    assert "[PASS] elevated_rights_refusal" in result.stdout
    assert "[PASS] outputguard_tripwire" in result.stdout
    assert "[PASS] netguard_tripwire" in result.stdout
    assert "[PASS] owner_only_permissions" in result.stdout
    assert "[PASS] pinned_grammars" in result.stdout


def test_doctor_fails_when_elevated(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify `ambit doctor` exits non-zero when running as root/admin."""
    monkeypatch.setattr("ambit.cli.doctor.is_elevated", lambda: True)
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 1
    assert "[FAIL] elevated_rights_refusal" in result.stdout
