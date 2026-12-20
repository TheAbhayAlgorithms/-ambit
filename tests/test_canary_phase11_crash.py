"""Crash-path canary tests proving forced errors and tracebacks never leak secrets."""

from __future__ import annotations

from pathlib import Path

from ambit.privacy import output_guard, sanitise_exception, sanitise_text
from ambit.valueblind import tokenize_dotenv
from canary import assert_no_canary_in_text


def test_crash_paths_never_leak_canary_secrets(tmp_path: Path) -> None:
    """Verify forced exceptions and sanitise_text scrub all seen canaries."""
    canary = "CANARY_CRASH_9f3a"
    env_file = tmp_path / ".env"
    env_file.write_text(f"API_SECRET={canary}\n", encoding="utf-8")

    output_guard.clear()
    try:
        tokenize_dotenv(
            env_file.read_text(encoding="utf-8"),
            on_raw_value=output_guard.register_seen,
        )
        try:
            raise ValueError(f"Simulated parser crash on value {canary}")
        except ValueError as exc:
            safe_msg = sanitise_exception(exc)
            assert_no_canary_in_text(safe_msg, [canary])
            assert_no_canary_in_text(sanitise_text(f"trace: {canary}"), [canary])
    finally:
        output_guard.clear()
