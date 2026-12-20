"""Refusal to run with root or administrator privileges."""

from __future__ import annotations

import os
import sys


class ElevatedRightsError(PermissionError):
    """Raised when Ambit is invoked as root or administrator."""


def is_elevated() -> bool:
    """Return True if the current process has root or administrator privileges."""
    if sys.platform == "win32":
        try:
            import ctypes

            windll = getattr(ctypes, "windll", None)
            if windll is not None:
                return bool(windll.shell32.IsUserAnAdmin())
        except OSError:
            return False
        return False

    geteuid = getattr(os, "geteuid", None)
    getuid = getattr(os, "getuid", None)
    if callable(geteuid) and geteuid() == 0:
        return True
    return callable(getuid) and getuid() == 0


def refuse_elevated_rights() -> None:
    """Raise ``ElevatedRightsError`` if running as root or administrator."""
    if is_elevated():
        raise ElevatedRightsError(
            "Ambit refuses to run with administrator or root privileges."
        )
