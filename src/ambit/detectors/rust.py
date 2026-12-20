"""Rust environment variable detector using tree-sitter."""

from __future__ import annotations

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser

_RUST_ENV_CALLS = frozenset(
    {
        "std::env::var",
        "std::env::var_os",
        "env::var",
        "env::var_os",
    }
)


def _has_unwrap_default(node: Node, source: bytes) -> bool:
    parent = node.parent
    while parent is not None and parent.type in {"field_expression", "call_expression"}:
        text = node_text(parent, source)
        if ".unwrap_or(" in text or ".unwrap_or_else(" in text or ".unwrap_or_default(" in text:
            return True
        parent = parent.parent
    return False


def _extract_rust_call(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    func = node.child_by_field_name("function")
    args = node.child_by_field_name("arguments")
    if func is None or args is None:
        return None
    func_text = node_text(func, source)
    if func_text not in _RUST_ENV_CALLS:
        return None
    named = [c for c in args.named_children if c.type != "comment"]
    if not named:
        return None
    literal = unquote_literal(node_text(named[0], source))
    is_dynamic = literal is None
    return VariableUse(
        name="<dynamic>" if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style=func_text,
        has_default=_has_unwrap_default(node, source),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


def _extract_rust_macro(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    macro_node = node.child_by_field_name("macro")
    if macro_node is None:
        return None
    macro_name = node_text(macro_node, source)
    if macro_name not in {"env", "option_env"}:
        return None
    token_trees = [c for c in node.children if c.type == "token_tree"]
    if not token_trees:
        return None
    inner_literals = [
        unquote_literal(node_text(c, source))
        for c in token_trees[0].named_children
        if c.type == "string_literal"
    ]
    literal = inner_literals[0] if inner_literals else None
    is_dynamic = literal is None
    return VariableUse(
        name="<dynamic>" if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style=f"{macro_name}!",
        has_default=(macro_name == "option_env" or _has_unwrap_default(node, source)),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


class RustDetector:
    """Detects environment variable reads in Rust source files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected Rust env accesses."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()
        parser = create_parser("rust")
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
                use = _extract_rust_call(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
            elif node.type == "macro_invocation":
                use = _extract_rust_macro(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
        return tuple(uses)
