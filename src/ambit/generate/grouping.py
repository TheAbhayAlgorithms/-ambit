"""Variable grouping and category ordering for generated artifacts."""

from __future__ import annotations

from ambit.analysis.frameworks import is_client_exposed_name

GROUP_ORDER: tuple[str, ...] = (
    "Database & Cache",
    "Authentication & Secrets",
    "Server & Network",
    "Client / Public",
    "Feature Flags & App",
    "Other",
)


def classify_variable_group(name: str) -> str:
    """Assign a human-readable category group from variable name only."""
    if is_client_exposed_name(name):
        return "Client / Public"
    upper = name.upper()
    if any(tok in upper for tok in ("DATABASE", "DB_", "POSTGRES", "MYSQL", "REDIS", "MONGO")):
        return "Database & Cache"
    if any(tok in upper for tok in ("SECRET", "TOKEN", "AUTH", "JWT", "PASSWORD", "KEY")):
        return "Authentication & Secrets"
    if any(tok in upper for tok in ("PORT", "HOST", "URL", "URI", "ENDPOINT")):
        return "Server & Network"
    if upper.startswith(("ENABLE_", "DISABLE_", "USE_", "IS_")) or upper in {"DEBUG", "NODE_ENV"}:
        return "Feature Flags & App"
    return "Other"
