"""Structural tests proving reportable types cannot hold raw value text."""

from __future__ import annotations

import dataclasses
import inspect

from ambit.core import Finding, ScannedFile, ScanReport, VariableDeclaration, VariableUse
from ambit.generate import GeneratedFile
from ambit.logger import AmbitLogger
from ambit.valueblind.models import LengthBucket, TokenEntry, ValueMeta, ValueShape

_FORBIDDEN_FIELD_NAMES = frozenset(
    {
        "value",
        "raw_value",
        "raw",
        "secret",
        "default",
        "default_value",
        "excerpt",
        "source_line",
        "line_text",
        "content",
    }
)


def test_value_meta_has_no_string_or_value_fields() -> None:
    """Verify ValueMeta contains only booleans and bounded enum flags."""
    allowed_types = {bool, ValueShape, LengthBucket}
    for field in dataclasses.fields(ValueMeta):
        assert field.name not in _FORBIDDEN_FIELD_NAMES
        assert field.type in {"bool", "ValueShape", "LengthBucket"} or field.type in allowed_types


def test_token_entry_has_no_value_field() -> None:
    """Verify TokenEntry exposes only key, line_number, and ValueMeta."""
    field_names = {f.name for f in dataclasses.fields(TokenEntry)}
    assert field_names == {"key", "line_number", "meta"}
    assert field_names.isdisjoint(_FORBIDDEN_FIELD_NAMES)


def test_logger_signature_has_no_value_parameter() -> None:
    """Verify AmbitLogger.log_event accepts only code, counts, debug_path, and level."""
    sig = inspect.signature(AmbitLogger.log_event)
    param_names = set(sig.parameters) - {"self"}
    assert param_names == {"code", "counts", "debug_path", "level"}
    assert param_names.isdisjoint(_FORBIDDEN_FIELD_NAMES)


def test_core_pydantic_models_have_no_value_or_excerpt_fields() -> None:
    """Verify core reportable Pydantic models cannot hold values or code excerpts."""
    for model_cls in (
        ScannedFile,
        VariableUse,
        VariableDeclaration,
        Finding,
        ScanReport,
        GeneratedFile,
    ):
        field_names = set(model_cls.model_fields)
        assert field_names.isdisjoint(_FORBIDDEN_FIELD_NAMES), (
            f"{model_cls.__name__} has forbidden value-like fields"
        )
