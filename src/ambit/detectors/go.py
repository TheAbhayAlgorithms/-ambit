"""Go environment variable detector using tree-sitter."""

from __future__ import annotations

from tree_sitter import Node

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import iter_nodes, node_text, read_bounded_bytes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import create_parser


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
    if literal is None:
        return None
    return VariableUse(
        name=literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style=func_text,
        has_default=(func_text == "os.LookupEnv"),
        is_dynamic=False,
        confidence=0.95,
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
        return tuple(uses)
