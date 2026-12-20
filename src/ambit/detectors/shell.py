"""Shell/Bash environment variable detector using tree-sitter."""

from __future__ import annotations

import re

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser

_SHELL_BUILTINS = frozenset(
    {"PATH", "HOME", "PWD", "OLDPWD", "USER", "SHELL", "IFS", "LINENO", "RANDOM", "SHLVL"}
)
_SIMPLE_VAR_RE = re.compile(r"^\$([A-Za-z_][A-Za-z0-9_]*)$")
_BRACED_VAR_RE = re.compile(r"^\$\{([A-Za-z_][A-Za-z0-9_]*)(?:(:-|:=|-|=)(.*))?\}$")


def _extract_shell_expansion(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    raw = node_text(node, source)
    if node.type == "simple_expansion":
        match = _SIMPLE_VAR_RE.match(raw)
        if not match:
            return None
        return VariableUse(
            name=match.group(1),
            file_path=file_path,
            line_number=node.start_point[0] + 1,
            access_style="$VAR",
            has_default=False,
            is_dynamic=False,
            confidence=0.85,
        )

    if node.type == "expansion":
        match = _BRACED_VAR_RE.match(raw)
        if not match:
            return None
        op = match.group(2)
        return VariableUse(
            name=match.group(1),
            file_path=file_path,
            line_number=node.start_point[0] + 1,
            access_style="${VAR}",
            has_default=op in {":-", ":=", "-", "="},
            is_dynamic=False,
            confidence=0.85,
        )
    return None


class ShellDetector:
    """Detects environment variable references in shell scripts."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected shell env references."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()
        parser = create_parser("shell")
        if parser is None:
            return scan_literal_fallback(
                scanned_file.relative_path,
                raw_bytes.decode("utf-8", errors="ignore"),
            )
        tree = parser.parse(raw_bytes)
        local_vars: set[str] = set()
        uses: list[VariableUse] = []
        for node in iter_nodes(
            tree.root_node,
            max_depth=config.max_syntax_depth,
            timeout_seconds=config.per_file_timeout_seconds,
        ):
            if node.type == "variable_assignment":
                name_node = node.child_by_field_name("name")
                is_exported = (
                    node.parent is not None and node.parent.type == "declaration_command"
                )
                if name_node is not None and not is_exported:
                    local_vars.add(node_text(name_node, raw_bytes))
                continue
            use = _extract_shell_expansion(node, raw_bytes, scanned_file.relative_path)
            if (
                use is not None
                and use.name not in local_vars
                and use.name not in _SHELL_BUILTINS
            ):
                uses.append(use)
        return tuple(uses)
