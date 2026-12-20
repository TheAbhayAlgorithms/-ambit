"""GitHub Actions workflow declaration source (safe YAML mode)."""

from __future__ import annotations

import re
from typing import Any

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import load_safe_yaml_documents, read_bounded_text
from ambit.valueblind import classify_value

_GHA_EXPR_RE = re.compile(r"\$\{\{\s*(secrets|vars)\.([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")


def _find_line(lines: list[str], key: str) -> int:
    for idx, line in enumerate(lines, start=1):
        if key in line:
            return idx
    return 1


def _collect_env_dicts(obj: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(obj, dict):
        env_val = obj.get("env")
        if isinstance(env_val, dict):
            found.append(env_val)
        for val in obj.values():
            found.extend(_collect_env_dicts(val))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_collect_env_dicts(item))
    return found


class GitHubActionsSource:
    """Extracts ``env``, ``secrets.*``, and ``vars.*`` from GitHub Actions YAML."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse a GitHub Actions workflow file and return key-only declarations."""
        if ".github/workflows/" not in scanned_file.relative_path.replace("\\", "/"):
            return ()
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        lines = text.splitlines()
        decls: list[VariableDeclaration] = []

        for doc in load_safe_yaml_documents(text):
            for env_map in _collect_env_dicts(doc):
                for raw_key, raw_val in env_map.items():
                    key = str(raw_key)
                    val_str = "" if raw_val is None else str(raw_val)
                    if val_str and not val_str.startswith("${{"):
                        output_guard.register_seen(val_str)
                    decls.append(
                        VariableDeclaration(
                            name=key,
                            source_kind="github_actions_env",
                            file_path=scanned_file.relative_path,
                            line_number=_find_line(lines, key),
                            meta=classify_value(val_str),
                        )
                    )
        for line_no, line in enumerate(lines, start=1):
            for match in _GHA_EXPR_RE.finditer(line):
                ns, name = match.group(1), match.group(2)
                decls.append(
                    VariableDeclaration(
                        name=name,
                        source_kind=f"github_actions_{ns}",
                        file_path=scanned_file.relative_path,
                        line_number=line_no,
                        meta=None,
                    )
                )
        return tuple(decls)
