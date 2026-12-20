"""Required vs optional inference from variable access styles."""

from __future__ import annotations

from collections.abc import Iterable

from ambit.core.findings import VariableUse


def is_variable_required(uses: Iterable[VariableUse]) -> bool:
    """Infer whether a variable is required from its access sites.

    A variable is required if any non-dynamic use reads it without a default.
    """
    concrete = [u for u in uses if not u.is_dynamic]
    if not concrete:
        return False
    return any(not u.has_default for u in concrete)


def group_uses_by_name(uses: Iterable[VariableUse]) -> dict[str, list[VariableUse]]:
    """Group concrete (non-dynamic) variable uses by variable name."""
    grouped: dict[str, list[VariableUse]] = {}
    for use in uses:
        if use.is_dynamic:
            continue
        grouped.setdefault(use.name, []).append(use)
    return grouped
