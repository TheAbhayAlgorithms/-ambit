"""Framework prefix and standard runtime builtin awareness."""

from __future__ import annotations

CLIENT_EXPOSED_PREFIXES: tuple[str, ...] = (
    "NEXT_PUBLIC_",
    "VITE_",
    "REACT_APP_",
    "NUXT_PUBLIC_",
    "EXPO_PUBLIC_",
    "GATSBY_",
    "PUBLIC_",
)

RUNTIME_BUILTIN_VARS = frozenset(
    {
        "CI",
        "HOME",
        "LANG",
        "LC_ALL",
        "NODE_ENV",
        "PATH",
        "PWD",
        "SHELL",
        "TERM",
        "TZ",
        "USER",
    }
)


def is_client_exposed_name(name: str) -> bool:
    """Return True if ``name`` uses a framework prefix inlined into client bundles."""
    return name.startswith(CLIENT_EXPOSED_PREFIXES)


def is_runtime_builtin(name: str) -> bool:
    """Return True if ``name`` is a standard OS/CI runtime environment variable."""
    return name in RUNTIME_BUILTIN_VARS
