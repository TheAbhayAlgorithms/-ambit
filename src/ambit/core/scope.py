"""Scope confinement and credential-location denylist."""

from __future__ import annotations

from pathlib import Path

CREDENTIAL_DIR_NAMES = frozenset(
    {
        ".ssh",
        ".aws",
        ".gnupg",
        ".kube",
        ".azure",
        ".gcloud",
        ".password-store",
        ".1password",
    }
)

CREDENTIAL_FILE_NAMES = frozenset(
    {
        ".netrc",
        ".pypirc",
        ".npmrc",
        "id_rsa",
        "id_ed25519",
        "id_ecdsa",
        "id_dsa",
    }
)

BROWSER_PROFILE_MARKERS = frozenset(
    {
        "Google/Chrome",
        "Mozilla/Firefox",
        "BraveSoftware",
        "Microsoft Edge",
        "Safari/Databases",
    }
)

_FORBIDDEN_EXACT_DIRS = frozenset(
    {
        "/etc",
        "/private/etc",
        "/usr",
        "/bin",
        "/sbin",
        "/lib",
        "/lib64",
        "/System",
        "/Applications",
        "/Library",
        "/var",
        "/private/var",
        "/var/root",
        "/private/var/root",
    }
)


class ScopeViolationError(PermissionError):
    """Raised when a scan target or path violates scope confinement."""


def is_credential_location(path: Path) -> bool:
    """Return True if ``path`` matches a known credential or browser store."""
    parts = set(path.parts)
    if parts & CREDENTIAL_DIR_NAMES:
        return True
    if path.name in CREDENTIAL_FILE_NAMES:
        return True
    posix = path.as_posix().replace("\\", "/")
    return any(marker in posix for marker in BROWSER_PROFILE_MARKERS)


def is_windows_system_or_root(raw_path: str) -> bool:
    """Return True if a Windows-style path string targets a drive root or system dir."""
    normalized = raw_path.replace("/", "\\").rstrip("\\")
    lower = normalized.lower()
    if len(normalized) == 2 and normalized[1] == ":":
        return True
    return lower.startswith(("c:\\windows", "c:\\program files", "c:\\programdata"))


def is_forbidden_root(path: Path) -> bool:
    """Return True if ``path`` is a filesystem root, home folder, or system dir."""
    resolved = path.resolve()
    if resolved == resolved.parent:
        return True
    if resolved == Path.home().resolve():
        return True
    resolved_str = resolved.as_posix()
    if resolved_str in _FORBIDDEN_EXACT_DIRS:
        return True
    for prefix in ("/etc/", "/private/etc/", "/usr/", "/bin/", "/sbin/", "/System/"):
        if resolved_str.startswith(prefix):
            return True
    return False


def validate_scan_root(root: Path) -> Path:
    """Validate and resolve a project root, refusing unsafe locations."""
    if not root.exists():
        raise ScopeViolationError("Scan root does not exist.")
    if not root.is_dir():
        raise ScopeViolationError("Scan root must be a directory.")
    resolved = root.resolve()
    if is_forbidden_root(resolved):
        raise ScopeViolationError(
            "Refusing to scan home directory, filesystem root, or system dir."
        )
    if is_credential_location(resolved):
        raise ScopeViolationError("Refusing to scan a credential or browser profile location.")
    return resolved


def ensure_within_root(root: Path, candidate: Path) -> Path:
    """Ensure ``candidate`` resolves inside ``root`` and is not a credential store."""
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    try:
        resolved_candidate.relative_to(resolved_root)
    except ValueError as exc:
        raise ScopeViolationError("Path escapes the confined project root.") from exc
    if is_credential_location(candidate) or is_credential_location(resolved_candidate):
        raise ScopeViolationError("Refusing to access a credential location.")
    return resolved_candidate
