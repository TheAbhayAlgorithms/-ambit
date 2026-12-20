"""Ruby environment variable detector using tree-sitter."""

from __future__ import annotations

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser


def _has_or_default(node: Node, source: bytes) -> bool:
    parent = node.parent
    if parent is not None and parent.type == "binary":
        left = parent.child_by_field_name("left")
        op = parent.child_by_field_name("operator")
        if left == node and op is not None and node_text(op, source) == "||":
            return True
    return False


def _extract_element_ref(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    obj = node.child_by_field_name("object")
    if obj is None or node_text(obj, source) != "ENV":
        return None
    args = [c for c in node.named_children if c != obj and c.type != "comment"]
    if not args:
        return None
    literal = unquote_literal(node_text(args[0], source))
    is_dynamic = literal is None
    return VariableUse(
        name="<dynamic>" if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style="ENV[]",
        has_default=_has_or_default(node, source),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


def _extract_fetch(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    receiver = node.child_by_field_name("receiver")
    method = node.child_by_field_name("method")
    args = node.child_by_field_name("arguments")
    if receiver is None or method is None or args is None:
        return None
    if node_text(receiver, source) != "ENV" or node_text(method, source) != "fetch":
        return None
    named = [c for c in args.named_children if c.type != "comment"]
    if not named:
        return None
    literal = unquote_literal(node_text(named[0], source))
    is_dynamic = literal is None
    has_block = node.child_by_field_name("block") is not None
    return VariableUse(
        name="<dynamic>" if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style="ENV.fetch",
        has_default=(len(named) >= 2 or has_block),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


class RubyDetector:
    """Detects environment variable reads in Ruby source files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected Ruby ENV accesses."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()
        parser = create_parser("ruby")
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
            if node.type == "element_reference":
                use = _extract_element_ref(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
            elif node.type == "call":
                use = _extract_fetch(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
        return tuple(uses)
