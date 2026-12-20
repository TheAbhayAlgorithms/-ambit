"""JavaScript environment variable detector using tree-sitter."""

from __future__ import annotations

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser

_ENV_OBJECTS = frozenset({"process.env", "import.meta.env", "Bun.env"})


def _has_binary_fallback(node: Node, source: bytes) -> bool:
    current = node
    parent = current.parent
    while parent is not None and parent.type in {
        "non_null_expression",
        "as_expression",
        "type_assertion",
        "parenthesized_expression",
    }:
        current = parent
        parent = current.parent
    if parent is None:
        return False
    if parent.type == "binary_expression":
        left = parent.child_by_field_name("left")
        op = parent.child_by_field_name("operator")
        if left == current and op is not None and node_text(op, source) in {"||", "??"}:
            return True
    return False


def _extract_member(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    obj = node.child_by_field_name("object")
    prop = node.child_by_field_name("property")
    if obj is None or prop is None:
        return None
    obj_text = node_text(obj, source)
    if obj_text not in _ENV_OBJECTS:
        return None
    return VariableUse(
        name=node_text(prop, source),
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style=f"{obj_text}.X",
        has_default=_has_binary_fallback(node, source),
        is_dynamic=False,
        confidence=0.95,
    )


def _extract_subscript(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    obj = node.child_by_field_name("object")
    idx = node.child_by_field_name("index")
    if obj is None or idx is None:
        return None
    obj_text = node_text(obj, source)
    if obj_text not in _ENV_OBJECTS:
        return None
    literal = unquote_literal(node_text(idx, source))
    is_dynamic = literal is None
    return VariableUse(
        name="<dynamic>" if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style=f"{obj_text}[]",
        has_default=_has_binary_fallback(node, source),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


def _extract_deno_call(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    func = node.child_by_field_name("function")
    args = node.child_by_field_name("arguments")
    if func is None or args is None:
        return None
    if node_text(func, source) != "Deno.env.get":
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
        access_style="Deno.env.get",
        has_default=_has_binary_fallback(node, source),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


def _extract_destructuring(node: Node, source: bytes, file_path: str) -> list[VariableUse]:
    left = node.child_by_field_name("name")
    right = node.child_by_field_name("value")
    if left is None or right is None or left.type != "object_pattern":
        return []
    right_text = node_text(right, source)
    if right_text not in _ENV_OBJECTS:
        return []

    found: list[VariableUse] = []
    for child in left.named_children:
        if child.type == "shorthand_property_identifier_pattern":
            found.append(
                VariableUse(
                    name=node_text(child, source),
                    file_path=file_path,
                    line_number=child.start_point[0] + 1,
                    access_style=f"destructure:{right_text}",
                    has_default=False,
                    is_dynamic=False,
                    confidence=0.95,
                )
            )
        elif child.type == "object_assignment_pattern":
            target = child.child_by_field_name("left")
            if target is not None:
                found.append(
                    VariableUse(
                        name=node_text(target, source),
                        file_path=file_path,
                        line_number=child.start_point[0] + 1,
                        access_style=f"destructure:{right_text}",
                        has_default=True,
                        is_dynamic=False,
                        confidence=0.95,
                    )
                )
        elif child.type == "pair_pattern":
            key_node = child.child_by_field_name("key")
            val_node = child.child_by_field_name("value")
            if key_node is not None:
                has_def = val_node is not None and val_node.type == "assignment_pattern"
                found.append(
                    VariableUse(
                        name=node_text(key_node, source),
                        file_path=file_path,
                        line_number=child.start_point[0] + 1,
                        access_style=f"destructure:{right_text}",
                        has_default=has_def,
                        is_dynamic=False,
                        confidence=0.95,
                    )
                )
    return found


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
        elif node.type == "call_expression":
            use = _extract_deno_call(node, source, file_path)
            if use is not None:
                uses.append(use)
        elif node.type == "variable_declarator":
            uses.extend(_extract_destructuring(node, source, file_path))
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
