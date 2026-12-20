"""In-process network tripwire blocking non-loopback Python sockets.

Note:
    This is a tripwire, not an OS sandbox. Native extensions or external
    subprocesses can bypass Python-level socket hooks; use OS firewalls or
    ``--network none`` containers for hard isolation.
"""

from __future__ import annotations

import ipaddress
import socket
from typing import Any

_ORIGINAL_CONNECT = socket.socket.connect
_ORIGINAL_CONNECT_EX = socket.socket.connect_ex
_ORIGINAL_SENDTO = socket.socket.sendto
_ORIGINAL_CREATE_CONNECTION = socket.create_connection
_ACTIVE = False


class NetworkBlockedError(PermissionError):
    """Raised when code attempts a non-loopback network operation."""


def is_loopback_host(host: str) -> bool:
    """Return True if ``host`` resolves syntactically to a loopback address."""
    normalized = host.strip().lower()
    if normalized in {"localhost", "ip6-localhost"}:
        return True
    try:
        return ipaddress.ip_address(normalized).is_loopback
    except ValueError:
        return False


def _check_address(address: Any) -> None:
    if isinstance(address, (str, bytes)):
        return  # AF_UNIX local socket path
    if isinstance(address, tuple) and address:
        host = address[0]
        if isinstance(host, str) and is_loopback_host(host):
            return
    raise NetworkBlockedError("Outbound non-loopback network access is blocked by Ambit netguard.")


def _guarded_connect(self: socket.socket, address: Any) -> None:
    if self.family != getattr(socket, "AF_UNIX", -1):
        _check_address(address)
    _ORIGINAL_CONNECT(self, address)


def _guarded_connect_ex(self: socket.socket, address: Any) -> int:
    if self.family != getattr(socket, "AF_UNIX", -1):
        _check_address(address)
    return _ORIGINAL_CONNECT_EX(self, address)


def _guarded_sendto(self: socket.socket, data: Any, *args: Any) -> int:
    if args and self.family != getattr(socket, "AF_UNIX", -1):
        _check_address(args[-1])
    return _ORIGINAL_SENDTO(self, data, *args)


def _guarded_create_connection(
    address: tuple[str, int],
    *args: Any,
    **kwargs: Any,
) -> socket.socket:
    _check_address(address)
    return _ORIGINAL_CREATE_CONNECTION(address, *args, **kwargs)


def install_netguard() -> None:
    """Activate the non-loopback socket tripwire."""
    global _ACTIVE
    if _ACTIVE:
        return
    socket.socket.connect = _guarded_connect  # type: ignore[method-assign,assignment]
    socket.socket.connect_ex = _guarded_connect_ex  # type: ignore[method-assign,assignment]
    socket.socket.sendto = _guarded_sendto  # type: ignore[method-assign,assignment]
    socket.create_connection = _guarded_create_connection  # type: ignore[assignment]
    _ACTIVE = True


def uninstall_netguard() -> None:
    """Restore original Python socket functions."""
    global _ACTIVE
    if not _ACTIVE:
        return
    socket.socket.connect = _ORIGINAL_CONNECT  # type: ignore[method-assign]
    socket.socket.connect_ex = _ORIGINAL_CONNECT_EX  # type: ignore[method-assign]
    socket.socket.sendto = _ORIGINAL_SENDTO  # type: ignore[method-assign]
    socket.create_connection = _ORIGINAL_CREATE_CONNECTION
    _ACTIVE = False


def is_netguard_active() -> bool:
    """Return True if the network tripwire is currently installed."""
    return _ACTIVE
