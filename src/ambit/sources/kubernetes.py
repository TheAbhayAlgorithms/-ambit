"""Kubernetes manifest declaration source (keys only for Secrets/ConfigMaps)."""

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


def _walk_containers(obj: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(obj, dict):
        for field in ("containers", "initContainers"):
            items = obj.get(field)
            if isinstance(items, list):
                found.extend(c for c in items if isinstance(c, dict))
        for val in obj.values():
            found.extend(_walk_containers(val))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_walk_containers(item))
    return found


class KubernetesSource:
    """Extracts environment variable keys from Kubernetes YAML manifests."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse Kubernetes YAML in safe mode and return key-only declarations."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        lines = text.splitlines()
        decls: list[VariableDeclaration] = []

        for doc in load_safe_yaml_documents(text):
            if not isinstance(doc, dict):
                continue
            kind = str(doc.get("kind", ""))
            if kind in {"ConfigMap", "Secret"}:
                for section in ("data", "stringData"):
                    mapping = doc.get(section)
                    if not isinstance(mapping, dict):
                        continue
                    for raw_key, raw_val in mapping.items():
                        key = str(raw_key)
                        val_str = "" if raw_val is None else str(raw_val)
                        if val_str:
                            output_guard.register_seen(val_str)
                        decls.append(
                            VariableDeclaration(
                                name=key,
                                source_kind=f"kubernetes_{kind.lower()}",
                                file_path=scanned_file.relative_path,
                                line_number=_find_line(lines, key),
                                meta=classify_value(val_str),
                            )
                        )
            for container in _walk_containers(doc):
                env_list = container.get("env")
                if isinstance(env_list, list):
                    for item in env_list:
                        if not isinstance(item, dict) or "name" not in item:
                            continue
                        key = str(item["name"])
                        raw_val = "" if item.get("value") is None else str(item["value"])
                        if raw_val:
                            output_guard.register_seen(raw_val)
                        decls.append(
                            VariableDeclaration(
                                name=key,
                                source_kind="kubernetes_env",
                                file_path=scanned_file.relative_path,
                                line_number=_find_line(lines, key),
                                meta=classify_value(raw_val),
                            )
                        )
        return tuple(decls)
