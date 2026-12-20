"""Unit tests for netguard, permissions, privilege refusal, and error sanitiser."""

from __future__ import annotations

import socket
from pathlib import Path

import pytest

from ambit.privacy import (
    ElevatedRightsError,
    NetworkBlockedError,
    UnsafeTargetError,
    install_netguard,
    is_loopback_host,
    is_netguard_active,
    is_owner_only,
    output_guard,
    refuse_elevated_rights,
    sanitise_exception,
    uninstall_netguard,
    write_owner_only_new,
)


def test_netguard_blocks_non_loopback_sockets() -> None:
    """Verify netguard blocks non-loopback connections and allows loopback checks."""
    assert is_loopback_host("127.0.0.1") is True
    assert is_loopback_host("::1") is True
    assert is_loopback_host("localhost") is True
    assert is_loopback_host("93.184.216.34") is False

    install_netguard()
    try:
        assert is_netguard_active() is True
        with pytest.raises(NetworkBlockedError):
            socket.create_connection(("93.184.216.34", 443), timeout=0.1)
    finally:
        uninstall_netguard()
    assert is_netguard_active() is False


def test_permissions_refuse_env_git_and_existing_files(tmp_path: Path) -> None:
    """Verify safe new-file creation refuses .env, .git, and existing targets."""
    with pytest.raises(UnsafeTargetError):
        write_owner_only_new(tmp_path / ".env", "KEY=1\n")
    with pytest.raises(UnsafeTargetError):
        write_owner_only_new(tmp_path / ".env.local", "KEY=1\n")
    with pytest.raises(UnsafeTargetError):
        write_owner_only_new(tmp_path / ".git" / "config", "x")

    target = tmp_path / ".env.example"
    write_owner_only_new(target, "DATABASE_URL=postgres://placeholder\n")
    assert target.exists()
    assert is_owner_only(target)

    with pytest.raises(UnsafeTargetError):
        write_owner_only_new(target, "overwrite")


def test_refuse_elevated_rights(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify elevated rights are refused when running as root/admin."""
    monkeypatch.setattr("ambit.privacy.privileges.is_elevated", lambda: False)
    refuse_elevated_rights()

    monkeypatch.setattr("ambit.privacy.privileges.is_elevated", lambda: True)
    with pytest.raises(ElevatedRightsError):
        refuse_elevated_rights()


def test_sanitise_exception_strips_secrets_and_paths() -> None:
    """Verify sanitise_exception hides tracked secrets and non-debug paths."""
    canary = "CANARY_SECRET_9f3a"
    output_guard.register_seen(canary)
    try:
        err = ValueError(f"failed with {canary}")
        assert canary not in sanitise_exception(err)

        path_err = OSError("cannot open /tmp/fake/project/.env")
        assert "/tmp/fake/project/.env" not in sanitise_exception(path_err, debug=False)
        assert "/tmp/fake/project/.env" in sanitise_exception(path_err, debug=True)
    finally:
        output_guard.clear()
