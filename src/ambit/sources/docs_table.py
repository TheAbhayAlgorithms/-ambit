"""README and Markdown documentation table declaration source."""

from __future__ import annotations

import re

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.sources.yaml_utils import read_bounded_text

_ENV_CELL_RE = re.compile(r"^`?([A-Z][A-Z0-9_]{1,})`?$")
_SEP_ROW_RE = re.compile(r"^\|[\s:|-]+\|$")


class DocsTableSource:
    """Extracts documented environment variable names from Markdown tables."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Scan Markdown tables for documented ``UPPER_SNAKE_CASE`` variable names."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        decls: list[VariableDeclaration] = []
        in_table = False

        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            stripped = raw_line.strip()
            if not stripped.startswith("|"):
                in_table = False
                continue
            if _SEP_ROW_RE.match(stripped):
                in_table = True
                continue
            if not in_table:
                continue

            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not cells:
                continue
            match = _ENV_CELL_RE.match(cells[0])
            if match:
                decls.append(
                    VariableDeclaration(
                        name=match.group(1),
                        source_kind="docs_table",
                        file_path=scanned_file.relative_path,
                        line_number=line_no,
                        meta=None,
                    )
                )
        return tuple(decls)
