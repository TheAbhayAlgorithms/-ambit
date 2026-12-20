"""Exposure and leak-check orchestrator for R008-R013 and R016."""

from __future__ import annotations

from pathlib import Path

from ambit.analysis.confidence import filter_by_confidence
from ambit.analysis.engine import sort_findings
from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import Finding, VariableDeclaration, VariableUse
from ambit.exposure.client_prefix import check_r008_client_prefix_exposure
from ambit.exposure.defaults import check_r012_hardcoded_secret_defaults
from ambit.exposure.dockerfile_bake import check_r016_dockerfile_secret_baking
from ambit.exposure.env_dump import check_r013_env_dumps
from ambit.exposure.example_values import check_r011_example_real_values
from ambit.exposure.git_rules import (
    check_r009_tracked_env_files,
    check_r010_ungitignored_env_files,
)


def run_exposure_checks(
    root: Path,
    files: tuple[ScannedFile, ...],
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
    *,
    config: AmbitConfig | None = None,
) -> tuple[Finding, ...]:
    """Run all exposure and leak checks and return sorted findings."""
    cfg = config if config is not None else AmbitConfig()
    raw: list[Finding] = []
    raw.extend(check_r008_client_prefix_exposure(uses, declarations))
    raw.extend(check_r009_tracked_env_files(root, files))
    raw.extend(check_r010_ungitignored_env_files(root, files))
    raw.extend(check_r011_example_real_values(declarations))
    raw.extend(check_r012_hardcoded_secret_defaults(uses))
    raw.extend(check_r013_env_dumps(files, cfg))
    raw.extend(check_r016_dockerfile_secret_baking(declarations))

    filtered = list(filter_by_confidence(raw, cfg))
    return sort_findings(filtered)
