"""Dockerfile ENV and ARG declaration source (value-blind)."""

from __future__ import annotations

import io
import re

from dockerfile_parse import DockerfileParser  # type: ignore[import-untyped]

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import read_bounded_text
from ambit.valueblind import classify_value

_KEY_VAL_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)(?:=(?:\"([^\"]*)\"|'([^']*)'|(\S*)))?")


class DockerfileSource:
    """Extracts ENV and ARG declarations from Dockerfiles without executing them."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse Dockerfile instructions and return key-only declarations."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()

        parser = DockerfileParser(fileobj=io.StringIO(text))
        decls: list[VariableDeclaration] = []

        for instr in parser.structure:
            kind = str(instr.get("instruction", "")).upper()
            if kind not in {"ENV", "ARG"}:
                continue
            raw_body = str(instr.get("value", "")).strip()
            line_number = int(instr.get("startline", 0)) + 1
            source_kind = f"dockerfile_{kind.lower()}"

            if kind == "ENV" and "=" not in raw_body:
                parts = raw_body.split(None, 1)
                if parts:
                    key = parts[0].strip()
                    val = parts[1].strip() if len(parts) > 1 else ""
                    if val:
                        output_guard.register_seen(val)
                    decls.append(
                        VariableDeclaration(
                            name=key,
                            source_kind=source_kind,
                            file_path=scanned_file.relative_path,
                            line_number=line_number,
                            meta=classify_value(val),
                        )
                    )
                continue

            for match in _KEY_VAL_RE.finditer(raw_body):
                key = match.group(1)
                val = next((g for g in match.groups()[1:] if g is not None), "")
                if val:
                    output_guard.register_seen(val)
                decls.append(
                    VariableDeclaration(
                        name=key,
                        source_kind=source_kind,
                        file_path=scanned_file.relative_path,
                        line_number=line_number,
                        meta=classify_value(val),
                    )
                )

        return tuple(decls)
