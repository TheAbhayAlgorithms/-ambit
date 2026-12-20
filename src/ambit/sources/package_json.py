"""package.json scripts environment variable declaration source."""

from __future__ import annotations

import json
import re

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import read_bounded_text
from ambit.valueblind import classify_value

_INLINE_ENV_RE = re.compile(r"(?:^|\s)([A-Z][A-Z0-9_]{1,})=([^\s;&|]+)")
_SCRIPT_REF_RE = re.compile(r"\$\{?([A-Z][A-Z0-9_]{1,})\}?")


def _find_line(lines: list[str], script_name: str) -> int:
    for idx, line in enumerate(lines, start=1):
        if f'"{script_name}"' in line:
            return idx
    return 1


class PackageJsonSource:
    """Extracts environment variables from ``package.json`` ``scripts``."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse ``package.json`` safely and return key-only declarations."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return ()
        if not isinstance(data, dict):
            return ()
        scripts = data.get("scripts")
        if not isinstance(scripts, dict):
            return ()

        lines = text.splitlines()
        decls: list[VariableDeclaration] = []
        for script_name, cmd in scripts.items():
            if not isinstance(cmd, str):
                continue
            line_no = _find_line(lines, str(script_name))
            seen_in_script: set[str] = set()
            for match in _INLINE_ENV_RE.finditer(cmd):
                key, val = match.group(1), match.group(2)
                if val:
                    output_guard.register_seen(val)
                seen_in_script.add(key)
                decls.append(
                    VariableDeclaration(
                        name=key,
                        source_kind="package_json",
                        file_path=scanned_file.relative_path,
                        line_number=line_no,
                        meta=classify_value(val),
                    )
                )
            for match in _SCRIPT_REF_RE.finditer(cmd):
                key = match.group(1)
                if key in seen_in_script:
                    continue
                seen_in_script.add(key)
                decls.append(
                    VariableDeclaration(
                        name=key,
                        source_kind="package_json",
                        file_path=scanned_file.relative_path,
                        line_number=line_no,
                        meta=None,
                    )
                )
        return tuple(decls)
