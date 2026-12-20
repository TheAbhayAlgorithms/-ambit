"""CircleCI environment declaration source (safe YAML mode)."""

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


def _collect_environments(obj: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(obj, dict):
        env_map = obj.get("environment")
        if isinstance(env_map, dict):
            found.append(env_map)
        for val in obj.values():
            found.extend(_collect_environments(val))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_collect_environments(item))
    return found


class CircleCISource:
    """Extracts ``environment`` declarations from ``.circleci/config.yml``."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse CircleCI YAML in safe mode and return key-only declarations."""
        if ".circleci/" not in scanned_file.relative_path.replace("\\", "/").lower():
            return ()
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        lines = text.splitlines()
        decls: list[VariableDeclaration] = []
        for doc in load_safe_yaml_documents(text):
            for env_map in _collect_environments(doc):
                for raw_key, raw_val in env_map.items():
                    key = str(raw_key)
                    val_str = "" if raw_val is None else str(raw_val)
                    if val_str:
                        output_guard.register_seen(val_str)
                    decls.append(
                        VariableDeclaration(
                            name=key,
                            source_kind="circleci",
                            file_path=scanned_file.relative_path,
                            line_number=_find_line(lines, key),
                            meta=classify_value(val_str),
                        )
                    )
        return tuple(decls)
