"""Makefile environment variable declaration source (never executes make)."""

from __future__ import annotations

import re

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import read_bounded_text
from ambit.valueblind import classify_value

_MAKE_ASSIGN_RE = re.compile(
    r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*(?:\?=|:=|\+=|=)\s*(.*)$"
)
_MAKE_BUILTINS = frozenset({"SHELL", "MAKE", "CC", "CXX", "CFLAGS", "LDFLAGS", "VPATH"})


class MakefileSource:
    """Extracts variable assignments from Makefiles without running ``make``."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse Makefile lines safely and return key-only declarations."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        decls: list[VariableDeclaration] = []
        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            stripped = raw_line.strip()
            if not stripped or stripped.startswith("#") or raw_line.startswith("\t"):
                continue
            match = _MAKE_ASSIGN_RE.match(stripped)
            if not match:
                continue
            key, val = match.group(1), match.group(2).strip()
            if key in _MAKE_BUILTINS:
                continue
            if val:
                output_guard.register_seen(val)
            decls.append(
                VariableDeclaration(
                    name=key,
                    source_kind="makefile",
                    file_path=scanned_file.relative_path,
                    line_number=line_no,
                    meta=classify_value(val),
                )
            )
        return tuple(decls)
