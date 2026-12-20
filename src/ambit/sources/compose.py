"""Docker Compose declaration source (safe YAML mode, value-blind)."""

from __future__ import annotations

from typing import Any

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import load_safe_yaml_documents, read_bounded_text
from ambit.valueblind import classify_value


def _find_key_line(lines: list[str], key: str) -> int:
    prefixes = (f"{key}:", f"{key}=", f"- {key}=", f"- {key}:", f"- {key}")
    for idx, line in enumerate(lines, start=1):
        if line.lstrip().startswith(prefixes):
            return idx
    return 1


def _extract_env_mapping(
    env_obj: Any,
    lines: list[str],
    file_path: str,
) -> list[VariableDeclaration]:
    decls: list[VariableDeclaration] = []
    if isinstance(env_obj, dict):
        for raw_key, raw_val in env_obj.items():
            key = str(raw_key)
            val_str = "" if raw_val is None else str(raw_val)
            if val_str:
                output_guard.register_seen(val_str)
            decls.append(
                VariableDeclaration(
                    name=key,
                    source_kind="compose",
                    file_path=file_path,
                    line_number=_find_key_line(lines, key),
                    meta=classify_value(val_str),
                )
            )
    elif isinstance(env_obj, list):
        for item in env_obj:
            text = str(item)
            if "=" in text:
                key, raw_val = text.split("=", 1)
                key = key.strip()
                if raw_val:
                    output_guard.register_seen(raw_val)
                meta = classify_value(raw_val)
            else:
                key = text.strip()
                meta = classify_value("")
            if key:
                decls.append(
                    VariableDeclaration(
                        name=key,
                        source_kind="compose",
                        file_path=file_path,
                        line_number=_find_key_line(lines, key),
                        meta=meta,
                    )
                )
    return decls


class ComposeSource:
    """Extracts declared environment variables from Docker Compose YAML."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse Compose YAML in safe mode and return key-only declarations."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        lines = text.splitlines()
        decls: list[VariableDeclaration] = []
        for doc in load_safe_yaml_documents(text):
            if not isinstance(doc, dict):
                continue
            services = doc.get("services")
            if not isinstance(services, dict):
                continue
            for svc in services.values():
                if not isinstance(svc, dict):
                    continue
                decls.extend(
                    _extract_env_mapping(
                        svc.get("environment"),
                        lines,
                        scanned_file.relative_path,
                    )
                )
        return tuple(decls)
