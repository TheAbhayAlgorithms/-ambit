"""Markdown reporter for ``ScanReport``."""

from __future__ import annotations

from ambit.core.findings import ScanReport
from ambit.reporters.base import REPORT_NOTICE


class MarkdownReporter:
    """Render a ``ScanReport`` as a Markdown summary and table."""

    def render(self, report: ScanReport) -> str:
        """Serialize ``report`` to Markdown."""
        lines = [
            f"# Ambit Audit Report: `{report.root_name}`",
            "",
            f"> {REPORT_NOTICE}",
            "",
            (
                f"- **Scanned files**: {report.scanned_files}\n"
                f"- **Skipped files**: {report.skipped_files}\n"
                f"- **Findings**: {len(report.findings)}"
            ),
            "",
        ]
        if not report.findings:
            lines.append("No findings detected.")
            return "\n".join(lines) + "\n"

        lines.extend(
            [
                "| Rule | Severity | Variable | Location | Message | Suggestion |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for f in report.findings:
            loc = f"`{f.file_path}:{f.line_number}`"
            lines.append(
                f"| `{f.rule_id}` | {f.severity.value} | `{f.variable_name}` "
                f"| {loc} | {f.message} | {f.suggestion} |"
            )
        return "\n".join(lines) + "\n"
