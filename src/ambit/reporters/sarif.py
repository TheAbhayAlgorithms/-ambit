"""SARIF 2.1.0 reporter for GitHub code scanning and CI integration."""

from __future__ import annotations

import json
from typing import Any

from ambit import __version__
from ambit.analysis.catalog import get_rule_spec
from ambit.core.findings import ScanReport, Severity
from ambit.reporters.base import REPORT_NOTICE

_SARIF_LEVEL: dict[Severity, str] = {
    Severity.CRITICAL: "error",
    Severity.ERROR: "error",
    Severity.WARNING: "warning",
    Severity.INFO: "note",
}


class SarifReporter:
    """Render a ``ScanReport`` as SARIF 2.1.0 JSON."""

    def render(self, report: ScanReport) -> str:
        """Serialize ``report`` to SARIF 2.1.0."""
        rule_ids = sorted({f.rule_id for f in report.findings})
        rules: list[dict[str, Any]] = []
        for rid in rule_ids:
            spec = get_rule_spec(rid)
            rules.append(
                {
                    "id": rid,
                    "name": spec.title if spec else rid,
                    "shortDescription": {"text": spec.summary if spec else rid},
                }
            )

        results: list[dict[str, Any]] = []
        for f in report.findings:
            results.append(
                {
                    "ruleId": f.rule_id,
                    "level": _SARIF_LEVEL[f.severity],
                    "message": {"text": f"[{f.variable_name}] {f.message} {f.suggestion}"},
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {"uri": f.file_path},
                                "region": {"startLine": max(1, f.line_number)},
                            }
                        }
                    ],
                }
            )

        sarif: dict[str, Any] = {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "properties": {"notice": REPORT_NOTICE},
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "Ambit",
                            "version": __version__,
                            "rules": rules,
                        }
                    },
                    "results": results,
                }
            ],
        }
        return json.dumps(sarif, indent=2) + "\n"
