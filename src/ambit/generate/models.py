"""Value-blind model for generated output files."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class GeneratedFile(BaseModel):
    """Represents a generated artifact before or after safe disk write."""

    model_config = ConfigDict(frozen=True)

    target_hint: str
    rendered_text: str
    variable_count: int = Field(ge=0)
