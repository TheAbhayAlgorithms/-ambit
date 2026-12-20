"""Unit tests for the Phase 1 CLI version command and value-safe logger."""

from __future__ import annotations

from typer.testing import CliRunner

from ambit import __version__
from ambit.cli.app import app
from ambit.logger import AmbitLogger

runner = CliRunner()


def test_cli_version_command() -> None:
    """Verify that `ambit version` outputs the expected version string."""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == f"ambit {__version__}"


def test_logger_omits_paths_without_debug() -> None:
    """Verify that file paths are withheld when debug mode is disabled."""
    logger = AmbitLogger(debug=False)
    line = logger.log_event(
        "SCAN_DONE",
        counts={"files": 3, "findings": 1},
        debug_path="fake/project/.env.example",
    )
    assert "code=SCAN_DONE" in line
    assert "counts=[files=3,findings=1]" in line
    assert "fake/project/.env.example" not in line


def test_logger_includes_path_with_debug() -> None:
    """Verify that file paths are included only when debug mode is enabled."""
    logger = AmbitLogger(debug=True)
    line = logger.log_event(
        "FILE_SKIPPED",
        counts={"skipped": 1},
        debug_path="fake/project/large.bin",
    )
    assert "code=FILE_SKIPPED" in line
    assert "counts=[skipped=1]" in line
    assert "path=fake/project/large.bin" in line
