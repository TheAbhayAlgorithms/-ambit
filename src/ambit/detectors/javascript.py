"""JavaScript environment variable detector using tree-sitter."""

from __future__ import annotations

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser


def _extract_member(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    obj = node.child_by_field_name("object")
    prop = node.child_by_field_name("property")
    if obj is None or prop is None:
        return None
    obj_text = node_text(obj, source)
    if obj_text != "process.env":
        return None
    return VariableUse(
        name=node_text(prop, source),
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style="process.env.X",
        has_default=False,
        is_dynamic=False,
        confidence=0.95,
    )


def _extract_subscript(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    obj = node.child_by_field_name("object")
    idx = node.child_by_field_name("index")
    if obj is None or idx is None:
        return None
    if node_text(obj, source) != "process.env":
        return None
    literal = unquote_literal(node_text(idx, source))
    if literal is None:
        return None
    return VariableUse(
        name=literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style="process.env[]",
        has_default=False,
        is_dynamic=False,
        confidence=0.95,
    )


def detect_js_tree(
    root: Node,
    source: bytes,
    file_path: str,
    config: AmbitConfig,
) -> tuple[VariableUse, ...]:
    """Extract environment variable reads from a JS/TS/TSX tree."""
    uses: list[VariableUse] = []
    for node in iter_nodes(
        root,
        max_depth=config.max_syntax_depth,
        timeout_seconds=config.per_file_timeout_seconds,
    ):
        if node.type == "member_expression":
            use = _extract_member(node, source, file_path)
            if use is not None:
                uses.append(use)
        elif node.type == "subscript_expression":
            use = _extract_subscript(node, source, file_path)
            if use is not None:
                uses.append(use)
    return tuple(uses)


class JavaScriptDetector:
    """Detects environment variable reads in JavaScript files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected JS env accesses."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()
        parser = create_parser("javascript")
        if parser is None:
            return scan_literal_fallback(
                scanned_file.relative_path,
                raw_bytes.decode("utf-8", errors="ignore"),
            )
        tree = parser.parse(raw_bytes)
        return detect_js_tree(tree.root_node, raw_bytes, scanned_file.relative_path, config)
