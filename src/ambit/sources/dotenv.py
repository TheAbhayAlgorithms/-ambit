"""Dotenv family and example-file declaration source (key-only tokenizer)."""

from __future__ import annotations

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import read_bounded_text
from ambit.valueblind import tokenize_dotenv

_EXAMPLE_MARKERS = ("example", "sample", "template", "dist")


def classify_dotenv_source_kind(relative_path: str) -> str:
    """Distinguish example/sample dotenv files from real dotenv files."""
    lower_name = relative_path.rsplit("/", 1)[-1].lower()
    if any(marker in lower_name for marker in _EXAMPLE_MARKERS):
        return "dotenv_example"
    return "dotenv"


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
        kind = classify_dotenv_source_kind(scanned_file.relative_path)
        entries = tokenize_dotenv(text, on_raw_value=output_guard.register_seen)
        return tuple(
            VariableDeclaration(
                name=entry.key,
                source_kind=kind,
                file_path=scanned_file.relative_path,
                line_number=entry.line_number,
                meta=entry.meta,
            )
            for entry in entries
        )
