"""Unit tests for the Rich terminal reporter."""

from __future__ import annotations

from ambit.core import Finding, ScanReport, Severity
from ambit.reporters.terminal import TerminalReporter


def test_terminal_reporter_renders_findings_and_empty_state() -> None:
    """Verify TerminalReporter renders header notice, table rows, and empty state."""
    empty = ScanReport(root_name="app", scanned_files=2, skipped_files=0, findings=())
    empty_out = TerminalReporter().render(empty)
    assert "NOTICE:" in empty_out
    assert "No findings detected." in empty_out

    report = ScanReport(
        root_name="app",
        scanned_files=2,
        skipped_files=0,
        findings=(
            Finding(
                variable_name="DATABASE_URL",
                rule_id="R001",
                severity=Severity.ERROR,
                file_path="db.py",
                line_number=12,
                message="Used in code, not declared anywhere.",
                suggestion="Declare DATABASE_URL.",
            ),
        ),
    )
    out = TerminalReporter().render(report)
    assert "R001" in out
    assert "DATABASE_URL" in out
    assert "db.py:12" in out
