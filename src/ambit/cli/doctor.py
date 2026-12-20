"""Privacy and environment self-checks for ``ambit doctor``."""

from __future__ import annotations

from dataclasses import dataclass

from ambit.detectors import available_grammars
from ambit.privacy import (
    OWNER_ONLY_FILE_MODE,
    SecretLeakDetectedError,
    install_netguard,
    is_elevated,
    is_netguard_active,
    output_guard,
    uninstall_netguard,
)
from ambit.valueblind import Redacted


@dataclass(frozen=True)
class DoctorCheck:
    """Result of a single ``ambit doctor`` diagnostic check."""

    name: str
    passed: bool
    detail: str


def run_doctor_checks() -> list[DoctorCheck]:
    """Execute privacy, guard, and privilege checks without touching user files."""
    checks: list[DoctorCheck] = []

    elevated = is_elevated()
    checks.append(
        DoctorCheck(
            name="elevated_rights_refusal",
            passed=not elevated,
            detail="non-privileged user" if not elevated else "refused: running as root/admin",
        )
    )

    redacted_ok = str(Redacted("CANARY")) == "***" and repr(Redacted("CANARY")) == "***"
    checks.append(
        DoctorCheck(
            name="redacted_wrapper",
            passed=redacted_ok,
            detail="renders as ***" if redacted_ok else "redacted wrapper failed",
        )
    )

    tripwire_ok = False
    output_guard.register_seen("DOCTOR_CANARY_9f3a")
    try:
        output_guard.check_text("DOCTOR_CANARY_9f3a")
    except SecretLeakDetectedError:
        tripwire_ok = True
    finally:
        output_guard.clear()
    checks.append(
        DoctorCheck(
            name="outputguard_tripwire",
            passed=tripwire_ok,
            detail="leak tripwire active" if tripwire_ok else "leak tripwire failed",
        )
    )

    was_active = is_netguard_active()
    install_netguard()
    netguard_ok = is_netguard_active()
    if not was_active:
        uninstall_netguard()
    checks.append(
        DoctorCheck(
            name="netguard_tripwire",
            passed=netguard_ok,
            detail="non-loopback socket guard ready" if netguard_ok else "netguard failed",
        )
    )

    perms_ok = OWNER_ONLY_FILE_MODE == 0o600
    checks.append(
        DoctorCheck(
            name="owner_only_permissions",
            passed=perms_ok,
            detail="0600 enforced for new reports",
        )
    )

    grammars = available_grammars()
    loaded_count = sum(1 for ok in grammars.values() if ok)
    all_grammars = loaded_count == len(grammars)
    checks.append(
        DoctorCheck(
            name="pinned_grammars",
            passed=all_grammars,
            detail=f"{loaded_count}/{len(grammars)} pre-installed grammars ready",
        )
    )
    return checks


def format_doctor_report(checks: list[DoctorCheck]) -> str:
    """Format diagnostic checks into a plain value-safe report."""
    lines = ["Ambit Privacy & Environment Doctor"]
    for check in checks:
        status = "PASS" if check.passed else "FAIL"
        lines.append(f"[{status}] {check.name}: {check.detail}")
    return "\n".join(lines) + "\n"
