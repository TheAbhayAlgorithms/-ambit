"""Unit tests for OutputGuard and the in-memory leak tripwire."""

from __future__ import annotations

import io
import pickle
from pathlib import Path

import pytest

from ambit.privacy import OutputGuard, SecretLeakDetectedError, is_owner_only


def test_outputguard_blocks_leaks_and_hides_value_in_error(tmp_path: Path) -> None:
    """Verify OutputGuard aborts on seen values without echoing them."""
    guard = OutputGuard()
    canary = "CANARY_SECRET_9f3a"
    guard.register_seen(canary)

    assert canary not in repr(guard)
    assert canary not in str(guard)

    stdout_buf = io.StringIO()
    with pytest.raises(SecretLeakDetectedError) as exc_info:
        guard.emit_stdout(f"leaked={canary}", stream=stdout_buf)
    assert canary not in str(exc_info.value)
    assert stdout_buf.getvalue() == ""

    stderr_buf = io.StringIO()
    with pytest.raises(SecretLeakDetectedError):
        guard.emit_stderr(f"err={canary}", stream=stderr_buf)
    assert stderr_buf.getvalue() == ""

    out_file = tmp_path / "report.txt"
    with pytest.raises(SecretLeakDetectedError):
        guard.write_file(out_file, f"body {canary}")
    assert not out_file.exists()


def test_outputguard_is_non_picklable_and_writes_owner_only(tmp_path: Path) -> None:
    """Verify OutputGuard cannot be pickled and writes safe files as 0600."""
    guard = OutputGuard()
    guard.register_seen("CANARY_SECRET_9f3a")

    with pytest.raises(TypeError):
        pickle.dumps(guard)

    safe_file = tmp_path / "safe.txt"
    guard.write_file(safe_file, "DATABASE_URL: missing\n")
    assert safe_file.read_text(encoding="utf-8") == "DATABASE_URL: missing\n"
    assert is_owner_only(safe_file)

    guard.clear()
    assert guard.seen_count() == 0
