"""Placeholder synthesis from variable names and harmless ValueShape hints."""

from __future__ import annotations

from ambit.valueblind import ValueMeta, ValueShape


def infer_placeholder(name: str, meta: ValueMeta | None = None) -> str:
    """Return a safe placeholder derived solely from ``name`` and ``ValueMeta``.

    Never reads or reproduces any raw input value.
    """
    upper = name.upper()
    if "DATABASE_URL" in upper or "POSTGRES" in upper:
        return "postgresql://user:password@localhost:5432/dbname"
    if "REDIS" in upper:
        return "redis://localhost:6379/0"
    if "MONGO" in upper:
        return "mongodb://localhost:27017/dbname"
    if upper.endswith("_URL") or upper.endswith("_URI") or upper.endswith("_ENDPOINT"):
        return "https://example.invalid/api"
    if upper == "PORT" or upper.endswith("_PORT"):
        return "8080"
    if upper.endswith("_TIMEOUT") or upper.endswith("_SECONDS") or upper.endswith("_MS"):
        return "30"
    if upper.startswith(("ENABLE_", "DISABLE_", "IS_", "USE_")) or upper.endswith("_ENABLED"):
        return "false"
    if upper in {"DEBUG", "VERBOSE"}:
        return "false"
    if upper in {"NODE_ENV", "APP_ENV", "ENVIRONMENT"}:
        return "development"
    if upper.endswith(("_DIR", "_PATH", "_FILE")):
        return "/path/to/file"
    if any(tok in upper for tok in ("SECRET", "TOKEN", "KEY", "PASSWORD", "PASSWD")):
        return f"your_{name.lower()}_here"

    if meta is not None:
        if meta.shape == ValueShape.URL:
            return "https://example.invalid"
        if meta.shape == ValueShape.NUMBER:
            return "0"
        if meta.shape == ValueShape.BOOLEAN:
            return "false"
        if meta.shape == ValueShape.PATH:
            return "/path/to/resource"

    return f"your_{name.lower()}"
