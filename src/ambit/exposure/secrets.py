"""Secret-looking variable name heuristics (name-only, value-blind)."""

from __future__ import annotations

SECRET_NAME_TOKENS: tuple[str, ...] = (
    "SECRET",
    "PASSWORD",
    "PASSWD",
    "TOKEN",
    "API_KEY",
    "APIKEY",
    "PRIVATE_KEY",
    "ACCESS_KEY",
    "AUTH_KEY",
    "SIGNING_KEY",
    "JWT",
    "CLIENT_SECRET",
    "WEBHOOK_SECRET",
    "ENCRYPTION_KEY",
    "CREDENTIALS",
    "DSN",
    "DATABASE_URL",
)

_NON_SECRET_SUFFIXES: tuple[str, ...] = (
    "_PUBLIC_KEY",
    "_URL",
    "_HOST",
    "_PORT",
    "_TIMEOUT",
    "_ENABLED",
)


def is_secret_looking_name(name: str) -> bool:
    """Return True if ``name`` suggests a sensitive credential or secret."""
    upper = name.upper()
    if upper.endswith(_NON_SECRET_SUFFIXES) and "DATABASE_URL" not in upper:
        return False
    return any(token in upper for token in SECRET_NAME_TOKENS)
