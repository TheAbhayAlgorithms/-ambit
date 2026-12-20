"""Kotlin environment variable detector using tree-sitter."""

from __future__ import annotations

import re

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser

_SPRING_PLACEHOLDER_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(:[^}]*)?\}")


def _extract_kotlin_getenv(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    callee = node.children[0] if node.children else None
    if callee is None or node_text(callee, source) != "System.getenv":
        return None
    arg_nodes = [
        c
        for args in node.children
        if args.type == "value_arguments"
        for c in args.named_children
        if c.type == "value_argument"
    ]
    if not arg_nodes:
        return None
    literal = unquote_literal(node_text(arg_nodes[0], source))
    is_dynamic = literal is None
    has_elvis = (
        node.parent is not None
        and node.parent.type in {"elvis_expression", "binary_expression"}
        and "?:" in node_text(node.parent, source)
    )
    return VariableUse(
        name="<dynamic>" if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style="System.getenv",
        has_default=has_elvis,
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


def _extract_spring_annotation(node: Node, source: bytes, file_path: str) -> list[VariableUse]:
    text = node_text(node, source)
    if "@Value" not in text:
        return []
    found: list[VariableUse] = []
    for match in _SPRING_PLACEHOLDER_RE.finditer(text):
        found.append(
            VariableUse(
                name=match.group(1),
                file_path=file_path,
                line_number=node.start_point[0] + 1,
                access_style="spring:@Value",
                has_default=match.group(2) is not None,
                is_dynamic=False,
                confidence=0.9,
            )
        )
    return found


class KotlinDetector:
    """Detects environment variable reads in Kotlin source files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected Kotlin env accesses."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()
        parser = create_parser("kotlin")
        if parser is None:
            return scan_literal_fallback(
                scanned_file.relative_path,
                raw_bytes.decode("utf-8", errors="ignore"),
            )
        tree = parser.parse(raw_bytes)
        uses: list[VariableUse] = []
        for node in iter_nodes(
            tree.root_node,
            max_depth=config.max_syntax_depth,
            timeout_seconds=config.per_file_timeout_seconds,
        ):
            if node.type == "call_expression":
                use = _extract_kotlin_getenv(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
            elif node.type == "annotation":
                uses.extend(_extract_spring_annotation(node, raw_bytes, scanned_file.relative_path))
        return tuple(uses)
