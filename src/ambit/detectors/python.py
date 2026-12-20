"""Python environment variable detector using tree-sitter."""

from __future__ import annotations

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser

_DYNAMIC_NAME = "<dynamic>"


def _extract_subscript(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    value_node = node.child_by_field_name("value")
    sub_node = node.child_by_field_name("subscript")
    if value_node is None or sub_node is None:
        return None
    if node_text(value_node, source) != "os.environ":
        return None
    literal = unquote_literal(node_text(sub_node, source))
    is_dynamic = literal is None
    return VariableUse(
        name=_DYNAMIC_NAME if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style="os.environ[]",
        has_default=False,
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


def _extract_environ_method(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    func_node = node.child_by_field_name("function")
    args_node = node.child_by_field_name("arguments")
    if func_node is None or args_node is None:
        return None
    func_text = node_text(func_node, source)
    if func_text not in {"os.environ.get", "os.environ.setdefault", "os.getenv"}:
        return None
    named_args = [c for c in args_node.named_children if c.type != "comment"]
    if not named_args:
        return None
    literal = unquote_literal(node_text(named_args[0], source))
    is_dynamic = literal is None
    has_default = len(named_args) >= 2 or func_text == "os.environ.setdefault"
    return VariableUse(
        name=_DYNAMIC_NAME if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style=func_text,
        has_default=has_default,
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


class PythonDetector:
    """Detects environment variable reads in Python source files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected Python env accesses."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()

        parser = create_parser("python")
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
            if node.type == "subscript":
                use = _extract_subscript(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
            elif node.type == "call":
                use = _extract_environ_method(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
        return tuple(uses)
