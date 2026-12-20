"""TypeScript and TSX environment variable detector using tree-sitter."""

from __future__ import annotations

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableUse
from ambit.detectors.ast_utils import read_bounded_bytes
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.javascript import detect_js_tree
from ambit.detectors.ts_loader import create_parser


class TypeScriptDetector:
    """Detects environment variable reads in TypeScript and TSX files."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Parse ``scanned_file`` with TypeScript or TSX grammar and detect env reads."""
        raw_bytes = read_bounded_bytes(scanned_file, config)
        if raw_bytes is None:
            return ()

        grammar_name = "tsx" if scanned_file.path.suffix.lower() == ".tsx" else "typescript"
        parser = create_parser(grammar_name)
        if parser is None:
            return scan_literal_fallback(
                scanned_file.relative_path,
                raw_bytes.decode("utf-8", errors="ignore"),
            )

        tree = parser.parse(raw_bytes)
        return detect_js_tree(tree.root_node, raw_bytes, scanned_file.relative_path, config)
