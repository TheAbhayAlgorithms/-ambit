"""Reconciliation engine and audit rules for Ambit."""

from __future__ import annotations

from ambit.analysis.catalog import RULE_CATALOG, RuleSpec, get_rule_spec
from ambit.analysis.confidence import (
    LOW_CONFIDENCE_THRESHOLD,
    filter_by_confidence,
    is_low_confidence,
)
from ambit.analysis.diff import EnvKeyDiff, diff_env_keys
from ambit.analysis.drift import check_r015_environment_drift
from ambit.analysis.engine import analyze_project, sort_findings
from ambit.analysis.frameworks import (
    CLIENT_EXPOSED_PREFIXES,
    RUNTIME_BUILTIN_VARS,
    is_client_exposed_name,
    is_runtime_builtin,
)
from ambit.analysis.requirement import group_uses_by_name, is_variable_required
from ambit.analysis.rules_basic import (
    check_r001_used_not_declared,
    check_r002_declared_not_used,
    check_r003_undocumented,
    check_r004_example_missing_from_env,
)
from ambit.analysis.rules_env import check_r014_empty_required
from ambit.analysis.rules_infra import check_r017_undeclared_infra_refs
from ambit.analysis.rules_quality import (
    check_r005_duplicate_keys,
    check_r006_naming_convention,
)
from ambit.analysis.typos import check_r007_near_miss_typos

__all__ = [
    "CLIENT_EXPOSED_PREFIXES",
    "LOW_CONFIDENCE_THRESHOLD",
    "RULE_CATALOG",
    "RUNTIME_BUILTIN_VARS",
    "EnvKeyDiff",
    "RuleSpec",
    "analyze_project",
    "check_r001_used_not_declared",
    "check_r002_declared_not_used",
    "check_r003_undocumented",
    "check_r004_example_missing_from_env",
    "check_r005_duplicate_keys",
    "check_r006_naming_convention",
    "check_r007_near_miss_typos",
    "check_r014_empty_required",
    "check_r015_environment_drift",
    "check_r017_undeclared_infra_refs",
    "diff_env_keys",
    "filter_by_confidence",
    "get_rule_spec",
    "group_uses_by_name",
    "is_client_exposed_name",
    "is_low_confidence",
    "is_runtime_builtin",
    "is_variable_required",
    "sort_findings",
]
