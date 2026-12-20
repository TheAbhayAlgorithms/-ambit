"""JSON reporter for ``ScanReport``."""

from __future__ import annotations

import json

from ambit.core.findings import ScanReport
from ambit.reporters.base import REPORT_NOTICE


class JsonReporter:
    """Render a ``ScanReport`` as structured JSON with a privacy notice."""

    def render(self, report: ScanReport) -> str:
        """Serialize ``report`` to formatted JSON."""
        payload = {
            "notice": REPORT_NOTICE,
            **report.model_dump(mode="json"),
        }
        return json.dumps(payload, indent=2) + "\n"
