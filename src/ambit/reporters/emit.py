"""Report format dispatcher routed through OutputGuard."""

from __future__ import annotations

from pathlib import Path

from ambit.core.findings import ScanReport
from ambit.privacy import OWNER_ONLY_FILE_MODE, output_guard, validate_safe_output_path
from ambit.reporters.base import ReportFormatter
from ambit.reporters.json_reporter import JsonReporter
from ambit.reporters.markdown import MarkdownReporter
from ambit.reporters.sarif import SarifReporter
from ambit.reporters.terminal import TerminalReporter

_FORMATTERS: dict[str, ReportFormatter] = {
    "terminal": TerminalReporter(),
    "json": JsonReporter(),
    "markdown": MarkdownReporter(),
    "sarif": SarifReporter(),
}


def get_reporter(fmt: str) -> ReportFormatter:
    """Return the reporter for ``fmt`` (terminal, json, markdown, or sarif)."""
    normalized = fmt.strip().lower()
    if normalized not in _FORMATTERS:
        raise ValueError(f"Unsupported report format: {fmt}")
    return _FORMATTERS[normalized]


def emit_report(
    report: ScanReport,
    *,
    fmt: str = "terminal",
    output_path: Path | None = None,
) -> str:
    """Render ``report`` and emit it through ``OutputGuard``."""
    rendered = get_reporter(fmt).render(report)
    if output_path is not None:
        validate_safe_output_path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_guard.write_file(output_path, rendered, mode=OWNER_ONLY_FILE_MODE)
    else:
        output_guard.emit_stdout(rendered)
    return rendered
