"""Unit tests for the SARIF 2.1.0 reporter."""

from __future__ import annotations

import json

from ambit.core import Finding, ScanReport, Severity
from ambit.reporters.sarif import SarifReporter


def test_sarif_reporter_outputs_valid_sarif_2_1_0() -> None:
    """Verify SarifReporter emits SARIF 2.1.0 schema with rules and locations."""
    report = ScanReport(
        root_name="app",
        scanned_files=1,
        skipped_files=0,
        findings=(
            Finding(
                variable_name="NEXT_PUBLIC_ADMIN_SECRET",
                rule_id="R008",
                severity=Severity.CRITICAL,
                file_path=".env.local",
                line_number=5,
                message="Client-exposed secret prefix.",
                suggestion="Remove client prefix.",
            ),
        ),
    )
    parsed = json.loads(SarifReporter().render(report))
    assert parsed["version"] == "2.1.0"
    assert parsed["properties"]["notice"].startswith("NOTICE:")
    run = parsed["runs"][0]
    assert run["tool"]["driver"]["name"] == "Ambit"
    assert run["results"][0]["ruleId"] == "R008"
    assert run["results"][0]["level"] == "error"
    assert run["results"][0]["locations"][0]["physicalLocation"]["region"]["startLine"] == 5
