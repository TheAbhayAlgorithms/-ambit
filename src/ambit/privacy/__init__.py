"""Privacy, confinement, and output-safety guards for Ambit."""

from __future__ import annotations

from ambit.privacy.errors import AmbitError, sanitise_exception, sanitise_text
from ambit.privacy.netguard import (
    NetworkBlockedError,
    install_netguard,
    is_loopback_host,
    is_netguard_active,
    uninstall_netguard,
)
from ambit.privacy.outputguard import OutputGuard, SecretLeakDetectedError, output_guard
from ambit.privacy.permissions import (
    OWNER_ONLY_FILE_MODE,
    UnsafeTargetError,
    enforce_owner_only,
    is_owner_only,
    validate_safe_output_path,
    write_owner_only_new,
)
from ambit.privacy.privileges import (
    ElevatedRightsError,
    is_elevated,
    refuse_elevated_rights,
)

__all__ = [
    "OWNER_ONLY_FILE_MODE",
    "AmbitError",
    "ElevatedRightsError",
    "NetworkBlockedError",
    "OutputGuard",
    "SecretLeakDetectedError",
    "UnsafeTargetError",
    "enforce_owner_only",
    "install_netguard",
    "is_elevated",
    "is_loopback_host",
    "is_netguard_active",
    "is_owner_only",
    "output_guard",
    "refuse_elevated_rights",
    "sanitise_exception",
    "sanitise_text",
    "uninstall_netguard",
    "validate_safe_output_path",
    "write_owner_only_new",
]
