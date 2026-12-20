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


_ENV_FUNCS = frozenset({"os.environ.get", "os.environ.setdefault", "os.getenv"})
_CONFIG_HELPER_FUNCS = frozenset(
    {
        "config",
        "env",
        "env.str",
        "env.int",
        "env.bool",
        "env.float",
        "env.list",
        "env.json",
    }
)


def _has_default_arg(named_args: list[Node], source: bytes) -> bool:
    if len(named_args) >= 2:
        for arg in named_args[1:]:
            if arg.type == "keyword_argument":
                name_node = arg.child_by_field_name("name")
                if name_node is not None and node_text(name_node, source) == "default":
                    return True
            else:
                return True
    return False


def _extract_environ_method(node: Node, source: bytes, file_path: str) -> VariableUse | None:
    func_node = node.child_by_field_name("function")
    args_node = node.child_by_field_name("arguments")
    if func_node is None or args_node is None:
        return None
    func_text = node_text(func_node, source)
    is_core_env = func_text in _ENV_FUNCS
    is_helper = func_text in _CONFIG_HELPER_FUNCS
    if not is_core_env and not is_helper:
        return None
    named_args = [c for c in args_node.named_children if c.type != "comment"]
    if not named_args or named_args[0].type == "keyword_argument":
        return None
    literal = unquote_literal(node_text(named_args[0], source))
    if literal is None and is_helper:
        return None
    is_dynamic = literal is None
    has_default = _has_default_arg(named_args, source) or func_text == "os.environ.setdefault"
    confidence = 0.3 if is_dynamic else (0.95 if is_core_env else 0.8)
    return VariableUse(
        name=_DYNAMIC_NAME if literal is None else literal,
        file_path=file_path,
        line_number=node.start_point[0] + 1,
        access_style=func_text,
        has_default=has_default,
        is_dynamic=is_dynamic,
        confidence=confidence,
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
