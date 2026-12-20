"""Unit tests for the JSON reporter."""

from __future__ import annotations

import json

from ambit.core import Finding, ScanReport, Severity
from ambit.reporters.json_reporter import JsonReporter


def test_json_reporter_outputs_valid_json_with_notice() -> None:
    """Verify JsonReporter includes the privacy notice and structured findings."""
    report = ScanReport(
        root_name="app",
        scanned_files=1,
        skipped_files=0,
        findings=(
            Finding(
                variable_name="API_KEY",
                rule_id="R001",
                severity=Severity.ERROR,
                file_path="a.py",
                line_number=3,
                message="Missing",
                suggestion="Add API_KEY",
            ),
        ),
    )
    parsed = json.loads(JsonReporter().render(report))
    assert parsed["notice"].startswith("NOTICE:")
    assert parsed["findings"][0]["variable_name"] == "API_KEY"
