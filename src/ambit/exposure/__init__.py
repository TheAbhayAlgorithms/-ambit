"""Exposure and leak detection rules for Ambit."""

from __future__ import annotations

from ambit.exposure.client_prefix import check_r008_client_prefix_exposure
from ambit.exposure.defaults import check_r012_hardcoded_secret_defaults
from ambit.exposure.dockerfile_bake import check_r016_dockerfile_secret_baking
from ambit.exposure.engine import run_exposure_checks
from ambit.exposure.env_dump import check_r013_env_dumps
from ambit.exposure.example_values import check_r011_example_real_values
from ambit.exposure.git_index import list_git_tracked_files
from ambit.exposure.git_rules import (
    check_r009_tracked_env_files,
    check_r010_ungitignored_env_files,
)
from ambit.exposure.secrets import SECRET_NAME_TOKENS, is_secret_looking_name

__all__ = [
    "SECRET_NAME_TOKENS",
    "check_r008_client_prefix_exposure",
    "check_r009_tracked_env_files",
    "check_r010_ungitignored_env_files",
    "check_r011_example_real_values",
    "check_r012_hardcoded_secret_defaults",
    "check_r013_env_dumps",
    "check_r016_dockerfile_secret_baking",
    "is_secret_looking_name",
    "list_git_tracked_files",
    "run_exposure_checks",
]
