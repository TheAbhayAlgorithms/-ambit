"""Typed configuration model for Ambit scans."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from ambit.core.limits import DEFAULT_MAX_FILE_BYTES


class AmbitConfig(BaseModel):
    """Validated runtime configuration for Ambit."""

    model_config = ConfigDict(frozen=True)

    max_file_bytes: int = Field(default=DEFAULT_MAX_FILE_BYTES, ge=1)
    follow_symlinks: bool = False
    ignore_patterns: tuple[str, ...] = ()
    include_low_confidence: bool = True
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    fail_on: Optional[str] = None
    debug: bool = False
    per_file_timeout_seconds: float = Field(default=5.0, gt=0.0)
    max_syntax_depth: int = Field(default=256, ge=16)


def load_config(path: Path | None = None) -> AmbitConfig:
    """Load an ``AmbitConfig`` from a JSON file, or return defaults."""
    if path is None:
        return AmbitConfig()
    data = json.loads(path.read_text(encoding="utf-8"))
    return AmbitConfig.model_validate(data)


def resolve_project_config(
    project_root: Path,
    explicit_path: Path | None = None,
) -> AmbitConfig:
    """Load explicit config, or auto-discover ``.ambit.json`` inside ``project_root``."""
    if explicit_path is not None:
        return load_config(explicit_path)
    candidate = project_root / ".ambit.json"
    if candidate.is_file() and not candidate.is_symlink():
        return load_config(candidate)
    return AmbitConfig()
