"""Self-scan test verifying Ambit runs cleanly on its own repository."""

from __future__ import annotations

from pathlib import Path

from ambit.core import Severity
from ambit.privacy import output_guard
from ambit.registry_factory import build_default_pipeline


def test_ambit_scans_own_repository_without_critical_or_error_findings() -> None:
    """Verify running Ambit on its own repo produces no CRITICAL/ERROR findings."""
    repo_root = Path(__file__).resolve().parent.parent
    output_guard.clear()
    try:
        result = build_default_pipeline().run(repo_root)
        assert result.report.scanned_files >= 50
        severe = [
            f
            for f in result.report.findings
            if f.severity in {Severity.CRITICAL, Severity.ERROR}
        ]
        assert severe == []
    finally:
        output_guard.clear()
