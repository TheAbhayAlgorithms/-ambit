"""Unit tests for the Markdown reporter."""

from __future__ import annotations

from ambit.core import Finding, ScanReport, Severity
from ambit.reporters.markdown import MarkdownReporter


def test_markdown_reporter_renders_table_and_notice() -> None:
    """Verify MarkdownReporter includes privacy notice and finding rows."""
    report = ScanReport(
        root_name="svc",
        scanned_files=3,
        skipped_files=1,
        findings=(
            Finding(
                variable_name="PORT",
                rule_id="R002",
                severity=Severity.WARNING,
                file_path=".env",
                line_number=2,
                message="Unused",
                suggestion="Remove PORT",
            ),
        ),
    )
    md = MarkdownReporter().render(report)
    assert "NOTICE:" in md
    assert "| `R002` | warning | `PORT` | `.env:2` |" in md
