"""C# environment variable detector using tree-sitter."""

from __future__ import annotations

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser


def _has_coalesce_default(node: Node, source: bytes) -> bool:
    parent = node.parent
    if parent is not None and parent.type == "binary_expression":
        left = parent.child_by_field_name("left")
        op = parent.child_by_field_name("operator")
        if left == node and op is not None and node_text(op, source) == "??":
            return True
    return False


def _extract_csharp_call(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    func = node.child_by_field_name("function")
    args = node.child_by_field_name("arguments")
    if func is None or args is None:
        return None
    func_text = node_text(func, source)
    if func_text not in {
        "Environment.GetEnvironmentVariable",
        "System.Environment.GetEnvironmentVariable",
    }:
        return None
    arg_nodes = [c for c in args.named_children if c.type == "argument"]
    if not arg_nodes:
        return None
    literal = unquote_literal(node_text(arg_nodes[0], source))
    is_dynamic = literal is None
    return VariableUse(
        name="<dynamic>" if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style="Environment.GetEnvironmentVariable",
        has_default=_has_coalesce_default(node, source),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


class CSharpDetector:
    """Detects environment variable reads in C# source files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected C# env accesses."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()
        parser = create_parser("csharp")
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
            if node.type == "invocation_expression":
                use = _extract_csharp_call(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
        return tuple(uses)
