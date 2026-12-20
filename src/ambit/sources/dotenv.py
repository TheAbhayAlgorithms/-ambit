"""Dotenv family and example-file declaration source (key-only tokenizer)."""

from __future__ import annotations

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import read_bounded_text
from ambit.valueblind import tokenize_dotenv


class DotenvSource:
    """Extracts declared variable keys from ``.env`` and example files."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Tokenize ``scanned_file`` with the key-only tokenizer."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        entries = tokenize_dotenv(text, on_raw_value=output_guard.register_seen)
        return tuple(
            VariableDeclaration(
                name=entry.key,
                source_kind="dotenv",
                file_path=scanned_file.relative_path,
                line_number=entry.line_number,
                meta=entry.meta,
            )
            for entry in entries
        )
