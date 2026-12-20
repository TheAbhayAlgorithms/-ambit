"""Core scanning, configuration, and pipeline models for Ambit."""

from __future__ import annotations

from ambit.core.config import AmbitConfig, load_config
from ambit.core.file_model import FileKind, ScannedFile, classify_file_kind, classify_language
from ambit.core.findings import (
    Finding,
    ScanReport,
    Severity,
    VariableDeclaration,
    VariableUse,
)
from ambit.core.ignores import DEFAULT_IGNORE_DIRS, IgnoreMatcher
from ambit.core.limits import (
    DEFAULT_MAX_FILE_BYTES,
    check_file_readable,
    is_binary_file,
    is_within_size_limit,
)
from ambit.core.pipeline import PipelineResult, ScanPipeline
from ambit.core.registry import DeclarationSource, LanguageDetector, PluginRegistry
from ambit.core.scope import (
    ScopeViolationError,
    ensure_within_root,
    is_credential_location,
    is_forbidden_root,
    validate_scan_root,
)
from ambit.core.symlinks import is_safe_path
from ambit.core.walker import WalkResult, walk_project

__all__ = [
    "DEFAULT_IGNORE_DIRS",
    "DEFAULT_MAX_FILE_BYTES",
    "AmbitConfig",
    "DeclarationSource",
    "FileKind",
    "Finding",
    "IgnoreMatcher",
    "LanguageDetector",
    "PipelineResult",
    "PluginRegistry",
    "ScanPipeline",
    "ScanReport",
    "ScannedFile",
    "ScopeViolationError",
    "Severity",
    "VariableDeclaration",
    "VariableUse",
    "WalkResult",
    "check_file_readable",
    "classify_file_kind",
    "classify_language",
    "ensure_within_root",
    "is_binary_file",
    "is_credential_location",
    "is_forbidden_root",
    "is_safe_path",
    "is_within_size_limit",
    "load_config",
    "validate_scan_root",
    "walk_project",
]
