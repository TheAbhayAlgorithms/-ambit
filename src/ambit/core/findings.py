"""Value-blind variable, finding, and report Pydantic models."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from ambit.valueblind.models import ValueMeta


class Severity(str, Enum):
    """Finding severity levels ordered from informational to critical."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class VariableUse(BaseModel):
    """Detected environment variable usage in source code (no default values)."""

    model_config = ConfigDict(frozen=True)

    name: str
    file_path: str
    line_number: int = Field(ge=1)
    access_style: str
    has_default: bool = False
    is_dynamic: bool = False
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class VariableDeclaration(BaseModel):
    """Declared environment variable key from config or dotenv (no raw values)."""

    model_config = ConfigDict(frozen=True)

    name: str
    source_kind: str
    file_path: str
    line_number: int = Field(ge=1)
    meta: Optional[ValueMeta] = None


class Finding(BaseModel):
    """Value-blind audit finding with no source excerpts or raw values."""

    model_config = ConfigDict(frozen=True)

    variable_name: str
    rule_id: str
    severity: Severity
    file_path: str
    line_number: int = Field(ge=0)
    message: str
    suggestion: str
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class ScanReport(BaseModel):
    """Top-level value-blind scan report."""

    model_config = ConfigDict(frozen=True)

    root_name: str
    scanned_files: int = Field(ge=0)
    skipped_files: int = Field(ge=0)
    findings: tuple[Finding, ...] = ()
