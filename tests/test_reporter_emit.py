"""Unit tests for outputguard-routed report emission and 0600 permissions."""

from __future__ import annotations

from pathlib import Path

import pytest

from ambit.core import ScanReport
from ambit.privacy import SecretLeakDetectedError, is_owner_only, output_guard
from ambit.reporters.emit import emit_report


def test_emit_report_writes_owner_only_and_blocks_leaks(tmp_path: Path) -> None:
    """Verify emit_report writes 0600 files and blocks any seen secret via OutputGuard."""
    report = ScanReport(root_name="app", scanned_files=1, skipped_files=0, findings=())
    out = tmp_path / "report.json"
    rendered = emit_report(report, fmt="json", output_path=out)
    assert out.exists()
    assert is_owner_only(out)
    assert "NOTICE:" in rendered

    canary = "CANARY_EMIT_9f3a"
    output_guard.register_seen(canary)
    try:
        leaked_report = ScanReport(root_name=canary, scanned_files=1, skipped_files=0, findings=())
        with pytest.raises(SecretLeakDetectedError):
            emit_report(leaked_report, fmt="json")
    finally:
        output_guard.clear()
