"""Common reporter protocol and privacy notice header."""

from __future__ import annotations

from typing import Protocol

from ambit.core.findings import ScanReport

REPORT_NOTICE = (
    "NOTICE: This Ambit report contains environment variable names and file paths "
    "(never raw secret values). Review before sharing externally."
)


class ReportFormatter(Protocol):
    """Protocol for rendering a ``ScanReport`` into text."""

    def render(self, report: ScanReport) -> str:
        """Render ``report`` into a string without raw values."""
