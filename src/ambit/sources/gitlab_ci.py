"""GitLab CI variables declaration source (safe YAML mode)."""

from __future__ import annotations

from typing import Any

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import load_safe_yaml_documents, read_bounded_text
from ambit.valueblind import classify_value


def _find_line(lines: list[str], key: str) -> int:
    for idx, line in enumerate(lines, start=1):
        if key in line:
            return idx
    return 1


def _collect_variables(obj: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(obj, dict):
        var_map = obj.get("variables")
        if isinstance(var_map, dict):
            found.append(var_map)
        for val in obj.values():
            found.extend(_collect_variables(val))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_collect_variables(item))
    return found


class GitLabCISource:
    """Extracts ``variables`` declarations from ``.gitlab-ci.yml``."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse GitLab CI YAML in safe mode and return key-only declarations."""
        if scanned_file.path.name.lower() != ".gitlab-ci.yml":
            return ()
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        lines = text.splitlines()
        decls: list[VariableDeclaration] = []
        for doc in load_safe_yaml_documents(text):
            for var_map in _collect_variables(doc):
                for raw_key, raw_val in var_map.items():
                    key = str(raw_key)
                    if isinstance(raw_val, dict):
                        val_str = str(raw_val.get("value", ""))
                    else:
                        val_str = "" if raw_val is None else str(raw_val)
                    if val_str:
                        output_guard.register_seen(val_str)
                    decls.append(
                        VariableDeclaration(
                            name=key,
                            source_kind="gitlab_ci",
                            file_path=scanned_file.relative_path,
                            line_number=_find_line(lines, key),
                            meta=classify_value(val_str),
                        )
                    )
        return tuple(decls)
