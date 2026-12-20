"""Go environment variable detector using tree-sitter."""

from __future__ import annotations

import re

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser

_STRUCT_TAG_RE = re.compile(r'(?:env|envconfig):"([A-Za-z_][A-Za-z0-9_]*)(?:,[^"]*)?"')


def _extract_struct_tag(node: Node, source: bytes, file_path: str) -> list[VariableUse]:
    tag_node = node.child_by_field_name("tag")
    if tag_node is None:
        return []
    tag_text = node_text(tag_node, source)
    has_default = "envDefault:" in tag_text or "default=" in tag_text
    found: list[VariableUse] = []
    for match in _STRUCT_TAG_RE.finditer(tag_text):
        found.append(
            VariableUse(
                name=match.group(1),
                file_path=file_path,
                line_number=node.start_point[0] + 1,
                access_style="go:struct_tag",
                has_default=has_default,
                is_dynamic=False,
                confidence=0.9,
            )
        )
    return found


def _extract_go_call(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    func = node.child_by_field_name("function")
    args = node.child_by_field_name("arguments")
    if func is None or args is None:
        return None
    func_text = node_text(func, source)
    if func_text not in {"os.Getenv", "os.LookupEnv"}:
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
        has_default=(func_text == "os.LookupEnv"),
        is_dynamic=is_dynamic,
        confidence=0.3 if is_dynamic else 0.95,
    )


class GoDetector:
    """Detects environment variable reads in Go source files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` and return detected Go env accesses."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()
        parser = create_parser("go")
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
                use = _extract_go_call(node, raw_bytes, scanned_file.relative_path)
                if use is not None:
                    uses.append(use)
            elif node.type == "field_declaration":
                uses.extend(_extract_struct_tag(node, raw_bytes, scanned_file.relative_path))
        return tuple(uses)
