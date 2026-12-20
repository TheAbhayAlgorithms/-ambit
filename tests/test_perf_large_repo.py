"""Performance test on a large generated fake repository."""

from __future__ import annotations

import time
from pathlib import Path

from ambit.privacy import output_guard
from ambit.registry_factory import build_default_pipeline


def test_large_generated_repo_scans_within_budget(tmp_path: Path) -> None:
    """Verify scanning 200 generated source files completes quickly."""
    repo = tmp_path / "large_fake_repo"
    repo.mkdir()
    (repo / ".env").write_text("SHARED_KEY=CANARY_PERF_9f3a\n", encoding="utf-8")

    for idx in range(200):
        sub = repo / f"pkg_{idx // 20}"
        sub.mkdir(exist_ok=True)
        (sub / f"mod_{idx}.py").write_text(
            f'import os\nVAL = os.getenv("SHARED_KEY")\nOPT = os.getenv("OPT_{idx}", "1")\n',
            encoding="utf-8",
        )

    output_guard.clear()
    try:
        start = time.monotonic()
        result = build_default_pipeline().run(repo)
        elapsed = time.monotonic() - start
        assert result.report.scanned_files == 201
        assert elapsed < 10.0
    finally:
        output_guard.clear()
