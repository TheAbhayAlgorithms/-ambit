"""Rich terminal reporter for ``ScanReport``."""

from __future__ import annotations

import io

from rich.console import Console
from rich.table import Table

from ambit.core.findings import ScanReport
from ambit.reporters.base import REPORT_NOTICE


class TerminalReporter:
    """Render a ``ScanReport`` as a Rich table string."""

    def render(self, report: ScanReport) -> str:
        """Render ``report`` into a terminal-friendly table."""
        buf = io.StringIO()
        console = Console(file=buf, force_terminal=False, width=120)
        console.print(REPORT_NOTICE)
        console.print(
            f"Project: {report.root_name} | Scanned: {report.scanned_files} | "
            f"Skipped: {report.skipped_files} | Findings: {len(report.findings)}"
        )
        if not report.findings:
            console.print("No findings detected.")
            return buf.getvalue()

        table = Table(show_header=True, header_style="bold")
        table.add_column("Rule")
        table.add_column("Severity")
        table.add_column("Variable")
        table.add_column("Location")
        table.add_column("Message")
        table.add_column("Suggestion")

        for finding in report.findings:
            loc = f"{finding.file_path}:{finding.line_number}"
            table.add_row(
                finding.rule_id,
                finding.severity.value,
                finding.variable_name,
                loc,
                finding.message,
                finding.suggestion,
            )
        console.print(table)
        return buf.getvalue()
